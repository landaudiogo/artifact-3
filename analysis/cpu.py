import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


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
    # social-network: app=nginx-thrift
    # [1793633239.7196999, 1793633299.7196999] - [1793633300.0438771, 1793633360.6467583]
    # 2026-11-02 16:28:19,819 [INFO] manager - found new baseline period [1793633239.7196999; 1793633299.7196999]
    # 2026-11-02 16:28:20,394 [INFO] manager.faults.service.cpu - started cpu reduce 935b1a4b-fe44-4c8b-909f-cd2d70860b56
    # 2026-11-02 16:29:20,646 [INFO] manager.faults.service.cpu - recovered cpu reduce 935b1a4b-fe44-4c8b-909f-cd2d70860b56
    # 2026-11-02 16:29:20,646 [INFO] manager - fault injection interval [1793633300.0438771; 1793633360.6467583]
    # 2026-11-02 16:29:21,079 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    # ✅
    # social-network: app=post-storage-mongodb
    # [1793632260.1357527, 1793632320.1357527] - [1793632320.5365734, 1793632380.9254303]
    # 2026-11-02 16:12:00,350 [INFO] manager - found new baseline period [1793632260.1357527; 1793632320.1357527]
    # 2026-11-02 16:12:00,711 [INFO] manager.faults.service.cpu - started cpu stress 85aea956-d12c-4a7f-acb9-a79bcbf639e1
    # 2026-11-02 16:13:00,925 [INFO] manager.faults.service.cpu - recovered cpu stress 85aea956-d12c-4a7f-acb9-a79bcbf639e1
    # 2026-11-02 16:13:00,925 [INFO] manager - fault injection interval [1793632320.5365734; 1793632380.9254303]
    # 2026-11-02 16:13:01,065 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    import datetime as dt
    from datetime import datetime
    baseline = [1793620670.346346, 1793620730.346346]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1793620730.6232169, 1793620791.7866766]
    compare_start = datetime.fromtimestamp(compare[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    compare_end = datetime.fromtimestamp(compare[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(compare_start, compare_end)
    return baseline_end, baseline_start, compare_end


@app.cell
def _(baseline_end, baseline_start, compare_end, engine, mo):
    _df = mo.sql(
        f"""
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
                    machine_id,
                    ts,
                    CASE WHEN ts < '{baseline_end}' THEN 0 ELSE 1 END AS period,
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
                    SELECT machine_id, pid, tid, period, quantile(0.5)(rq_share) as share
                    FROM taskstats_view
                    WHERE rq_share is not null
                    GROUP BY machine_id, pid, tid, period
                    ORDER BY share DESC
                )
                GROUP BY machine_id, pid, period
            )

        SELECT
            sc.service_name AS service_name,
            COALESCE(b.machine_id, c.machine_id) AS machine_id,
            COALESCE(b.pid, c.pid) AS pid,
            b.share AS baseline_rq,
            c.share AS compare_rq,
            pow(GREATEST(compare_rq, baseline_rq) - baseline_rq, 2)/GREATEST(baseline_rq, 0.01) AS score
        FROM (SELECT * FROM rq_share WHERE period = 0) b
        FULL OUTER JOIN (SELECT * FROM rq_share WHERE period = 1) c
            USING (machine_id, pid)
        LEFT JOIN service_context sc 
            ON ((b.machine_id = sc.machine_id AND sc.pid = b.pid) OR (c.machine_id = sc.machine_id AND c.pid = sc.pid))
        WHERE isFinite(score)
        ORDER BY score DESC
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
