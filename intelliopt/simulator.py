"""Illustrative RAN-like traffic simulation; not a 3GPP/PHY simulator."""
from pathlib import Path
import numpy as np
import pandas as pd

FEATURES = ["active_users", "prb_utilization", "rsrp_dbm", "latency_ms", "throughput_mbps"]

def generate(cells=12, steps=240, seed=42):
    rng = np.random.default_rng(seed)
    output = []
    for cell in range(cells):
        # Each cell has its own demand profile and capacity; traffic is correlated over time.
        capacity = rng.uniform(75, 140)
        phase = rng.uniform(0, 2 * np.pi)
        base = rng.uniform(32, 72)
        previous = base
        for t in range(steps):
            demand = (0.80 * previous + 0.20 * (base + 32 * np.sin(t / 24 + phase))
                      + rng.normal(0, 8))
            demand = max(0, float(demand))
            users = max(0, int(demand + rng.normal(0, 5)))
            prb = float(np.clip(100 * demand / capacity + rng.normal(0, 3), 0, 100))
            rsrp = float(np.clip(-87 - 0.12 * max(0, demand - 55) + rng.normal(0, 5), -120, -65))
            latency = float(max(4, 10 + 0.42 * prb + 0.16 * max(0, demand - capacity) + rng.normal(0, 4)))
            throughput = float(max(1, min(demand, capacity) * 0.76 * (1 - 0.002 * max(0, prb - 75)) + rng.normal(0, 5)))
            # Future congestion is a separate target, not current-feature threshold copying.
            next_demand = (0.80 * demand + 0.20 * (base + 32 * np.sin((t + 1) / 24 + phase))
                           + rng.normal(0, 8))
            future_congested = int(next_demand / capacity > 0.79)
            output.append({"step": t, "cell_id": f"CELL_{cell:03d}", "active_users": users,
                           "prb_utilization": round(prb, 3), "rsrp_dbm": round(rsrp, 3),
                           "latency_ms": round(latency, 3), "throughput_mbps": round(throughput, 3),
                           "future_congested": future_congested, "source": "synthetic"})
            previous = demand
    return pd.DataFrame(output).sort_values(["step", "cell_id"]).reset_index(drop=True)

def save(path="data/ran_kpis.csv"):
    df = generate()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Wrote {len(df):,} simulated samples to {path}; target prevalence={df.future_congested.mean():.2%}")
    return df

if __name__ == "__main__":
    save()
