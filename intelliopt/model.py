"""Train/evaluate a congestion classifier using chronological splits."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score
from .simulator import FEATURES

MODEL_PATH = Path("models/congestion.joblib")

def train(csv="data/ran_kpis.csv"):
    df = pd.read_csv(csv)
    # Split the same cells by time, with a gap, to avoid random row leakage.
    steps = df.step.max() + 1
    train_set = df[df.step < int(steps * 0.65)]
    test_set = df[df.step >= int(steps * 0.80)]
    X, y = train_set[FEATURES], train_set.future_congested
    Xt, yt = test_set[FEATURES], test_set.future_congested
    model = HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=12, learning_rate=0.07, random_state=42)
    baseline = DummyClassifier(strategy="prior")
    model.fit(X, y)
    baseline.fit(X, y)
    pred = model.predict(Xt)
    prob = model.predict_proba(Xt)[:, 1]
    base_prob = baseline.predict_proba(Xt)[:, 1]
    print("=== Simulated held-out time window: NOT real RAN accuracy ===")
    print(classification_report(yt, pred, zero_division=0))
    if len(set(yt)) == 2:
        print(f"ROC-AUC {roc_auc_score(yt, prob):.3f} | PR-AUC {average_precision_score(yt, prob):.3f}")
        print(f"Baseline PR-AUC {average_precision_score(yt, base_prob):.3f}")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"estimator": model, "features": FEATURES, "source": "synthetic"}, MODEL_PATH)
    print(f"Model saved: {MODEL_PATH}")
    return model

if __name__ == "__main__":
    train()
