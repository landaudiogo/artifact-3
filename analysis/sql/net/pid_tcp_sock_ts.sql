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
