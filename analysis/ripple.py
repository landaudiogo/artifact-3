import marimo

__generated_with = "0.23.10"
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
    # [1794476616.325674, 1794476676.325674] - [1794476676.6237452, 1794476736.859165]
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

    # 🟨
    # [1795017945.212193, 1795018005.212193] - [1795018005.4553692, 1795018065.5874274]
    # 2026-11-18 17:06:45,359 [INFO] manager - found new baseline period [1795017945.212193; 1795018005.212193]
    # 2026-11-18 17:06:45,501 [INFO] manager.faults.service.deploy - remove all deployment pods: namespace=online-boutique name=recommendationservice original_replicas=1
    # 2026-11-18 17:07:45,587 [INFO] manager.faults.service.deploy - restore deployment to 1 replicas: namespace=online-boutique name=recommendationservice
    # 2026-11-18 17:07:45,587 [INFO] manager - fault injection interval [1795018005.4553692; 1795018065.5874274]
    # 2026-11-18 17:07:45,710 [INFO] manager - online-boutique has restarts for NamespaceRestart(name='online-boutique')

    # ✅
    # [1795019647.3192542, 1795019707.3192542] - [1795019707.541843, 1795019767.6490028]
    # 2026-11-18 17:35:07,462 [INFO] manager - found new baseline period [1795019647.3192542; 1795019707.3192542]
    # 2026-11-18 17:35:07,562 [INFO] manager.faults.service.deploy - remove all deployment pods: namespace=online-boutique name=recommendationservice original_replicas=1
    # 2026-11-18 17:36:07,648 [INFO] manager.faults.service.deploy - restore deployment to 1 replicas: namespace=online-boutique name=recommendationservice
    # 2026-11-18 17:36:07,649 [INFO] manager - fault injection interval [1795019707.541843; 1795019767.6490028]
    # 2026-11-18 17:36:07,867 [INFO] manager - online-boutique has restarts for NamespaceRestart(name='online-boutique')

    # ✅
    # [1793632168.2914486, 1793632228.2914486] [1793632228.6833873, 1793632289.3554726]
    # 2026-11-02 16:10:28,492 [INFO] manager - found new baseline period [1793632168.2914486; 1793632228.2914486]
    # 2026-11-02 16:10:29,166 [INFO] manager.faults.service.memory - started memory reduce 8bf4d4e4-79fd-48f1-a9ce-7625625d05d1
    # 2026-11-02 16:11:29,355 [INFO] manager.faults.service.memory - recovered memory reduce 8bf4d4e4-79fd-48f1-a9ce-7625625d05d1
    # 2026-11-02 16:11:29,355 [INFO] manager - fault injection interval [1793632228.6833873; 1793632289.3554726]
    # 2026-11-02 16:11:29,511 [INFO] manager - online-boutique has restarts for NamespaceRestart(name='online-boutique')

    import datetime as dt
    from datetime import datetime
    baseline = [1795017945.212193, 1795018005.212193]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1795018005.4553692, 1795018065.5874274]
    compare_start = datetime.fromtimestamp(compare[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    compare_end = datetime.fromtimestamp(compare[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(compare_start, compare_end)
    return baseline_end, baseline_start, compare_end, compare_start


@app.cell
def _(
    baseline_end,
    baseline_start,
    compare_end,
    compare_start,
    docker,
    engine,
    k8s,
    mo,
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
                SELECT machine_id, pid, STRING_AGG(comm, ' | ') AS comm, MIN(ts) AS earliest_ts, MAX(ts) AS latest_ts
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
        )
        """,
        output=False,
        engine=engine
    )
    return


@app.cell
def _(engine, mo, pid_tcp_pid_lookup, service_context):
    _df = mo.sql(
        f"""
        SELECT DISTINCT lc.namespace, lc.service_name, rc.namespace, rc.service_name 
        FROM pid_tcp_pid_lookup ptpl
        LEFT JOIN service_context lc
        	ON ptpl.local_machine_id = lc.machine_id AND ptpl.local_pid = lc.pid
        LEFT JOIN service_context rc
        	ON ptpl.remote_machine_id = rc.machine_id AND ptpl.remote_pid = rc.pid
        WHERE lc.namespace = 'otel-demo' AND rc.namespace = 'otel-demo'
            AND (lc.service_name LIKE '%postgres%' OR rc.service_name LIKE '%postgres%')
        ORDER BY lc.service_name, rc.service_name
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
