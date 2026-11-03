import marimo

__generated_with = "0.13.6"
app = marimo.App(width="medium")


@app.cell
def _():
    return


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
def _(engine, iowait, mo):
    _df = mo.sql(
        f"""
        select distinct 
            ts_s, machine_id, bdev 
        from iowait 
        where 
            ts_s > '2026-11-02T11:50:10.515'
        limit 100
        """,
        engine=engine
    )
    return


@app.cell
def _():
    # from datetime import datetime
    # baseline_start = datetime.utcfromtimestamp(1793620670.346346)
    # baseline_end = datetime.utcfromtimestamp(1793620730.346346)
    # print(baseline_start, baseline_end)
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
        select distinct t.machine_id, t.pid, pod_name
        from taskstats t
        inner join process_context p
            on t.machine_id = p.machine_id and t.pid = p.pid
        inner join k8s k
            on p.machine_id = k.machine_id and p.cgroup = k.cgroup
        where 
            t.ts > '{baseline_start}' and t.ts < '{baseline_end}'
            and k.pod_name like '%movie-review-mongodb%'
        """,
        engine=engine
    )
    return


@app.cell
def _(baseline_end, baseline_start, engine, iowait, mo):
    _df = mo.sql(
        f"""
        select 
            pid, 
            bdev, 
            sum(total_time), 
            sum(hist0),
            sum(hist1),
            sum(hist2),
            sum(hist3),
            sum(hist4),
            sum(hist5),
            sum(hist6),
            sum(hist7),
            from iowait
        where
            ts_s > '{baseline_start}' and ts_s < '{baseline_end}'
            and pid in (2964017, 2963932, 2963961)
        group by pid, bdev
        """,
        engine=engine
    )
    return


@app.cell
def _(compare_end, compare_start, engine, iowait, mo):
    _df = mo.sql(
        f"""
        select 
            pid, 
            bdev, 
            sum(total_time), 
            sum(hist0),
            sum(hist1),
            sum(hist2),
            sum(hist3),
            sum(hist4),
            sum(hist5),
            sum(hist6),
            sum(hist7),
            from iowait
        where
            ts_s > '{compare_start}' and ts_s < '{compare_end}'
            and pid in (2964017, 2963932, 2963961)
        group by pid, bdev
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
