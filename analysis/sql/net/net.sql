WITH 
    service_context AS (
        SELECT DISTINCT
            t.machine_id AS machine_id, 
            t.pid AS pid,
            t.earliest_ts,
            t.latest_ts,
            (toDateTime('{baseline_end}') - earliest_ts) / (toDateTime('{baseline_end}') - toDateTime('{baseline_start}')) AS baseline_presence,
    (latest_ts - toDateTime('{compare_start}')) / (toDateTime('{compare_end}') - toDateTime('{compare_start}')) AS compare_presence,
            CASE WHEN compare_presence > 0 and baseline_presence > 0 THEN
                GREATEST(1 - (compare_presence/baseline_presence), 0)
            ELSE 
                0
            END AS restart_score,
            pc.cgroup AS cgroup,
            COALESCE(k8s.pod_name, d.name, t.comm) AS service_name,
            k8s.namespace AS namespace
        FROM (
            SELECT machine_id, pid, STRING_AGG(distinct comm) AS comm, MIN(ts) AS earliest_ts, MAX(ts) AS latest_ts
            FROM taskstats
            WHERE ts > '{baseline_start}' AND ts < '{compare_end}'
                AND pid = tid
            GROUP BY machine_id, pid
        ) AS t
        LEFT JOIN process_context pc
            ON pc.machine_id = t.machine_id AND pc.pid = t.pid
        LEFT JOIN k8s
            ON k8s.machine_id = pc.machine_id AND k8s.cgroup = pc.cgroup
        LEFT JOIN docker d
            ON d.machine_id = pc.machine_id AND d.cgroup = pc.cgroup
    ),
    send AS (
        SELECT 
            psts.ts_s, psts.machine_id AS local_machine_id, psts.pid AS local_pid, psts.inode_id AS local_inode_id, psts.total_bytes AS send_bytes,
            ptpl.remote_machine_id, ptpl.remote_pid, ptpl.remote_inode_id
        FROM pid_tcp_sock_ts psts 
        INNER JOIN pid_tcp_pid_lookup ptpl
            ON psts.machine_id = ptpl.local_machine_id AND psts.inode_id = ptpl.local_inode_id
        WHERE psts.op = 1
    ),
    recv AS (
        SELECT 
            psts.ts_s, psts.machine_id AS local_machine_id, psts.pid AS local_pid, psts.inode_id AS local_inode_id, psts.total_bytes AS recv_bytes,
            ptpl.remote_machine_id, ptpl.remote_pid, ptpl.remote_inode_id
        FROM pid_tcp_sock_ts psts 
        INNER JOIN pid_tcp_pid_lookup ptpl
            ON psts.machine_id = ptpl.local_machine_id AND psts.inode_id = ptpl.local_inode_id
        WHERE psts.op = 0
    ),
    full_duplex_stats AS (
        SELECT 
            COALESCE(send.ts_s, recv.ts_s) AS ts_s,
            COALESCE(send.local_machine_id, recv.remote_machine_id) AS send_machine_id,
            COALESCE(send.local_pid, recv.remote_pid) AS send_pid,
            COALESCE(send.local_inode_id, recv.remote_inode_id) AS send_inode_id,
            COALESCE(send.send_bytes, 0) AS send_bytes,
            COALESCE(recv.local_machine_id, send.remote_machine_id) AS recv_machine_id,
            COALESCE(recv.local_pid, send.remote_pid) AS recv_pid,
            COALESCE(recv.local_inode_id, send.remote_inode_id) AS recv_inode_id,
            COALESCE(recv.recv_bytes, 0) AS recv_bytes
        FROM send
        FULL OUTER JOIN recv
            ON (
                send.ts_s = recv.ts_s
                AND send.local_machine_id = recv.remote_machine_id AND send.local_inode_id = recv.remote_inode_id
                AND recv.local_machine_id = send.remote_machine_id AND recv.local_inode_id = send.remote_inode_id
            )
    ),
    _inner_pid_full_duplex_stats_ts AS (
        SELECT 
            ts_s, 
            CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            send_machine_id, 
            sc.namespace AS send_namespace,
            sc.service_name AS send_service,
            sc.cgroup AS send_cgroup,
            send_pid,
            send_bytes, 
            recv_machine_id,
            rc.namespace AS recv_namespace,
            rc.service_name AS recv_service,
            rc.cgroup AS recv_cgroup,
            rc.restart_score AS restart_score,
            recv_pid,
            recv_bytes, 
            SUM(send_bytes) OVER (
                PARTITION BY 
                    send_machine_id,
                    send_pid,
                    recv_machine_id,
                    recv_pid 
                ORDER BY ts_s
            ) AS cumulative_send_bytes,
            SUM(recv_bytes) OVER (
                PARTITION BY 
                    send_machine_id,
                    send_pid,
                    recv_machine_id,
                    recv_pid
                ORDER BY ts_s
            ) AS cumulative_recv_bytes,
            cumulative_send_bytes - cumulative_recv_bytes AS cumulative_diff
        FROM (
            SELECT 
                fds.ts_s,
                fds.send_machine_id, fds.send_pid, SUM(fds.send_bytes) AS send_bytes,
                fds.recv_machine_id, fds.recv_pid, SUM(fds.recv_bytes) AS recv_bytes
            FROM full_duplex_stats fds
            GROUP BY 
                fds.ts_s, 
                fds.send_machine_id, 
                fds.send_pid, 
                fds.recv_machine_id, 
                fds.recv_pid
            ORDER BY 
                fds.send_machine_id, 
                fds.send_pid, 
                fds.recv_machine_id, 
                fds.recv_pid, 
                fds.ts_s 
                WITH FILL 
                TO toDateTime('{compare_end}')
                STEP toIntervalSecond(1) 
        ) pid_fds
        LEFT JOIN service_context sc
            ON pid_fds.send_machine_id = sc.machine_id AND pid_fds.send_pid = sc.pid
        LEFT JOIN service_context rc
            ON pid_fds.recv_machine_id = rc.machine_id AND pid_fds.recv_pid = rc.pid
    ),
    pid_full_duplex_stats_ts AS (
        SELECT 
            *, 
            cumulative_diff - LAG(cumulative_send_bytes - cumulative_recv_bytes) OVER (
                PARTITION BY 
                    send_machine_id,
                    send_pid,
                    recv_machine_id,
                    recv_pid 
                ORDER BY ts_s
            ) AS cumulative_derivative,
            CASE WHEN period = 1 THEN
                lbcd.last_baseline_cumulative_diff
            ELSE
                0
            END AS period_offset,
            -- lbcd.last_baseline_c, baseline_cumulative)umulative_diff AS period_offset,
            cumulative_diff - period_offset AS period_cumulative_diff
        FROM _inner_pid_full_duplex_stats_ts
        LEFT JOIN (
            SELECT
                1 AS period,
                send_machine_id, 
                send_pid, 
                recv_machine_id, 
                recv_pid,
                -- AVG(cumulative_diff) AS last_baseline_cumulative_diff
                argMax(cumulative_diff, ts_s) AS last_baseline_cumulative_diff
            FROM _inner_pid_full_duplex_stats_ts
            WHERE _inner_pid_full_duplex_stats_ts.period = 0
            GROUP BY
                _inner_pid_full_duplex_stats_ts.period, 
                send_machine_id, 
                send_pid, 
                recv_machine_id, 
                recv_pid
        ) lbcd 
            USING (period, send_machine_id, send_pid, recv_machine_id, recv_pid)
    ),
    pid_full_duplex_stats AS (
        SELECT
            period, 
            send_machine_id, send_namespace, send_service, send_cgroup,
            recv_machine_id, recv_namespace, recv_service, recv_cgroup,
            SUM(period_cumulative_diff) AS period_cumulative_diff,
            SUM(cumulative_diff) AS cumulative_diff,
            MAX(cumulative_send_bytes) - MIN(cumulative_send_bytes) AS period_send_bytes,
            MAX(cumulative_recv_bytes) - MIN(cumulative_recv_bytes) AS period_recv_bytes,
            countIf(recv_bytes > 0 OR send_bytes > 0) AS nsamples,
            countIf(restart_score > 0.5) AS has_restarts
        FROM pid_full_duplex_stats_ts p
        GROUP BY 
            period, 
            send_machine_id, send_namespace, send_service, send_cgroup,
            recv_machine_id, recv_namespace, recv_service, recv_cgroup
        ORDER BY send_machine_id, send_service, recv_machine_id, recv_service, period
    )
SELECT 
    --metadata
    COALESCE(b.send_machine_id, c.send_machine_id) AS send_machine_id, 
    COALESCE(b.send_namespace, c.send_namespace) AS send_namespace, 
    COALESCE(b.send_service, c.send_service) AS send_service, 
    COALESCE(b.send_cgroup, c.send_cgroup) AS send_cgroup,
    COALESCE(b.recv_machine_id, c.recv_machine_id) AS recv_machine_id, 
    COALESCE(b.recv_namespace, c.recv_namespace) AS recv_namespace, 
    COALESCE(b.recv_service, c.recv_service) AS recv_service, 
    COALESCE(b.recv_cgroup, c.recv_cgroup) AS recv_cgroup, 
    --stats
    b.nsamples AS baseline_nsamples,
    c.nsamples AS compare_nsamples,
    b.period_send_bytes AS baseline_send_bytes,
    c.period_send_bytes AS compare_send_bytes,
    b.period_recv_bytes AS baseline_recv_bytes,
    c.period_recv_bytes AS compare_recv_bytes,
    --
    (b.period_cumulative_diff)/GREATEST(b.period_send_bytes, 1) AS baseline_diff,
    (b.cumulative_diff)/GREATEST(b.period_send_bytes, 1) AS baseline_cumulative,
    (c.period_cumulative_diff)/GREATEST(c.period_send_bytes, 1) AS compare_diff,
    (c.cumulative_diff)/GREATEST(c.period_send_bytes, 1) AS compare_cumulative, 
    --scores
    ABS(pow(GREATEST(compare_diff, baseline_diff) - baseline_diff, 2)/GREATEST(baseline_diff, 0.01)) AS degradation_score1,
    ABS(pow(GREATEST(compare_cumulative, baseline_cumulative) - baseline_cumulative, 2)/GREATEST(ABS(baseline_cumulative), 0.01)) AS degradation_score2,

    CASE WHEN compare_diff >= 0 AND degradation_score1 < degradation_score2 THEN
        degradation_score1
    ELSE
        degradation_score2
    END AS score,
    -- LEAST(degradation_score1, degradation_score2) AS score,
    has_restarts > 0 AS has_restarts
FROM (SELECT * FROM pid_full_duplex_stats WHERE period = 0) b
FULL OUTER JOIN (SELECT * FROM pid_full_duplex_stats WHERE period = 1) c
    USING (send_machine_id, send_service, send_cgroup, recv_machine_id, recv_service, recv_cgroup)
WHERE isFinite(score) AND baseline_nsamples > 10
ORDER BY score DESC
