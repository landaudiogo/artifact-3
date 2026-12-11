WITH
    service_context AS (
        SELECT DISTINCT
            t.machine_id AS machine_id, 
            t.pid AS pid,
            pc.cgroup AS cgroup,
            COALESCE(k8s.pod_name, d.name, t.comm) AS service_name,
            k8s.namespace AS namespace
        FROM (
            SELECT machine_id, pid, STRING_AGG(comm, ' | ') AS comm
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
    taskstats_view AS (
        SELECT 
            machine_id, ts, CASE WHEN ts < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            time_diff,
            pid,
            tid,
            comm,
            run_time/time_diff as run_share, 
            rq_time/time_diff as rq_share,
            uninterruptible_time/time_diff as uninterruptible_share,
            blkio_time/time_diff as blkio_share,
            greatest((time_diff - (run_time + rq_time + uninterruptible_time))/time_diff, 0) as interruptible_share
        FROM (
            SELECT 
                machine_id,
                ts,
                dateDiff('nanosecond', ts_last, ts) as time_diff,
                pid,
                tid, 
                comm,
                run_time_curr - run_time_last AS run_time,
                rq_time_curr - rq_time_last AS rq_time,
                uninterruptible_time_curr - uninterruptible_time_last AS uninterruptible_time,
                blkio_time_curr - blkio_time_last AS blkio_time
            FROM (
                SELECT 
                    machine_id,
                    ts, 
                    lag(ts, 1) OVER (PARTITION BY machine_id, tid ORDER BY ts) as ts_last,
                    pid,
                    tid, 
                    comm,
                    run_time_total as run_time_curr, 
                    lag(run_time_total, 1) OVER (PARTITION BY machine_id, tid ORDER BY ts) as run_time_last,
                    rq_time_total as rq_time_curr, 
                    lag(rq_time_total, 1) OVER (PARTITION BY machine_id, tid ORDER BY ts) as rq_time_last,
                    uninterruptible_total as uninterruptible_time_curr, 
                    lag(uninterruptible_total, 1) OVER (PARTITION BY machine_id, tid ORDER BY ts) as uninterruptible_time_last,
                    blkio_time_total as blkio_time_curr, 
                    lag(blkio_time_total, 1) OVER (PARTITION BY machine_id, tid ORDER BY ts) as blkio_time_last
                FROM taskstats
                WHERE (ts > '{baseline_start}' AND ts < '{compare_end}')
            )
        )
        WHERE 
            time_diff IS NOT NULL
    ),
    rq_share AS (
        SELECT machine_id, pid, period, MAX(share) as share FROM (
            SELECT machine_id, pid, tid, period, quantile(0.75)(rq_share) as share
            FROM taskstats_view
            WHERE rq_share is not null
            GROUP BY machine_id, pid, tid, period
            ORDER BY share DESC
        )
        GROUP BY machine_id, pid, period
    )

SELECT
    sc.namespace AS namespace,
    sc.service_name AS service_name,
    COALESCE(b.machine_id, c.machine_id) AS machine_id,
    COALESCE(b.pid, c.pid) AS pid,
    b.share AS baseline_rq,
    c.share AS compare_rq,
    (GREATEST(compare_rq, baseline_rq) - baseline_rq)/GREATEST(baseline_rq, 0.01) AS score
FROM (SELECT * FROM rq_share WHERE period = 0) b
FULL OUTER JOIN (SELECT * FROM rq_share WHERE period = 1) c
    USING (machine_id, pid)
LEFT JOIN service_context sc 
    ON ((b.machine_id = sc.machine_id AND sc.pid = b.pid) OR (c.machine_id = sc.machine_id AND c.pid = sc.pid))
WHERE isFinite(score)
ORDER BY score DESC
