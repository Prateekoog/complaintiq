"""Open the test set. Refuses to run again, so the score cannot be tuned."""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from . import evaluate, rules
from .train import DATA, MODEL

RESULT = Path("reports/classifier_test.json")


def top(model, texts):
    p = model.predict_proba(texts)
    order = np.argsort(-p, axis=1)
    return model.classes_[order[:, 0]], model.classes_[order[:, 1]], p.max(axis=1)


def summary(part, base):
    return {"complaints": len(part), "macro_f1": evaluate.macro_f1(part.label, part.guess),
            "rules_macro_f1": evaluate.macro_f1(part.label, rules.predict(part.clean, base)),
            "accuracy": float((part.label == part.guess).mean()),
            "right_in_top_two": float(((part.label == part.guess) | (part.label == part.second)).mean()),
            "accepted": float(part.accepted.mean()),
            "accuracy_when_accepted": float((part.label == part.guess)[part.accepted].mean())}


def main():
    if RESULT.exists():
        sys.exit("The test set has already been opened. See reports/classifier_test.json.")
    train, valid, test = (pd.read_csv(DATA / f"{n}.csv.gz") for n in ("train", "valid", "test"))
    model, base = joblib.load(MODEL), train.label.mode()[0]
    guess, _, sure = top(model, valid.clean)
    cutoff, reached, share = evaluate.confidence_cutoff(valid.label, guess, sure)
    test["guess"], test["second"], test["sure"] = top(model, test.clean)
    test["accepted"] = test.sure >= cutoff
    gain, low, high = evaluate.macro_f1_gain(test.label, test.guess, rules.predict(test.clean, base))
    rng = np.random.default_rng(1)
    draws = [evaluate.macro_f1(s.label, s.guess) for s in
             (test.iloc[rng.integers(0, len(test), len(test))] for _ in range(500))]
    january = test.received < "2025-02-01"
    bands = pd.cut(test.sure, [0, .3, .5, .7, .9, 1]).astype(str)
    out = {
        "cutoff": cutoff, "validation_accuracy_when_accepted": reached, "validation_accepted": share,
        "both_months": summary(test, base), "macro_f1_interval": list(np.percentile(draws, [2.5, 97.5])),
        "gain_over_rules": [gain, low, high],
        "january_surge": summary(test[january], base), "february_normal": summary(test[~january], base),
        "by_label": evaluate.by_label(test.label, test.guess).round(3).reset_index().to_dict("records"),
        "calibration": [{"confidence": b, "complaints": len(g), "said": g.sure.mean(),
                         "right": float((g.label == g.guess).mean())} for b, g in test.groupby(bands)],
    }
    RESULT.write_text(json.dumps(out, indent=2, default=float))
    test[["complaint_id", "label", "guess", "second", "sure"]].to_csv(DATA / "test_guesses.csv", index=False)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
