"""Scoring, written out by hand so every number can be explained."""
import numpy as np
import pandas as pd


def by_label(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    rows = []
    for label in sorted(set(actual)):
        hit = ((actual == label) & (predicted == label)).sum()
        said, real = (predicted == label).sum(), (actual == label).sum()
        precision, recall = hit / said if said else 0.0, hit / real
        f1 = 2 * precision * recall / (precision + recall) if hit else 0.0
        rows.append((label, real, precision, recall, f1))
    return pd.DataFrame(rows, columns=["label", "complaints", "precision", "recall", "f1"]).set_index("label")


def macro_f1(actual, predicted):
    """Average F1 over labels. A label with 50 complaints counts as much as one with 5,000."""
    return by_label(actual, predicted).f1.mean()


def macro_f1_gain(actual, new, old, draws=1000, seed=0):
    """How much better is `new` than `old`? Both are scored on the same redrawn complaints."""
    actual, new, old = map(np.asarray, (actual, new, old))
    rng = np.random.default_rng(seed)
    gains = []
    for _ in range(draws):
        i = rng.integers(0, len(actual), len(actual))
        gains.append(macro_f1(actual[i], new[i]) - macro_f1(actual[i], old[i]))
    low, high = np.percentile(gains, [2.5, 97.5])
    return macro_f1(actual, new) - macro_f1(actual, old), low, high


def confidence_cutoff(actual, predicted, confidence, target=0.90):
    """Lowest cut-off where accepted suggestions reach the target accuracy.

    Returns the cut-off, the accuracy above it and the share accepted without review.
    Returns None when no cut-off reaches the target.
    """
    t = pd.DataFrame({"right": np.asarray(actual) == np.asarray(predicted), "confidence": confidence})
    t = t.sort_values("confidence", ascending=False, ignore_index=True)
    t["accuracy"] = t.right.expanding().mean()
    # Complaints with equal confidence must be accepted or refused together.
    t = t[~t.confidence.duplicated(keep="last")]
    good = t[t.accuracy >= target]
    if good.empty:
        return None
    last = good.index[-1]
    return t.confidence[last], t.accuracy[last], (last + 1) / len(actual)
