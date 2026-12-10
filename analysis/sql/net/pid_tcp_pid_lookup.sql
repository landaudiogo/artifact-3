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
