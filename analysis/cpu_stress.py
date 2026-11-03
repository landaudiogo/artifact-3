import marimo

__generated_with = "0.13.6"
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
    # 2026-11-02 16:12:00,350 [INFO] manager - found new baseline period [1793632260.1357527; 1793632320.1357527]
    # 2026-11-02 16:12:00,711 [INFO] manager.faults.service.cpu - started cpu stress 85aea956-d12c-4a7f-acb9-a79bcbf639e1
    # 2026-11-02 16:13:00,925 [INFO] manager.faults.service.cpu - recovered cpu stress 85aea956-d12c-4a7f-acb9-a79bcbf639e1
    # 2026-11-02 16:13:00,925 [INFO] manager - fault injection interval [1793632320.5365734; 1793632380.9254303]
    # 2026-11-02 16:13:01,065 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    import datetime as dt
    from datetime import datetime
    baseline = [1793632260.1357527, 1793632320.1357527]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1793632320.5365734, 1793632380.9254303]
    compare_start = datetime.fromtimestamp(compare[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    compare_end = datetime.fromtimestamp(compare[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(compare_start, compare_end)
    return baseline_end, baseline_start, compare_end, compare_start


@app.cell
def _(
    baseline_end,
    baseline_start,
    engine,
    k8s,
    mo,
    process_context,
    taskstats,
):
    _df = mo.sql(
        f"""
        WITH
            taskstats_view AS (
                SELECT 
                    machine_id,
                    ts, 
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
                        WHERE (ts > '{baseline_start}' AND ts < '{baseline_end}')
                    )
                )
                WHERE 
                    time_diff IS NOT NULL
            ),
            rq_share AS (
                SELECT machine_id, pid, SUM(rq_share) as share
                FROM taskstats_view 
                WHERE rq_share is not null and rq_share > 0.01
                GROUP BY machine_id, pid
                ORDER BY share DESC
            )
        SELECT rq.*
        FROM rq_share rq
        LEFT JOIN (SELECT DISTINCT * FROM process_context) p 
            ON rq.machine_id = p.machine_id AND rq.pid = p.pid
        LEFT JOIN (SELECT DISTINCT * FROM k8s) k8s 
            ON p.machine_id = k8s.machine_id AND p.cgroup = k8s.cgroup
        WHERE k8s.pod_name LIKE '%post-storage-mongodb%'
        """,
        engine=engine
    )
    return


@app.cell
def _(compare_end, compare_start, engine, k8s, mo, process_context, taskstats):
    _df = mo.sql(
        f"""
        WITH
            taskstats_view AS (
                SELECT 
                    machine_id,
                    ts, 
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
                        WHERE (ts > '{compare_start}' AND ts < '{compare_end}')
                    )
                )
                WHERE 
                    time_diff IS NOT NULL
            ),
            rq_share AS (
                SELECT machine_id, pid, SUM(rq_share) as share
                FROM taskstats_view 
                WHERE rq_share is not null and rq_share > 0.01
                GROUP BY machine_id, pid
                ORDER BY share DESC
            )
        SELECT rq.*
        FROM rq_share rq
        LEFT JOIN (SELECT DISTINCT * FROM process_context) p 
            ON rq.machine_id = p.machine_id AND rq.pid = p.pid
        LEFT JOIN (SELECT DISTINCT * FROM k8s) k8s 
            ON p.machine_id = k8s.machine_id AND p.cgroup = k8s.cgroup
        WHERE k8s.pod_name LIKE '%post-storage-mongodb%'
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
