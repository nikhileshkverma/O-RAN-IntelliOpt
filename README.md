# O-RAN IntelliOpt — working synthetic RAN/ML prototype

**Status:** Simulator, classification model, decision policy, REST API, SQLite audit database, dashboard, tests, demo runner. **NOT yet integrated with real O-RAN Near-RT RIC/E2 or Non-RT RIC/A1.** Do not describe this baseline as deployed xApp/rApp.

## macOS VS Code setup (free)

```bash
cd ~/Documents
# unzip the archive here, or move the folder here
cd O-RAN-IntelliOpt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m intelliopt.simulator
python -m intelliopt.model
python -m pytest -q
uvicorn intelliopt.api:app --reload
```

Then visit `http://127.0.0.1:8000` (dashboard) and `http://127.0.0.1:8000/docs` (API docs).

In a **second terminal** (activate the same virtualenv):

```bash
python -m intelliopt.demo --count 35
```

Refresh dashboard; audit trail persists in `data/intelliopt.db`. Health check explicitly reports `e2_connected=false` and `a1_connected=false`.

## Design decisions
- Synthetic, temporally correlated per-cell load; not 3GPP-accurate radio simulation.
- Model predicts next-step congestion with a chronological hold-out window. Synthetic metric values should not be reported as real telecom results.
- No direct network commands. Human approval required for high-risk recommendations.
- SQLite used for turnkey macOS demo; PostgreSQL is a later extension.
- Duplicate client request IDs result in one audit record. Production concurrency would need more extensive testing.

## AT&T-relevant completion milestones
1. [x] Python RAN-like KPI simulator
2. [x] Model training, baseline comparison, evaluation
3. [x] REST API and bounded recommendation policy
4. [x] Persistent audit trail + dashboard
5. [x] Automated unit/API tests
6. [ ] PostgreSQL ingestion + NoSQL analytics optional
7. [ ] PyTorch model with model comparison
8. [ ] FlexRIC Near-RT RIC and E2 emulator verified in Linux
9. [ ] Real xApp telemetry collector via supported SDK/E2 service model
10. [ ] Non-RT RIC/rApp and compatible A1 policy service
11. [ ] Closed-loop action tests in a suitable simulator
12. [ ] Optional Docker/Kubernetes deployment

## Real RIC integration: separate build
- Official: https://github.com/openaicellular/flexric
- srsRAN guide: https://docs.srsran.com/projects/project/en/latest/tutorials/source/near-rt-ric/source/index.html
- On Apple Silicon, use a compatible ARM64 Linux VM; verify FlexRIC dependency and service model support before writing the collector.
- Use actual available KPM measurements. If input differs from synthetic FEATURES, retrain model; never invent missing KPI values.
- Non-RT RIC/A1 interoperability with FlexRIC is **not guaranteed** and should be checked in a dedicated integration test.

## Resume claim valid for this baseline
"Built an O-RAN-inspired simulated RAN telemetry analytics prototype using Python, scikit-learn, FastAPI and SQL storage, including time-aware congestion prediction, validated optimization recommendations, REST APIs, and automated tests."
