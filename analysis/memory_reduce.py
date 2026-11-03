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
    # 2026-11-02 16:10:28,492 [INFO] manager - found new baseline period [1793632168.2914486; 1793632228.2914486]
    # 2026-11-02 16:10:29,166 [INFO] manager.faults.service.memory - started memory reduce 8bf4d4e4-79fd-48f1-a9ce-7625625d05d1
    # 2026-11-02 16:11:29,355 [INFO] manager.faults.service.memory - recovered memory reduce 8bf4d4e4-79fd-48f1-a9ce-7625625d05d1
    # 2026-11-02 16:11:29,355 [INFO] manager - fault injection interval [1793632228.6833873; 1793632289.3554726]
    # 2026-11-02 16:11:29,511 [INFO] manager - online-boutique has restarts for NamespaceRestart(name='online-boutique')


    import datetime as dt
    from datetime import datetime
    baseline = [1793632168.2914486, 1793632228.2914486]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1793632228.6833873, 1793632289.3554726]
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
            taskstats_ AS (
                SELECT machine_id, pid, MIN(ts) AS min_ts, MAX(ts) AS max_ts 
                FROM taskstats
                WHERE ts > '{baseline_start}' AND ts < '{baseline_end}'
                GROUP BY machine_id, pid
            )

        SELECT DISTINCT t.machine_id, t.pid, t.min_ts, t.max_ts, k8s.namespace, k8s.pod_name, k8s.image_name
        FROM taskstats_ t
        LEFT JOIN process_context pc 
            ON t.machine_id = pc.machine_id AND t.pid = pc.pid
        LEFT JOIN  k8s 
            ON pc.machine_id = k8s.machine_id AND pc.cgroup = k8s.cgroup
        WHERE namespace = 'online-boutique' AND pod_name LIKE '%frontend%'
        """,
        engine=engine
    )
    return


@app.cell
def _(compare_end, compare_start, engine, k8s, mo, process_context, taskstats):
    _df = mo.sql(
        f"""
        WITH
            taskstats_ AS (
                SELECT machine_id, pid, MIN(ts) AS min_ts, MAX(ts) AS max_ts 
                FROM taskstats
                WHERE ts > '{compare_start}' AND ts < '{compare_end}'
                GROUP BY machine_id, pid
            )

        SELECT DISTINCT t.machine_id, t.pid, t.min_ts, t.max_ts, k8s.namespace, k8s.pod_name, k8s.image_name
        FROM taskstats_ t
        LEFT JOIN process_context pc 
            ON t.machine_id = pc.machine_id AND t.pid = pc.pid
        LEFT JOIN  k8s 
            ON pc.machine_id = k8s.machine_id AND pc.cgroup = k8s.cgroup
        WHERE namespace = 'online-boutique' AND pod_name LIKE '%frontend%'
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
