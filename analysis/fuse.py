import clickhouse_connect
import os
import pandas as pd
import numpy as np
import datetime as dt
import json

from datetime import datetime
from pathlib import Path


_password = os.environ.get("CLICKHOUSE_PASSWORD", "secret-password")
engine = clickhouse_connect.get_client(
    host="localhost",
    user="default",
    secure=False,
    port=8123,
    password=_password,
)

timestamps = {}
faults = json.loads(Path("faults.json").read_text())
fault = faults[14]
baseline = fault["baseline"]
timestamps["baseline_start"] = datetime.fromtimestamp(baseline[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
timestamps["baseline_end"] = datetime.fromtimestamp(baseline[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
print(baseline)

compare = fault["compare"]
timestamps["compare_start"] = datetime.fromtimestamp(compare[0], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
timestamps["compare_end"] = datetime.fromtimestamp(compare[1], dt.UTC).strftime("%Y-%m-%dT%H:%M:%S")
print(compare)


print("calculating cpu score")
sql = Path(__file__).parent.joinpath("sql/cpu.sql").read_text().format(**timestamps)
cpu = engine.query_df(sql)
cpu["label"] = cpu[["machine_id", "pid", "service_name"]].astype(str).agg(" | ".join, axis=1)
cpu["type"] = "cpu_rq"
result = cpu.loc[:, ["label", "type", "score"]]

print("calculating futex score")
sql = Path(__file__).parent.joinpath("sql/futex.sql").read_text().format(**timestamps)
futex = engine.query_df(sql)
futex["label"] = futex[["machine_id", "pid", "service_name"]].astype(str).agg(" | ".join, axis=1) 
futex["type"] = "futex"
result = pd.concat([result, futex.loc[:, ["label", "type", "score"]]], ignore_index=True)

print("calculating iowait score")
sql = Path(__file__).parent.joinpath("sql/iowait/histogram.sql").read_text().format(**timestamps)
histogram = engine.query_df(sql)
sql = Path(__file__).parent.joinpath("sql/iowait/uninterruptible.sql").read_text().format(**timestamps)
uninterruptible = engine.query_df(sql)
joined = histogram.merge(uninterruptible, on=["machine_id", "pid", "service_name"], how="inner", suffixes=("_histogram", "_uninterruptible"))
joined["score"] = joined["score_histogram"] * joined["score_uninterruptible"]
joined["label"] = joined[["machine_id", "pid", "service_name", "bdev"]].astype(str).agg(" | ".join, axis=1) 
joined["type"] = "iowait"
result = pd.concat([result, joined.loc[:, ["label", "type", "score"]]], ignore_index=True)

print("calculating network score")
sql = Path(__file__).parent.joinpath("sql/net/pid_tcp_sock_ts.sql").read_text().format(**timestamps)
engine.query(sql)
sql = Path(__file__).parent.joinpath("sql/net/pid_tcp_pid_lookup.sql").read_text().format(**timestamps)
engine.query(sql)
sql = Path(__file__).parent.joinpath("sql/net/net.sql").read_text().format(**timestamps)
net = engine.query_df(sql)
net["label"] = (
    net[["send_machine_id", "send_service"]].astype(str).agg(" | ".join, axis=1)
    + " -> "
    + net[["recv_machine_id", "recv_service"]].astype(str).agg(" | ".join, axis=1)
)
net["type"] = np.where(net["has_restarts"] == 0, "network-link", "pod_restart")
result = pd.concat([result, net.loc[:, ["label", "type", "score"]]], ignore_index=True)

result = result.loc[result["score"] > 1, :].dropna().sort_values(by="score", ascending=False)

for _, row in result.head(10).iterrows():
    print(f"{row["score"]:.2f}", row["type"], row["label"])
