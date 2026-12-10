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
    # 
    # [1793620670.346346, 1793620730.346346] - [1793620730.6232169, 1793620791.7866766]
    # media-microservices: movie-review-mongodb

    import datetime as dt
    from datetime import datetime
    baseline = [1794478767.8532436, 1794478827.8532436]
    baseline_start = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    baseline_end = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
    print(baseline_start, baseline_end)

    compare = [1794478828.0823908, 1794478888.3316834]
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
):
    _df = mo.sql(
        f"""
        WITH
            service_context AS (
                SELECT DISTINCT
                    t.machine_id AS machine_id, 
                    t.pid AS pid,
                    t.earliest_ts,
                    t.latest_ts,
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
            uninterruptible_share AS (
                SELECT machine_id, pid, period, MAX(share) as share FROM (
                    SELECT 
            			machine_id, pid, tid, period, 
            			CASE WHEN period = 0 THEN 
            				toDateTime('{baseline_end}') - toDateTime('{baseline_start}') 
            			ELSE 
            				toDateTime('{compare_end}') - toDateTime('{compare_start}') 
            			END AS period_duration,
            			SUM(uninterruptible_share)/period_duration as share
                    FROM taskstats_view
                    WHERE uninterruptible_share is not null
                    GROUP BY machine_id, pid, tid, period
                    ORDER BY share DESC
                )
                GROUP BY machine_id, pid, period
            )

        SELECT
            sc.service_name AS service_name,
            sc.earliest_ts,
            sc.latest_ts,
            COALESCE(b.machine_id, c.machine_id) AS machine_id,
            COALESCE(b.pid, c.pid) AS pid,
            b.share AS baseline_share,
            c.share AS compare_share,
            (GREATEST(compare_share, baseline_share) - baseline_share)/GREATEST(baseline_share, 0.01) AS score
        FROM (SELECT * FROM uninterruptible_share WHERE period = 0) b
        FULL OUTER JOIN (SELECT * FROM uninterruptible_share WHERE period = 1) c
            USING (machine_id, pid)
        LEFT JOIN service_context sc 
            ON ((b.machine_id = sc.machine_id AND sc.pid = b.pid) OR (c.machine_id = sc.machine_id AND c.pid = sc.pid))
        ORDER BY score DESC
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(
    baseline_end,
    baseline_start,
    compare_end,
    docker,
    engine,
    iowait,
    k8s,
    mo,
    process_context,
    taskstats,
):
    _df = mo.sql(
        f"""
        WITH
            service_context AS (
                SELECT DISTINCT
                    t.machine_id AS machine_id, 
                    t.pid AS pid,
                    t.earliest_ts,
                    t.latest_ts,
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
            period_request_latency AS (
                SELECT 
                    i.machine_id, 
                    pid, 
                    bdev, 
                    op, 
                    period, 
                    SUM(total_time)/(SUM(total_requests)*1e9) AS avg_request_latency, countIf(total_requests > 0) AS nsamples,
                    sumForEach(histogram) AS period_histogram
                FROM (
                    SELECT 
                        machine_id, 
                        pid,  
                        bdev,
                        op,
                        total_time, 
                        total_requests,
                        [hist0, hist1, hist2, hist3, hist4, hist5, hist6, hist7] AS histogram,
                        CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period
                    FROM iowait
                    WHERE ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
                ) i
                GROUP BY machine_id, pid, bdev, op, period
            )
        SELECT
            sc.service_name,
            COALESCE(b.machine_id, c.machine_id) AS machine_id,
            COALESCE(b.pid, c.pid) AS pid,
            COALESCE(b.bdev, c.bdev) AS bdev,
            COALESCE(b.op, c.op) AS op,
            b.nsamples AS baseline_samples,
            c.nsamples AS compare_samples,
            b.period_histogram,
            c.period_histogram,
            b.avg_request_latency AS baseline_request_latency,
            c.avg_request_latency AS compare_request_latency,
            pow(GREATEST(compare_request_latency, baseline_request_latency) - baseline_request_latency, 2)/GREATEST(baseline_request_latency, 0.01) AS score
        FROM (SELECT * FROM period_request_latency WHERE period = 0) b
        FULL OUTER JOIN (SELECT * FROM period_request_latency WHERE period = 1) c
            USING (machine_id, pid, bdev, op)
        LEFT JOIN service_context sc 
            ON ((b.machine_id = sc.machine_id AND sc.pid = b.pid) OR (c.machine_id = sc.machine_id AND c.pid = sc.pid))
        ORDER BY score DESC
        LIMIT 10
        """,
        engine=engine
    )
    return


@app.cell
def _(
    baseline_end,
    baseline_start,
    compare_end,
    docker,
    engine,
    iowait,
    k8s,
    mo,
    process_context,
    taskstats,
):
    _df = mo.sql(
        f"""
        WITH
            service_context AS (
                SELECT DISTINCT
                    t.machine_id AS machine_id,
                    t.pid AS pid,
                    t.earliest_ts,
                    t.latest_ts,
                    pc.cgroup AS cgroup,
                    COALESCE(k8s.pod_name, d.name, t.comm) AS service_name,
                    k8s.namespace AS namespace
                FROM (
                    SELECT
                        machine_id,
                        pid,
                        STRING_AGG(DISTINCT comm) AS comm,
                        MIN(ts) AS earliest_ts,
                        MAX(ts) AS latest_ts
                    FROM taskstats
                    WHERE ts > '{baseline_start}'
                      AND ts < '{compare_end}'
                      AND pid = tid
                    GROUP BY machine_id, pid
                ) AS t
                LEFT JOIN process_context pc
                    ON pc.machine_id = t.machine_id
                   AND pc.pid = t.pid
                LEFT JOIN k8s
                    ON k8s.machine_id = pc.machine_id
                   AND k8s.cgroup = pc.cgroup
                LEFT JOIN docker d
                    ON d.machine_id = pc.machine_id
                   AND d.cgroup = pc.cgroup
            ),

            period_aggregates AS (
                SELECT
                    machine_id,
                    pid,
                    bdev,
                    op,
                    period,

                    sum(total_time) / 1e9 AS total_time_s,
                    sum(total_requests) AS total_requests,

                    sumForEach(histogram) AS period_histogram

                FROM (
                    SELECT
                        machine_id,
                        pid,
                        bdev,
                        op,
                        total_time,
                        total_requests,

                        [hist0, hist1, hist2, hist3,
                         hist4, hist5, hist6, hist7] AS histogram,

                        CASE
                            WHEN ts_s < '{baseline_end}' THEN 0
                            ELSE 1
                        END AS period

                    FROM iowait
                    WHERE ts_s > '{baseline_start}'
                      AND ts_s < '{compare_end}'
                )
                GROUP BY machine_id, pid, bdev, op, period
            ),
            --

            period_stats AS (
                SELECT
                    *,

                    total_time_s / total_requests AS avg_latency

                FROM period_aggregates
                WHERE total_requests > 0
            ),

            period_bucket_bounds AS (
                SELECT
                    *,

                    /* Lower bucket boundaries, in seconds */

                    [
                        0.0000001,
                        0.000001,
                        0.00001,
                        0.0001,
                        0.001,
                        0.01,
                        0.1,
                        1.
                    ] AS bucket_lowers,

                    /* Upper bucket boundaries, in seconds.
                       The final bucket has a dynamic upper bound. */

                    [
                        0.000001,
                        0.00001,
                        0.0001,
                        0.001,
                        0.01,
                        0.1,
                        1.,
                        greatest(10., avg_latency)
                    ] AS bucket_uppers

                FROM period_stats
            ),

            period_bucket_moments AS (
                SELECT
                    *,

                    /* Expected value of each log-uniform bucket */

                    arrayMap(
                        (a, b) ->
                            (b - a) / ln(b / a),
                        bucket_lowers,
                        bucket_uppers
                    ) AS bucket_means,

                    /* Expected squared value of each bucket */

                    arrayMap(
                        (a, b) ->
                            (b * b - a * a) / (2. * ln(b / a)),
                        bucket_lowers,
                        bucket_uppers
                    ) AS bucket_second_moments

                FROM period_bucket_bounds
            ),

            period_latency AS (
                SELECT
                    *,

                    /*
                     * Sum of expected squared deviations from the
                     * actual observed average.
                     *
                     * Includes:
                     *  - variance within each bucket
                     *  - variance between bucket means
                     */

                    arraySum(
                        arrayMap(
                            (n, m, m2) ->
                                n * greatest(
                                    0.,
                                    m2 - 2. * avg_latency * m
                                       + avg_latency * avg_latency
                                ),
                            period_histogram,
                            bucket_means,
                            bucket_second_moments
                        )
                    ) AS squared_deviation_sum,

                    /*
                     * Sample variance estimate.
                     * The actual average is retained from total_time.
                     */

                    squared_deviation_sum
                        / greatest(total_requests - 1, 1)
                        AS estimated_variance,

                    sqrt(
                        estimated_variance / total_requests
                    ) AS standard_error,

                    1.96 * standard_error AS confidence_margin

                FROM period_bucket_moments
            ),

            comparison AS (
                SELECT
                    sc.service_name,

                    COALESCE(b.machine_id, c.machine_id) AS machine_id,
                    COALESCE(b.pid, c.pid) AS pid,
                    COALESCE(b.bdev, c.bdev) AS bdev,
                    COALESCE(b.op, c.op) AS op,

                    b.total_requests AS baseline_requests,
                    c.total_requests AS compare_requests,


                    b.period_histogram AS baseline_histogram,
                    c.period_histogram AS compare_histogram,

                    -- b.sufficient_samples AS baseline_valid,
                    -- c.sufficient_samples AS compare_valid,

                    b.avg_latency AS baseline_request_latency,
                    c.avg_latency AS compare_request_latency,

                    b.estimated_variance AS baseline_variance,
                    c.estimated_variance AS compare_variance,

                    b.standard_error AS baseline_standard_error,
                    c.standard_error AS compare_standard_error,

                    b.confidence_margin AS baseline_confidence_margin,
                    c.confidence_margin AS compare_confidence_margin

                FROM (
                    SELECT *
                    FROM period_latency
                    WHERE period = 0
                ) b

                FULL OUTER JOIN (
                    SELECT *
                    FROM period_latency
                    WHERE period = 1
                ) c

                USING (machine_id, pid, bdev, op)

                LEFT JOIN service_context sc
                    ON (
                        (b.machine_id = sc.machine_id AND sc.pid = b.pid)
                        OR
                        (c.machine_id = sc.machine_id AND sc.pid = c.pid)
                    )
            ),

            comparison_stats AS (
                SELECT
                    *,

                    compare_request_latency - baseline_request_latency
                        AS latency_increase,

                    sqrt(
                        pow(baseline_standard_error, 2)
                        + pow(compare_standard_error, 2)
                    ) AS difference_standard_error

                    -- baseline_valid AND compare_valid
                    --     AS statistically_valid

                FROM comparison
            )

        SELECT
            *,

            /* Baseline 95% confidence interval */

            if(
                true,
                baseline_request_latency - baseline_confidence_margin,
                NULL
            ) AS baseline_ci_lower,

            if(
                true,
                baseline_request_latency + baseline_confidence_margin,
                NULL
            ) AS baseline_ci_upper,

            /* Comparison 95% confidence interval */

            if(
                true,
                compare_request_latency - compare_confidence_margin,
                NULL
            ) AS compare_ci_lower,

            if(
                true,
                compare_request_latency + compare_confidence_margin,
                NULL
            ) AS compare_ci_upper,

            /* Difference 95% confidence interval */

            if(
                true,
                latency_increase - 1.96 * difference_standard_error,
                NULL
            ) AS difference_ci_lower,

            if(
                true,
                latency_increase + 1.96 * difference_standard_error,
                NULL
            ) AS difference_ci_upper,

            /* Confidence-adjusted regression score */

            if(
                true,

                pow(
                    greatest(
                        0.,
                        latency_increase
                            - 1.96 * difference_standard_error
                    ),
                    2
                ) / greatest(baseline_request_latency, 0.01),

                NULL
            ) AS score

        FROM comparison_stats

        ORDER BY
            -- isNotNull(score) DESC,
            score DESC
        """,
        engine=engine
    )
    return


@app.cell
def _(
    baseline_end,
    baseline_start,
    compare_end,
    docker,
    engine,
    iowait,
    k8s,
    mo,
    process_context,
    taskstats,
):
    timeseries = mo.sql(
        f"""
        WITH
            service_context AS (
                SELECT DISTINCT
                    t.machine_id AS machine_id, 
                    t.pid AS pid,
                    t.earliest_ts,
                    t.latest_ts,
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
            request_latency_timeseries AS (
                SELECT 
                    ts_s,
                    machine_id, 
                    pid,  
                    bdev,
                    op,
                    sector_cnt,
                    total_time, 
                    total_requests,
                    [hist0, hist1, hist2, hist3, hist4, hist5, hist6, hist7] AS histogram,
                    CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period
                FROM iowait
                WHERE ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            )
        SELECT 
            ts_s,
            period,
            machine_id, 
            pid,  
            bdev,
            op,
            total_time,
            total_requests,
            sector_cnt,
            histogram,
            total_time/(total_requests*1e9) AS avg_latency
        FROM request_latency_timeseries
        LEFT JOIN service_context
            USING (machine_id, pid)
        WHERE
            machine_id = 1458171939 AND pid = 3277980 AND bdev = 266338310 AND op = 1
            -- machine_id = 1458171939 AND pid = 2964012 AND bdev = 266338310 AND op = 1
            -- machine_id = 651682148 AND pid = 3277980 AND bdev = 8388610 AND op = 1
        ORDER BY machine_id, pid, bdev, op, ts_s
        """,
        engine=engine
    )
    return (timeseries,)


@app.cell
def _(timeseries):
    import altair as alt

    _data = timeseries.loc[:, timeseries.columns[timeseries.columns != "histogram"]]
    _data["label"] = _data[["machine_id", "pid", "bdev", "op"]].astype(str).agg(" | ".join, axis=1)
    _data

    (
        alt.Chart(_data)
            .mark_bar()
            .encode(x="ts_s", y="avg_latency", color=alt.Color("label:N"))
            .interactive()
    )
    return


if __name__ == "__main__":
    app.run()
