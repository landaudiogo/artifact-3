
#!/usr/bin/env python3

import argparse
import os
import warnings
import requests

import numpy as np
import pandas as pd

from RCAEval.e2e import (
    baro,
    causalrca,
    circa,
    cloudranger,
    easyrca,
    microcause,
    microrank,
)

warnings.filterwarnings("ignore")

PROM_URL = os.getenv(
    "PROMETHEUS_URL",
    "http://localhost:9090"
)

NAMESPACES = ".*"


# ============================================================
# Prometheus queries
# ============================================================

QUERIES = {
    "cpu": f"""
        sum by (namespace,pod) (
            rate(container_cpu_usage_seconds_total{{
                image!="",
                job="kubelet",
                metrics_path="/metrics/cadvisor",
                # namespace=~"{NAMESPACES}"
            }}[1m])
        )
    """,

    "mem": f"""
        sum by (namespace,pod) (
            container_memory_working_set_bytes{{
                job="kubelet",
                metrics_path="/metrics/cadvisor",
                container!="",
                image!="",
                # namespace=~"{NAMESPACES}"
            }}
        )
    """,

    "diskio": f"""
        sum by(namespace,pod) (
            rate(container_fs_reads_bytes_total{{
                job="kubelet",
                metrics_path="/metrics/cadvisor",
                container!="",
                # namespace=~"{NAMESPACES}"
            }}[1m])
            +
            rate(container_fs_writes_bytes_total{{
                job="kubelet",
                metrics_path="/metrics/cadvisor",
                container!="",
                # namespace=~"{NAMESPACES}"
            }}[1m])
        )
    """,

    "socket": f"""
        sum by(namespace,pod) (
            container_sockets{{
                image!="",
                job="kubelet",
                metrics_path="/metrics/cadvisor",
                # namespace=~"{NAMESPACES}"
            }}
        )
    """,

    "workload": f"""
        sum by(namespace,service_name) (
            rate(traces_span_metrics_calls_total{{
                namespace=~"{NAMESPACES}"
            }}[1m])
        )
    """,

    "latency-50": f"""
        histogram_quantile(
            0.5,
            sum by(namespace,service_name,le) (
                rate(traces_span_metrics_duration_milliseconds_bucket{{
                    # namespace=~"{NAMESPACES}"
                }}[1m])
            )
        )
    """,

    "latency-90": f"""
        histogram_quantile(
            0.9,
            sum by(namespace,service_name,le) (
                rate(traces_span_metrics_duration_milliseconds_bucket{{
                    # namespace=~"{NAMESPACES}"
                }}[1m])
            )
        )
    """,
}


# ============================================================
# Prometheus helpers
# ============================================================

def query_prometheus(query, start, end, step):
    response = requests.get(
        f"{PROM_URL}/api/v1/query_range",
        params={
            "query": query,
            "start": start,
            "end": end,
            "step": step,
        },
        timeout=120,
    )

    response.raise_for_status()

    result = response.json()

    if result["status"] != "success":
        raise RuntimeError(
            f"Prometheus query failed: {result}"
        )

    return result["data"]["result"]


def pod_to_service(pod):
    parts = pod.split("-")
    return "-".join(parts[:-2]) if len(parts) >= 3 else pod


# ============================================================
# Metric collection
# ============================================================

def collect_metrics(start, end, step):
    """
    Collect metrics from Prometheus over a given time window.

    Returns a DataFrame:
        time | service_cpu | service_mem | ...
    """

    rows = {}
    columns = set()

    for metric in ("cpu", "mem", "diskio", "socket"):

        results = query_prometheus(
            QUERIES[metric],
            start,
            end,
            step,
        )

        for series in results:

            pod = series["metric"].get("pod")
            namespace = series["metric"].get("namespace")

            if not pod:
                continue

            service = pod_to_service(pod)
            column = f"{namespace}:{service}:{metric}"

            columns.add(column)

            for timestamp, value in series["values"]:

                timestamp = int(float(timestamp))

                try:
                    value = float(value)
                except (ValueError, TypeError):
                    value = np.nan

                rows.setdefault(timestamp, {})
                rows[timestamp][column] = (
                    rows[timestamp].get(column, 0) + value
                )

    for metric in (
        "workload",
        # "latency-50",
        "latency-90",
    ):

        results = query_prometheus(
            QUERIES[metric],
            start,
            end,
            step,
        )

        for series in results:

            service = series["metric"].get("service_name")
            namespace = series["metric"].get("namespace")

            if not service:
                continue

            column = f"{namespace}:{service}:{metric}"
            columns.add(column)

            for timestamp, value in series["values"]:

                timestamp = int(float(timestamp))

                try:
                    value = float(value)
                except (ValueError, TypeError):
                    value = np.nan

                rows.setdefault(timestamp, {})
                rows[timestamp][column] = value

    if not rows:
        raise RuntimeError(
            f"No Prometheus metrics found between {start} and {end}"
        )

    df = pd.DataFrame.from_dict(rows, orient="index")
    df.index.name = "time"

    df = df.sort_index()
    df = df.reindex(columns=sorted(columns))
    df = df.reset_index()

    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.ffill().fillna(0)

    return df


# ============================================================
# RCA execution
# ============================================================

def run_rca(
    method,
    baseline_start,
    baseline_end,
    compare_start,
    compare_end,
    step,
):

    print("Collecting baseline metrics...")

    baseline = collect_metrics(
        baseline_start,
        baseline_end,
        step,
    )

    print("Collecting comparison metrics...")

    compare = collect_metrics(
        compare_start,
        compare_end,
        step,
    )

    # Concatenate baseline and comparison windows.
    data = pd.concat(
        [baseline, compare],
        ignore_index=True,
    )

    # Ensure identical metric columns.
    metric_columns = sorted(
        set(baseline.columns) & set(compare.columns)
    )

    data = data[metric_columns]

    # RCAEval expects the time column.
    data = data.sort_values("time").reset_index(drop=True)

    # Comparison window starts here.
    inject_time = len(baseline)

    # Number of metric nodes.
    num_nodes = len(data.columns) - 1

    # Select SLI.
    sli = None
    # sli = "frontend_latency"

    # if sli not in data.columns:
    #     latency_columns = [
    #         c for c in data.columns
    #         if c.endswith("_latency-90")
    #     ]

    #     if latency_columns:
    #         sli = latency_columns[0]

    # if sli not in data.columns:
    #     raise ValueError(
    #         "Could not identify an SLI column."
    #     )

    print("\nRunning RCA...")
    print(f"Method: {method}")
    print(f"SLI: {sli}")
    print(f"Metric nodes: {num_nodes}")
    print(f"Baseline samples: {len(baseline)}")
    print(f"Comparison samples: {len(compare)}")

    func = globals()[method]

    from argparse import Namespace

    run_args = Namespace()
    run_args.root_path = os.getcwd()
    run_args.data_path = None

    output = func(
        data,
        compare_start,
        dataset="online-boutique",
        anomalies=None,
        dk_select_useful=False,
        sli=sli,
        verbose=False,
        n_iter=num_nodes,
        args=run_args,
    )
    # print(output)

    ranks = output.get("ranks", [])[:10]

    print("\n========== RCA RESULTS ==========")

    for i, root_cause in enumerate(ranks, 1):
        print(f"{i:2d}. {root_cause}")

    print("=================================")

    return ranks


# ============================================================
# Main
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Run RCAEval using Prometheus metrics."
    )

    parser.add_argument(
        "--method",
        default="baro",
        choices=[
            "baro",
            "causalrca",
            "circa",
            "cloudranger",
            "easyrca",
            "microcause",
            "microrank",
        ],
    )

    parser.add_argument(
        "--baseline-start",
        type=float,
        required=True,
    )

    parser.add_argument(
        "--baseline-end",
        type=float,
        required=True,
    )

    parser.add_argument(
        "--compare-start",
        type=float,
        required=True,
    )

    parser.add_argument(
        "--compare-end",
        type=float,
        required=True,
    )

    parser.add_argument(
        "--step",
        type=int,
        default=1,
    )

    args = parser.parse_args()

    if args.baseline_start >= args.baseline_end:
        parser.error("Invalid baseline time window.")

    if args.compare_start >= args.compare_end:
        parser.error("Invalid comparison time window.")

    if args.baseline_end > args.compare_start:
        parser.error(
            "Baseline and comparison windows must not overlap."
        )

    run_rca(
        method=args.method,
        baseline_start=args.baseline_start,
        baseline_end=args.baseline_end,
        compare_start=args.compare_start,
        compare_end=args.compare_end,
        step=args.step,
    )


if __name__ == "__main__":
    main()

