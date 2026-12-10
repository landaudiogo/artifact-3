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
