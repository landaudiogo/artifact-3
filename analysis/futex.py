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
    import pandas as pd
    import altair as alt

    return alt, mo


@app.cell
def _():
    # ✅
    # [1795876139.5210068, 1795876199.5210068] [1795876199.6074398, 1795876259.784449]
    # 2026-11-28 15:29:59,607 [INFO] manager - found new baseline period [1795876139.5210068; 1795876199.5210068]
    # 2026-11-28 15:29:59,701 [INFO] manager.faults.application.mongodb - execute mongodb fsync lock: MongodbFsyncLockParameters(uid='fe13b56a-e929-45f1-bbb3-088fad89e5b1', host='post-storage-mongodb.social-network', port='27017', user=None, password=None, lock_duration='0.8', interval='0.6')
    # 2026-11-28 15:30:59,784 [INFO] manager.faults.application.mongodb - recover mongodb fsync lock
    # 2026-11-28 15:30:59,784 [INFO] manager - fault injection interval [1795876199.6074398; 1795876259.784449]
    # 2026-11-28 15:31:00,145 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

    # ✅
    # [1796420818.5385833, 1796420878.5385833] [1796420878.7756126, 1796420942.827211]
    # 2026-12-04 22:47:58,775 [INFO] manager - found new baseline period [1796420818.5385833; 1796420878.5385833]
    # 2026-12-04 22:47:58,877 [INFO] manager.faults.application.mongodb - execute mongodb fsync lock: MongodbFsyncLockParameters(uid='afd8de74-9993-4953-b4e4-e702306ca07d', host='user-timeline-mongodb.social-network', port='27017', user=None, password=None, lock_duration='0.8', interval='0.6')
    # 2026-12-04 22:49:02,827 [INFO] manager.faults.application.mongodb - recover mongodb fsync lock
    # 2026-12-04 22:49:02,827 [INFO] manager - fault injection interval [1796420878.7756126; 1796420942.827211]
    # 2026-12-04 22:49:03,264 [INFO] manager - ['social-network'] had latency SLO violations during fault injection period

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
    baseline_start,
    compare_end,
    docker,
    engine,
    futex_wait,
    futex_wake,
    k8s,
    mo,
    process_context,
    taskstats,
):
    futexes = mo.sql(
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

            fwake AS (
                SELECT
                    machine_id,
            		ts_s,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		successful_count
                FROM futex_wake
                WHERE
                  ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wake_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(successful_count) AS total_wakes
            	FROM fwake
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),

            fwait AS (
                SELECT DISTINCT
                    machine_id,
            		ts_s,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		total_time, 
            		GREATEST(total_requests,1) AS total_requests
                FROM futex_wait
                WHERE
                    ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wait_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(total_requests) AS total_requests,
            		AVG(total_time)/1e9 AS avg_time
            	FROM fwait
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),

            wait_thread_wakes AS (   
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(fwake.successful_count) AS wait_thread_wakes
            	FROM (
            		SELECT DISTINCT 
            			machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset 
            		FROM fwait
            	) wait
            	INNER JOIN fwake
            		USING (machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset)
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
        	),

        	all_futexes AS (
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset 
            	FROM fwait
                UNION DISTINCT 
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset
            	FROM fwake
        	),

        	futex_stats AS (
                SELECT 
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        	),
            post_storage_futexes AS (
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset, total_wakes, total_requests, wait_threads_wake_share, avg_time
                FROM (
                    SELECT DISTINCT 
                        machine_id, pid, tid, sc.service_name, sc.latest_ts - sc.earliest_ts AS lifetime,
                    	futex_key_addr, futex_key_word, futex_key_offset
                    FROM fwait
                    LEFT JOIN service_context sc 
                    	USING (machine_id, pid)
                    WHERE sc.service_name LIKE '%currency-7896594b94-6zxrv%'
                ) pfutex
                LEFT JOIN futex_stats
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                -- HAVING total_wakes + total_requests < 10
        		WHERE avg_time < 0.9
            	ORDER BY avg_time DESC
                -- SELECT * FROM futex_stats
            ),
            application_fwait AS (
                SELECT machine_id, futex_key_addr, futex_key_word, futex_key_offset, ts_s, total_time/1e9 AS total_time
                FROM fwait
                INNER JOIN post_storage_futexes psf
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                ORDER BY machine_id, futex_key_addr, futex_key_word, futex_key_offset, ts_s
            )
        SELECT * 
        FROM application_fwait
        """,
        engine=engine
    )
    return (futexes,)


@app.cell
def _(alt, futexes):

    # replace _df with your data source
    _data = futexes
    _data["label"] = _data[["machine_id", "futex_key_addr", "futex_key_word", "futex_key_offset"]].astype(str).agg(" | ".join, axis=1)
    _data = _data.sort_values(["label", "ts_s"])
    _data["total_time_smooth"] = (
        _data.groupby("label")["total_time"]
        .transform(lambda s: s.rolling(window=25, center=True, min_periods=1).mean())
    )

    _chart = (
        alt.Chart(_data)
        .mark_bar()
        .encode(
            x=alt.X("ts_s", title="Timestamp (s)"),
            # y=alt.Y("total_time:Q", title="Total Time (smoothed)"),
            y=alt.Y("total_time_smooth:Q", title="Total Time (smoothed)"),
            color=alt.Color("label:N", title="Futex Key"),
            tooltip=["label:N", "ts_s:Q", "total_time_smooth:Q"],
        )
        .interactive()
    )


    _chart
    return


@app.cell
def _(
    baseline_end,
    baseline_start,
    compare_end,
    docker,
    engine,
    futex_wait,
    futex_wake,
    k8s,
    mo,
    process_context,
    taskstats,
):
    filtered_futexes = mo.sql(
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

            fwake AS (
                SELECT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		successful_count
                FROM futex_wake
                WHERE
                  ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wake_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(successful_count) AS total_wakes
            	FROM fwake
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),

            fwait AS (
                SELECT DISTINCT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		total_time, 
            		GREATEST(total_requests,1) AS total_requests
                FROM futex_wait
                WHERE
                    ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wait_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(total_requests) AS total_requests,
            		AVG(total_time)/1e9 AS avg_time
            	FROM fwait
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),
           	wait_thread_wakes AS (   
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(fwake.successful_count) AS wait_thread_wakes
            	FROM (
            		SELECT DISTINCT 
            			machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset 
            		FROM fwait
            	) wait
            	INNER JOIN fwake
            		USING (machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset)
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
        	),

        	all_futexes AS (
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset 
            	FROM fwait
                UNION DISTINCT 
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset
            	FROM fwake
        	),

            futex_stats AS (
                SELECT 
            		--futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		--stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        	),

        	period_wait_ts AS (
                SELECT 
            		ts_s, period, machine_id, futex_key_addr, futex_key_word, futex_key_offset,
            		SUM(total_time) AS total_time
                FROM fwait 
                GROUP BY ts_s, machine_id, futex_key_addr, futex_key_word, futex_key_offset, period
            ),

        	futex_period_stats AS (
                SELECT machine_id, futex_key_addr, futex_key_word, futex_key_offset, period, AVG(total_time)/1e9 AS avg_wait
                FROM period_wait_ts 
                GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset, period 
            ),

            futex_period_diff AS (
                SELECT 
                    machine_id, 
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
                    COALESCE(b.avg_wait, 0) AS baseline_wait,
                    COALESCE(c.avg_wait, 0) AS compare_wait,
                    pow(GREATEST(compare_wait, baseline_wait) - baseline_wait, 2)/GREATEST(baseline_wait, 0.01) AS wait_diff_score
                FROM (
                    SELECT * FROM futex_period_stats WHERE period = 0
                ) b 
                FULL OUTER JOIN (
                	SELECT * FROM futex_period_stats WHERE period = 1
                ) c
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                ORDER BY wait_diff_score DESC
            ),
         	filtered_futexes AS (
                SELECT 
                    --futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
                    --stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time,
                    wait_diff_score
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN futex_period_diff
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                WHERE 
            		(wait_diff_score > 10 and avg_time < 0.6) 
            		OR (total_wakes >= 5 AND wait_threads_wake_share > 0.7)
            		OR (total_wakes < 5 AND avg_time < 0.6)
            		-- OR (avg_time < 0.9)
        	)

        select ts_s, period, machine_id, pid, fs.*, sc.service_name, SUM(total_time)/1e9 AS total_time
        from filtered_futexes fs
        left join fwait
        	using (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        left join service_context sc 
        	using (machine_id, pid)
        WHERE sc.service_name LIKE '%post-storage-mongodb%'
        GROUP BY ts_s, period, machine_id, pid, sc.service_name, fs.*
        ORDER BY machine_id, pid, sc.service_name, futex_key_addr, futex_key_word, futex_key_offset, ts_s
        """,
        engine=engine
    )
    return (filtered_futexes,)


@app.cell
def _(alt, filtered_futexes):

    # replace _df with your data source
    _data = filtered_futexes
    _data["label"] = _data[[ "machine_id", "pid", "fs.futex_key_addr", "fs.futex_key_word", "fs.futex_key_offset" ]].astype(str).agg(" | ".join, axis=1)
    _data = _data.sort_values(["label", "ts_s"])
    _data["total_time_smooth"] = (
        _data.groupby("label")["total_time"]
        .transform(lambda s: s.rolling(window=25, center=True, min_periods=1).mean())
    )

    _chart = (
        alt.Chart(_data)
        .mark_bar()
        .encode(
            x=alt.X("ts_s", title="Timestamp (s)"),
            # y=alt.Y("total_time:Q", title="Total Time (smoothed)"),
            y=alt.Y("total_time_smooth:Q", title="Total Time (smoothed)"),
            color=alt.Color("label:N", title="pid"),
            tooltip=["label:N", "ts_s:Q", "total_time_smooth:Q"],
        )
        .interactive()
    )


    _chart
    return


@app.cell
def _(
    baseline_end,
    baseline_start,
    compare_end,
    compare_start,
    docker,
    engine,
    futex_wait,
    futex_wake,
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

            fwake AS (
                SELECT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		successful_count
                FROM futex_wake
                WHERE
                  ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wake_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(successful_count) AS total_wakes
            	FROM fwake
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),

            fwait AS (
                SELECT DISTINCT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		total_time, 
            		GREATEST(total_requests,1) AS total_requests
                FROM futex_wait
                WHERE
                    ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wait_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(total_requests) AS total_requests,
            		AVG(total_time)/1e9 AS avg_time
            	FROM fwait
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),
           	wait_thread_wakes AS (   
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(fwake.successful_count) AS wait_thread_wakes
            	FROM (
            		SELECT DISTINCT 
            			machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset 
            		FROM fwait
            	) wait
            	INNER JOIN fwake
            		USING (machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset)
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
        	),

        	all_futexes AS (
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset 
            	FROM fwait
                UNION DISTINCT 
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset
            	FROM fwake
        	),

            futex_stats AS (
                SELECT 
            		--futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		--stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        	),

        	period_wait_ts AS (
                SELECT 
            		ts_s, period, machine_id, futex_key_addr, futex_key_word, futex_key_offset,
            		SUM(total_time) AS total_time
                FROM fwait 
                GROUP BY ts_s, machine_id, futex_key_addr, futex_key_word, futex_key_offset, period
            ),

        	futex_period_stats AS (
                SELECT machine_id, futex_key_addr, futex_key_word, futex_key_offset, period, AVG(total_time)/1e9 AS avg_wait
                FROM period_wait_ts 
                GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset, period 
            ),

            futex_period_diff AS (
                SELECT 
                    machine_id, 
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
                    COALESCE(b.avg_wait, 0) AS baseline_wait,
                    COALESCE(c.avg_wait, 0) AS compare_wait,
                    pow(GREATEST(compare_wait, baseline_wait) - baseline_wait, 2)/GREATEST(baseline_wait, 0.01) AS wait_diff_score
                FROM (
                    SELECT * FROM futex_period_stats WHERE period = 0
                ) b 
                FULL OUTER JOIN (
                	SELECT * FROM futex_period_stats WHERE period = 1
                ) c
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                ORDER BY wait_diff_score DESC
            ),
         	filtered_futexes AS (
                SELECT 
                    --futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
                    --stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time,
                    wait_diff_score
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN futex_period_diff
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                WHERE 
            		(wait_diff_score > 10 and avg_time < 0.6) 
            		OR (total_wakes >= 5 AND wait_threads_wake_share > 0.7)
            		OR (total_wakes < 5 AND avg_time < 0.6)
            		-- OR (avg_time < 0.9)
        	),
        	application_period_futex AS (
                select 
            		period, 
            		machine_id,
            		pid,
            		sc.service_name,
            		CASE WHEN period = 0 THEN toDateTime('{baseline_end}') - toDateTime('{baseline_start}') ELSE toDateTime('{compare_end}') - toDateTime('{compare_start}') END AS period_duration,
            		SUM(total_time)/(period_duration*1e9) AS total_time,
            		SUM(fs.total_requests) AS total_requests
                from filtered_futexes fs
                left join fwait
                	using (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                left join service_context sc
                	using (machine_id, pid)
                GROUP BY period, machine_id, pid, sc.service_name
                ORDER BY machine_id, pid, sc.service_name
            )
        SELECT 
            COALESCE(b.machine_id, c.machine_id) AS machine_id,
            COALESCE(b.pid, c.pid) AS pid,
            COALESCE(b.service_name, c.service_name) AS service_name,
            COALESCE(b.total_time, 0) AS baseline_total,
            COALESCE(c.total_time, 0) AS compare_total,
            (GREATEST(baseline_total, compare_total) - baseline_total)/GREATEST(baseline_total, 0.01) AS score
        FROM (SELECT * FROM application_period_futex WHERE period = 0) b
        FULL OUTER JOIN (SELECT * FROM application_period_futex WHERE period = 1) c
        	USING (machine_id, pid)
        ORDER BY score DESC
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
    futex_wait,
    futex_wake,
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

            fwake AS (
                SELECT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		successful_count
                FROM futex_wake
                WHERE
                  ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wake_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(successful_count) AS total_wakes
            	FROM fwake
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),

            fwait AS (
                SELECT DISTINCT
                    machine_id,
            		ts_s,
            		CASE WHEN ts_s < '{baseline_end}' THEN 0 ELSE 1 END AS period,
            		pid,
                    tid,
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
            		total_time, 
            		GREATEST(total_requests,1) AS total_requests
                FROM futex_wait
                WHERE
                    ts_s > '{baseline_start}' AND ts_s < '{compare_end}'
            ),

            wait_aggregates AS (
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(total_requests) AS total_requests,
            		AVG(total_time)/1e9 AS avg_time
            	FROM fwait
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
            ),
           	wait_thread_wakes AS (   
            	SELECT 
            		machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		SUM(fwake.successful_count) AS wait_thread_wakes
            	FROM (
            		SELECT DISTINCT 
            			machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset 
            		FROM fwait
            	) wait
            	INNER JOIN fwake
            		USING (machine_id, tid, futex_key_addr, futex_key_word, futex_key_offset)
            	GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset
        	),

        	all_futexes AS (
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset 
            	FROM fwait
                UNION DISTINCT 
                SELECT DISTINCT machine_id, futex_key_addr, futex_key_word, futex_key_offset
            	FROM fwake
        	),

            futex_stats AS (
                SELECT 
            		--futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
            		--stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        	),

        	period_wait_ts AS (
                SELECT 
            		ts_s, period, machine_id, futex_key_addr, futex_key_word, futex_key_offset,
            		SUM(total_time) AS total_time
                FROM fwait 
                GROUP BY ts_s, machine_id, futex_key_addr, futex_key_word, futex_key_offset, period
            ),

        	futex_period_stats AS (
                SELECT machine_id, futex_key_addr, futex_key_word, futex_key_offset, period, AVG(total_time)/1e9 AS avg_wait
                FROM period_wait_ts 
                GROUP BY machine_id, futex_key_addr, futex_key_word, futex_key_offset, period 
            ),

            futex_period_diff AS (
                SELECT 
                    machine_id, 
                    futex_key_addr,
                    futex_key_word,
                    futex_key_offset,
                    COALESCE(b.avg_wait, 0) AS baseline_wait,
                    COALESCE(c.avg_wait, 0) AS compare_wait,
                    pow(GREATEST(compare_wait, baseline_wait) - baseline_wait, 2)/GREATEST(baseline_wait, 0.01) AS wait_diff_score
                FROM (
                    SELECT * FROM futex_period_stats WHERE period = 0
                ) b 
                FULL OUTER JOIN (
                	SELECT * FROM futex_period_stats WHERE period = 1
                ) c
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                ORDER BY wait_diff_score DESC
            ),
         	filtered_futexes AS (
                SELECT 
                    --futex key
                    machine_id, futex_key_addr, futex_key_word, futex_key_offset, 
                    --stats
                    wake.total_wakes AS total_wakes, 
                    wait.total_requests, 
                    COALESCE(wtw.wait_thread_wakes, 0)/total_wakes wait_threads_wake_share, 
                    wait.avg_time,
                    wait_diff_score
                FROM all_futexes af
                LEFT JOIN wake_aggregates wake
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_aggregates wait
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN wait_thread_wakes wtw 
                    USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                LEFT JOIN futex_period_diff
                	USING (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
                WHERE 
            		(wait_diff_score > 10 and avg_time < 0.6) 
            		OR (total_wakes >= 5 AND wait_threads_wake_share > 0.7)
            		OR (total_wakes < 5 AND avg_time < 0.6)
        	)

        select DISTINCT sc.service_name, fs.*
        from filtered_futexes fs
        left join fwait
        	using (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        left join service_context sc 
        	using (machine_id, pid)
        WHERE 
            sc.service_name LIKE '%profile-hotel-reservation-hotelres-65c5f5c787-7hhwn%'
            OR sc.service_name LIKE '%user-timeline-mongodb%'
        ORDER BY sc.service_name, avg_time DESC
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
