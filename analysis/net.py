import marimo

__generated_with = "0.13.6"
app = marimo.App(width="full")


@app.cell
def _():
    import clickhouse_connect
    import os

    _password = os.environ.get("CLICKHOUSE_PASSWORD", "secret-password")
    engine = clickhouse_connect.get_client(
        host="localhost",
        user="default",
        secure=False,
        port=8123,
        password=_password,
    )
    return (engine,)


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _():
    # ✅
    # [1794476616.325674, 1794476676.325674]  [1794476676.6237452, 1794476736.859165]
    # 2026-11-12 10:44:36,450 [INFO] manager - found new baseline period [1794476616.325674; 1794476676.325674]
    # 2026-11-12 10:44:36,781 [INFO] manager.faults.service.net - execute network bandwidth limit: NetworkBandwidthParameters(uid='5837ee30-bc0c-4be7-92bc-a987592e123f', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-z9mvr', rate='729bit')
    # 2026-11-12 10:45:36,859 [INFO] manager.faults.service.net - recover network partition: namespace=NetworkBandwidthParameters(uid='5837ee30-bc0c-4be7-92bc-a987592e123f', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-z9mvr', rate='729bit') label_selector=NetworkBandwidthParameters(uid='5837ee30-bc0c-4be7-92bc-a987592e123f', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-z9mvr', rate='729bit')
    # 2026-11-12 10:45:36,859 [INFO] manager - fault injection interval [1794476676.6237452; 1794476736.859165]
    # 2026-11-12 10:45:37,254 [INFO] manager - ['social-network'] had error SLO violations during fault injection period
    # 2026-11-12 10:45:37,357 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    # ✅
    # [1794478767.8532436, 1794478827.8532436] - [1794478828.0823908, 1794478888.3316834]
    # 2026-11-12 11:20:27,929 [INFO] manager - found new baseline period [1794478767.8532436; 1794478827.8532436]
    # 2026-11-12 11:20:28,249 [INFO] manager.faults.service.net - execute network bandwidth limit: NetworkBandwidthParameters(uid='2aeef3e4-c488-477e-b45d-f4543e9dcc72', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-p4b82', rate='6321bit')
    # 2026-11-12 11:21:28,331 [INFO] manager.faults.service.net - recover network partition: namespace=NetworkBandwidthParameters(uid='2aeef3e4-c488-477e-b45d-f4543e9dcc72', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-p4b82', rate='6321bit') label_selector=NetworkBandwidthParameters(uid='2aeef3e4-c488-477e-b45d-f4543e9dcc72', namespace='social-network', pod='post-storage-mongodb-699d6f6c97-p4b82', rate='6321bit')
    # 2026-11-12 11:21:28,331 [INFO] manager - fault injection interval [1794478828.0823908; 1794478888.3316834]
    # 2026-11-12 11:21:28,442 [INFO] manager - ['social-network'] had error SLO violations during fault injection period
    # 2026-11-12 11:21:28,497 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    # ✅
    # [1794585083.965039, 1794585143.965039] [1794585144.3660853, 1794585204.6032357]
    # 2026-11-13 16:52:24,155 [INFO] manager - found new baseline period [1794585083.965039; 1794585143.965039]
    # 2026-11-13 16:52:24,531 [INFO] manager.faults.service.net - execute network bandwidth limit: NetworkBandwidthParameters(uid='e0df74eb-a601-436b-938e-08e5091e0d98', namespace='social-network', pod='home-timeline-service-5bf788bc6b-j2zk5', rate='18479bit')
    # 2026-11-13 16:53:24,603 [INFO] manager.faults.service.net - recover network partition: namespace=NetworkBandwidthParameters(uid='e0df74eb-a601-436b-938e-08e5091e0d98', namespace='social-network', pod='home-timeline-service-5bf788bc6b-j2zk5', rate='18479bit') label_selector=NetworkBandwidthParameters(uid='e0df74eb-a601-436b-938e-08e5091e0d98', namespace='social-network', pod='home-timeline-service-5bf788bc6b-j2zk5', rate='18479bit')
    # 2026-11-13 16:53:24,603 [INFO] manager - fault injection interval [1794585144.3660853; 1794585204.6032357]
    # 2026-11-13 16:53:24,957 [INFO] manager - ['social-network'] had error SLO violations during fault injection period
    # 2026-11-13 16:53:24,978 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    # ✅
    # [1794922934.0886476, 1794922994.0886476] - [1794922994.2850842, 1794923054.3579834]
    # 2026-11-17 14:43:14,284 [INFO] manager - found new baseline period [1794922934.0886476; 1794922994.0886476]
    # 2026-11-17 14:43:14,338 [INFO] manager.faults.service.net - execute network partition: namespace=media-microservices label_selector=app=movie-review-service
    # 2026-11-17 14:44:14,357 [INFO] manager.faults.service.net - recover network partition: namespace=media-microservices label_selector=app=movie-review-service
    # 2026-11-17 14:44:14,357 [INFO] manager - fault injection interval [1794922994.2850842; 1794923054.3579834]
    # 2026-11-17 14:44:14,708 [INFO] manager - ['media-microservices'] had error SLO violations during fault injection period
    # 2026-11-17 14:44:14,731 [INFO] manager - ['media-microservices'] had latency SLO violations during fault injection period

    # ✅
    # [1794923901.669995, 1794923961.669995] - [1794923961.7784097, 1794924022.0280511]
    # 2026-11-17 14:59:21,778 [INFO] manager - found new baseline period [1794923901.669995; 1794923961.669995]
    # 2026-11-17 14:59:21,882 [INFO] manager.faults.service.net - execute network partition: namespace=hotel-reservation label_selector=app=memcached-reserve-1-hotel-reservation-hotelres
    # 2026-11-17 15:00:22,027 [INFO] manager.faults.service.net - recover network partition: namespace=hotel-reservation label_selector=app=memcached-reserve-1-hotel-reservation-hotelres
    # 2026-11-17 15:00:22,028 [INFO] manager - fault injection interval [1794923961.7784097; 1794924022.0280511]
    # 2026-11-17 15:00:22,909 [WARNING] manager - hotel-reservation had unexpected restarts
    # 2026-11-17 15:00:22,952 [INFO] manager - ['hotel-reservation'] had error SLO violations during fault injection period

    # ✅
    # [1794924358.8323915, 1794924418.8323915] - [1794924418.9496462, 1794924479.1154528]
    # 2026-11-17 15:06:58,949 [INFO] manager - found new baseline period [1794924358.8323915; 1794924418.8323915]
    # 2026-11-17 15:06:59,034 [INFO] manager.faults.service.net - execute network partition: namespace=hotel-reservation label_selector=app=memcached-reserve-1-hotel-reservation-hotelres
    # 2026-11-17 15:07:59,115 [INFO] manager.faults.service.net - recover network partition: namespace=hotel-reservation label_selector=app=memcached-reserve-1-hotel-reservation-hotelres
    # 2026-11-17 15:07:59,115 [INFO] manager - fault injection interval [1794924418.9496462; 1794924479.1154528]
    # 2026-11-17 15:07:59,441 [WARNING] manager - hotel-reservation had unexpected restarts
    # 2026-11-17 15:07:59,458 [INFO] manager - ['hotel-reservation'] had error SLO violations during fault injection period


    import datetime as dt
    from datetime import datetime
    baseline =  [1794923901.669995, 1794923961.669995]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1794923961.7784097, 1794924022.0280511]
    compare_start = datetime.fromtimestamp(compare[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    compare_end = datetime.fromtimestamp(compare[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(compare_start, compare_end)
    return baseline_end, baseline_start, compare_end


@app.cell(hide_code=True)
def _(
    baseline_start,
    compare_end,
    docker,
    engine,
    k8s,
    mo,
    pid_tcp_sock_ts,
    process_context,
    taskstats,
    tcp_discovery,
):
    mo.sql(
        f"""
        CREATE OR REPLACE TEMPORARY TABLE pid_tcp_sock_ts AS (
            WITH
                pid_sock AS (
                    SELECT 
                        fromUnixTimestamp(toUnixTimestamp(vfs.ts_s)) AS ts_s, 
                        machine_id, 
                        pid, 
                        inode_id, 
                        op, 
                        SUM(total_bytes) AS total_bytes
                    FROM vfs
                    WHERE 
                        (vfs.ts_s > '{baseline_start}' AND vfs.ts_s < '{compare_end}')
                        AND vfs.fs_magic = (SELECT value FROM linux_consts WHERE const_type = 'fs_magic' AND const_name = 'SOCKFS_MAGIC')
                        AND vfs.op IN (0, 1)
                    GROUP BY toUnixTimestamp(vfs.ts_s), machine_id, pid, op, inode_id
                )
            SELECT ps.* 
            FROM pid_sock ps
            LEFT ANY JOIN socket_context sc
                ON ps.machine_id = sc.machine_id AND ps.inode_id = sc.inode_id 
            WHERE
                sc.protocol = (SELECT value FROM linux_consts WHERE const_type = 'family_protocol' AND const_name = 'IPPROTO_TCP')
        )
        """,
        output=False,
        engine=engine
    )

    mo.sql(
        f"""
        CREATE OR REPLACE TEMPORARY TABLE pid_tcp_pid_lookup AS (
            WITH 
                pid_tcp_sock_lookup AS (
                     SELECT DISTINCT machine_id, pid, inode_id FROM pid_tcp_sock_ts
                ),
                pid_tcp_sock_remote_lookup AS (
                    SELECT DISTINCT 
                        machine_id AS local_machine_id, 
                        pid AS local_pid, 
                        inode_id AS local_inode_id,
                        tdll.remote_machine_id AS remote_machine_id,
                        tdll.remote_inode_id AS remote_inode_id
                    FROM pid_tcp_sock_lookup lpts -- pid_tcp_sock_lookup
                    INNER JOIN tcp_discovery tdll -- local pid_sock inode -> local tcp_discovery inode
                        ON (
                            (lpts.machine_id = tdll.local_machine_id AND lpts.inode_id = tdll.local_inode_id) 
                            AND tdll.remote_machine_id <> 0 AND tdll.remote_inode_id <> 0
                        )
                    HAVING remote_machine_id IS NOT NULL AND remote_inode_id IS NOT NULL
                    UNION DISTINCT
                    SELECT DISTINCT 
                        machine_id AS local_machine_id, 
                        pid AS local_pid, 
                        inode_id AS local_inode_id,
                        tdlr.local_machine_id AS remote_machine_id,
                        tdlr.local_inode_id AS remote_inode_id
                    FROM pid_tcp_sock_lookup lpts -- pid_tcp_sock_lookup
                    INNER JOIN tcp_discovery tdlr -- local pid_sock inode -> remote tcp_discovery inode
                        ON (lpts.machine_id = tdlr.remote_machine_id AND lpts.inode_id = tdlr.remote_inode_id)
                )
            SELECT 
                ptsr.local_machine_id,
                ptsr.local_pid, 
                ptsr.local_inode_id, 
                ptsr.remote_machine_id,
                rpts.pid AS remote_pid,
                ptsr.remote_inode_id
            FROM pid_tcp_sock_remote_lookup ptsr
            INNER JOIN pid_tcp_sock_lookup rpts 
                ON ptsr.remote_machine_id = rpts.machine_id AND ptsr.remote_inode_id = rpts.inode_id
        )
        """,
        output=False,
        engine=engine
    )

    mo.sql(
        f"""
        CREATE OR REPLACE TEMPORARY TABLE service_context AS (
            SELECT DISTINCT
                t.machine_id AS machine_id, 
                t.pid AS pid,
                pc.cgroup AS cgroup,
                COALESCE(k8s.pod_name, d.name, t.comm) AS service_name,
                k8s.namespace AS namespace
            FROM (
                SELECT machine_id, pid, STRING_AGG(comm, ' | ') AS comm 
                FROM (
                    SELECT DISTINCT machine_id, pid, comm
                    FROM taskstats
                    WHERE ts > '{baseline_start}' AND ts < '{compare_end}'
                        AND pid = tid
                )
                GROUP BY machine_id, pid
            ) AS t
            LEFT JOIN process_context pc
                ON pc.machine_id = t.machine_id AND pc.pid = t.pid
            LEFT JOIN k8s
                ON k8s.machine_id = pc.machine_id AND k8s.cgroup = pc.cgroup
            LEFT JOIN docker d
                ON d.machine_id = pc.machine_id AND d.cgroup = pc.cgroup
        )
        """,
        output=False,
        engine=engine
    )
    return


@app.cell
def _(baseline_end, compare_end, engine, mo):
    _df = mo.sql(
        f"""
        WITH 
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
                    sc.service_name AS send_service,
                    sc.cgroup AS send_cgroup,
                    send_pid,
                    send_bytes, 
                    recv_machine_id,
                    rc.service_name AS recv_service,
                    rc.cgroup AS recv_cgroup,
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
                    cumulative_diff - period_offset AS period_cumulative_diff
                FROM _inner_pid_full_duplex_stats_ts
                LEFT JOIN (
                    SELECT
                        1 AS period,
                        send_machine_id, 
                        send_pid, 
                        recv_machine_id, 
                        recv_pid,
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
                    send_machine_id, send_service, send_cgroup,
                    recv_machine_id, recv_service, recv_cgroup,
                    SUM(period_cumulative_diff) AS period_cumulative_diff,
                    SUM(cumulative_diff) AS cumulative_diff,
                    MAX(cumulative_send_bytes) - MIN(cumulative_send_bytes) AS period_send_bytes,
                    countIf(recv_bytes > 0 OR send_bytes > 0) AS nsamples
                FROM pid_full_duplex_stats_ts p
                GROUP BY 
                    period, 
                    send_machine_id, send_service, send_cgroup, 
                    recv_machine_id, recv_service, recv_cgroup
                ORDER BY send_machine_id, send_service, recv_machine_id, recv_service, period
            )
        SELECT 
            COALESCE(b.send_machine_id, c.send_machine_id) AS send_machine_id, 
            COALESCE(b.send_service, c.send_service) AS send_service, 
            COALESCE(b.send_cgroup, c.send_cgroup) AS send_cgroup,
            COALESCE(b.recv_machine_id, c.recv_machine_id) AS recv_machine_id, 
            COALESCE(b.recv_service, c.recv_service) AS recv_service, 
            COALESCE(b.recv_cgroup, c.recv_cgroup) AS recv_cgroup, 
            (b.period_cumulative_diff)/b.period_send_bytes AS baseline_diff,
            b.nsamples AS baseline_nsamples,
            (c.period_cumulative_diff)/c.period_send_bytes AS compare_diff,
            c.nsamples AS compare_nsamples,
            ABS((compare_diff - baseline_diff)/GREATEST(baseline_diff, 1)) AS degradation_score1,
            (b.cumulative_diff)/b.period_send_bytes AS baseline_cumulative, 
            b.nsamples AS baseline_nsamples, 
            (c.cumulative_diff)/c.period_send_bytes AS compare_cumulative, 
            c.nsamples AS compare_nsamples, 
            ABS((compare_cumulative - baseline_cumulative)/GREATEST(baseline_cumulative, 1)) AS degradation_score2,
            LEAST(degradation_score1, degradation_score2) AS degradation_score
        FROM (SELECT * FROM pid_full_duplex_stats WHERE period = 0) b
        FULL OUTER JOIN (SELECT * FROM pid_full_duplex_stats WHERE period = 1) c
            USING (send_machine_id, send_service, send_cgroup, recv_machine_id, recv_service, recv_cgroup)
        WHERE isFinite(degradation_score)
        ORDER BY degradation_score DESC
        """,
        engine=engine
    )
    return


@app.cell
def _():
    send_service = "post-storage-mongodb"


    # send_service = "payment-d88d58646-rgzq8"
    recv_service = "otel-collector-agent-cmrc5"
    return recv_service, send_service


@app.cell
def _(baseline_end, compare_end, engine, mo, recv_service, send_service):
    full_duplex_stats = mo.sql(
        f"""
        WITH 
            send AS (
                SELECT 
                    psts.ts_s, 
                    psts.machine_id AS local_machine_id, 
                    psts.pid AS local_pid, 
                    psts.inode_id AS local_inode_id, 
                    psts.total_bytes AS send_bytes,
                    ptpl.remote_machine_id, 
                    ptpl.remote_pid, 
                    ptpl.remote_inode_id
                FROM pid_tcp_sock_ts psts 
                INNER JOIN pid_tcp_pid_lookup ptpl
                    ON psts.machine_id = ptpl.local_machine_id AND psts.inode_id = ptpl.local_inode_id
                WHERE psts.op = 1
            ),
            recv AS (
                SELECT 
                    psts.ts_s, 
                    psts.machine_id AS local_machine_id, 
                    psts.pid AS local_pid, 
                    psts.inode_id AS local_inode_id, 
                    psts.total_bytes AS recv_bytes,
                    ptpl.remote_machine_id, 
                    ptpl.remote_pid, ptpl.remote_inode_id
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
                        AND send.local_machine_id = recv.remote_machine_id 
                        AND send.local_inode_id = recv.remote_inode_id
                        AND recv.local_machine_id = send.remote_machine_id 
                        AND recv.local_inode_id = send.remote_inode_id
                    )
            ),
            _inner_pid_full_duplex_stats_ts AS (
                SELECT 
                    ts_s, 
                    CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
                    send_machine_id, 
                    sc.service_name AS send_service,
                    sc.cgroup AS send_cgroup,
                    send_pid,
                    send_bytes, 
                    recv_machine_id,
                    rc.service_name AS recv_service,
                    rc.cgroup AS recv_cgroup,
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
                    cumulative_diff - period_offset AS period_cumulative_diff
                FROM _inner_pid_full_duplex_stats_ts
                LEFT JOIN (
                    SELECT
                        1 AS period,
                        send_machine_id, 
                        send_pid, 
                        recv_machine_id, 
                        recv_pid,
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

        SELECT
            pfds.*
        FROM pid_full_duplex_stats_ts pfds
        WHERE 
            -- recv_service LIKE '%{recv_service}%'
            send_service LIKE '%{send_service}%'
            -- send_service LIKE '%{send_service}%' AND recv_service LIKE '%{recv_service}%'
            -- and recv_machine_id = 1501293252 AND recv_cgroup = '/kubernetes.slice/kubelet.service'
        ORDER BY send_machine_id, send_pid, recv_machine_id, recv_pid, ts_s
        """,
        engine=engine
    )
    return (full_duplex_stats,)


@app.cell
def _(alt, full_duplex_stats):
    _data = full_duplex_stats
    _data["label"] = _data[["send_machine_id", "send_service"]].astype(str).agg(" | ".join, axis=1)
    _data

    chart1 = (
        alt.Chart(_data)
        .mark_bar()
        .encode(
            x=alt.X("ts_s", title="Timestamp (s)"),
            y=alt.Y("period_cumulative_diff:Q", title="Period Cumulative Diff"),
            color=alt.Color("label:N", title="Machine | Service"),
            tooltip=["ts_s", "label", "period_cumulative_diff"]
        )
        .properties(width="container", height=200)
    )

    chart2 = (
        alt.Chart(_data)
        .mark_bar()
        .encode(
            x=alt.X("ts_s", title="Timestamp (s)"),
            y=alt.Y("cumulative_diff:Q", title="Cumulative Diff"),
            color=alt.Color("label:N", title="Machine | Service"),
            tooltip=["ts_s", "label", "cumulative_diff"]
        )
        .properties(width="container", height=200)
    )

    alt.vconcat(chart1, chart2).resolve_scale(
        color="shared",
        x="shared"
    ).interactive()
    return


@app.cell
def _(full_duplex_stats):
    import altair as alt

    _data = full_duplex_stats
    _data["label"] = _data[["send_machine_id", "send_service"]].astype(str).agg(" | ".join, axis=1)
    _data

    (
        alt.Chart(_data)
            .mark_bar()
            .encode(x="ts_s", y="cumulative_derivative", color=alt.Color("label:N"))
            .interactive()
    )
    return (alt,)


@app.cell
def _(alt, full_duplex_stats):
    _data = full_duplex_stats
    _data["label"] = _data[["send_machine_id", "send_service"]].astype(str).agg(" | ".join, axis=1)
    _data

    (
        alt.Chart(_data)
            .mark_bar()
            .encode(
                x="ts_s",
                y="send_bytes",
                color=alt.Color("label:N"),
                tooltip=["ts_s", "send_bytes"]
            )
            .interactive()
    )
    return


@app.cell
def _(alt, full_duplex_stats):
    _data = full_duplex_stats
    _data["label"] = _data[["send_machine_id", "send_service"]].astype(str).agg(" | ".join, axis=1)
    _data

    (
        alt.Chart(_data)
            .mark_bar()
            .encode(
                x="ts_s",
                y="recv_bytes",
                color=alt.Color("label:N"),
                tooltip=["ts_s", "recv_bytes"]
            )
            .interactive()
    )
    return


if __name__ == "__main__":
    app.run()
