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
            sc.namespace,
    		sc.service_name,
    		CASE WHEN period = 0 THEN toDateTime('{baseline_end}') - toDateTime('{baseline_start}') ELSE toDateTime('{compare_end}') - toDateTime('{compare_start}') END AS period_duration,
    		SUM(total_time)/(period_duration*1e9) AS total_time,
    		SUM(fs.total_requests) AS total_requests
        from filtered_futexes fs
        left join fwait
        	using (machine_id, futex_key_addr, futex_key_word, futex_key_offset)
        left join service_context sc
        	using (machine_id, pid)
        GROUP BY period, machine_id, pid, sc.service_name, sc.namespace
        ORDER BY machine_id, pid, sc.service_name
    )
SELECT 
    COALESCE(b.machine_id, c.machine_id) AS machine_id,
    COALESCE(b.pid, c.pid) AS pid,
    COALESCE(b.namespace, c.namespace) AS namespace,
    COALESCE(b.service_name, c.service_name) AS service_name,
    COALESCE(b.total_time, 0) AS baseline_total,
    COALESCE(c.total_time, 0) AS compare_total,
    (GREATEST(baseline_total, compare_total) - baseline_total)/GREATEST(baseline_total, 0.01) AS score
FROM (SELECT * FROM application_period_futex WHERE period = 0) b
FULL OUTER JOIN (SELECT * FROM application_period_futex WHERE period = 1) c
	USING (machine_id, pid)
ORDER BY score DESC
