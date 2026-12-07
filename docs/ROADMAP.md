# Remaining implementation roadmap

1. **Data:** Replace SQLite with PostgreSQL; record source and timestamps, ingestion rate, idempotency, and latency. Optional MongoDB only if justified by schema.
2. **ML:** Compare XGBoost/HistGradientBoosting with a PyTorch MLP using identical chronological train/test windows; add confident baseline and calibration results.
3. **FlexRIC:** Build and launch Near-RT RIC + E2 agent emulator inside Linux; capture successful E2 connection logs and version identifiers.
4. **Real xApp:** Start from documented native C/C++ or supported Python service-model examples. Verify actual KPM availability; adapt data schema before connecting to Python scoring API. Replace synthetic source tag only after real telemetry is received.
5. **Non-RT rApp:** Integrate the appropriate A1 policy-management service; verify policy schemas and compatibility, using a simulator if FlexRIC interoperability is unavailable.
6. **System tests:** Demonstrate a load-surge scenario, bounded recommendation, optional reviewed policy changes, rollback, and baseline versus optimized metrics (simulation only).
7. **Cloud-native:** Docker Compose for ML API + PostgreSQL, then optionally Kubernetes on local cluster. Document resource needs.
