"""Send recent synthetic telemetry events to the API. Requires a running API server."""
import argparse
import time
import pandas as pd
import httpx

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--count", type=int, default=35)
    p.add_argument("--url", default="http://127.0.0.1:8000")
    a = p.parse_args()
    df = pd.read_csv("data/ran_kpis.csv").tail(a.count)
    with httpx.Client(timeout=10) as client:
        for i, (_, row) in enumerate(df.iterrows()):
            event = {key: (int(row[key]) if key == "active_users" else float(row[key])) for key in
                     ["active_users", "prb_utilization", "rsrp_dbm", "latency_ms", "throughput_mbps"]}
            event.update({"cell_id": row.cell_id, "source": "synthetic", "request_id": f"demo-{a.count}-{i}"})
            result = client.post(f"{a.url}/predict", json=event)
            result.raise_for_status()
            print(row.cell_id, result.json()["congestion_probability"], result.json()["recommendation"]["action"])
            time.sleep(0.1)

if __name__ == "__main__":
    main()
