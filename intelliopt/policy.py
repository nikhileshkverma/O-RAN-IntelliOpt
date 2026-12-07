"""Human-review-only recommendation policy; no radio commands are issued."""
def recommend(probability: float, prb_utilization: float) -> dict:
    if not 0 <= probability <= 1 or not 0 <= prb_utilization <= 100:
        raise ValueError("Probability or PRB outside valid range")
    if probability >= 0.75 and prb_utilization >= 80:
        return {"level": "HIGH", "action": "REVIEW_LOAD_BALANCING", "requires_approval": True}
    if probability >= 0.45:
        return {"level": "MEDIUM", "action": "MONITOR_CELL", "requires_approval": False}
    return {"level": "LOW", "action": "NO_ACTION", "requires_approval": False}
