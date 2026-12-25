"""Compare simple classifiers on the validation month. Never touches the test set."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from . import evaluate, rules

DATA, REPORT = Path("data/text"), Path("reports/classifier_validation.json")
MODEL = DATA / "model.joblib"


def words():
    """Single words and pairs. Rare ones are dropped, and long complaints do not shout louder."""
    return TfidfVectorizer(ngram_range=(1, 2), min_df=5, max_df=0.6, sublinear_tf=True, max_features=60_000)


def candidates():
    """balanced = mistakes on rare labels cost more during training."""
    for c in (0.3, 1, 3, 10):
        for weight in (None, "balanced"):
            yield (f"Logistic regression, C={c}, {'balanced' if weight else 'plain'}",
                   make_pipeline(words(), LogisticRegression(alpha=1 / c, class_weight=weight, max_iter=2000)))
    for alpha in (0.1, 0.5, 1.0):
        yield f"Naive Bayes, alpha={alpha}", make_pipeline(words(), ComplementNB(alpha=alpha))
    for c in (0.05, 0.2, 1):
        yield f"Linear SVM, C={c}, balanced", make_pipeline(words(), LinearSVC(C=c, class_weight="balanced"))


def score(actual, predicted):
    return {"macro_f1": evaluate.macro_f1(actual, predicted),
            "accuracy": float((pd.Series(list(actual)) == pd.Series(list(predicted))).mean())}


def main():
    train, valid = (pd.read_csv(DATA / f"{n}.csv.gz") for n in ("train", "valid"))
    largest = train.label.mode()[0]
    results = {"Always the largest label": score(valid.label, [largest] * len(valid)),
               "Keyword rules": score(valid.label, rules.predict(valid.clean, largest))}
    fitted = {}
    for name, model in candidates():
        fitted[name] = model.fit(train.clean, train.label)
        results[name] = score(valid.label, model.predict(valid.clean))
        print(f"{name:45s} macro F1 {results[name]['macro_f1']:.3f}  accuracy {results[name]['accuracy']:.3f}")
    # Logistic regression is the planned model: it gives probabilities and readable weights.
    best = max((n for n in fitted if n.startswith("Logistic")), key=lambda n: results[n]["macro_f1"])
    joblib.dump(fitted[best], MODEL)
    REPORT.write_text(json.dumps({"chosen": best, "train": len(train), "valid": len(valid), "results": results}, indent=2))
    for n in list(results)[:2]:
        print(f"{n:45s} macro F1 {results[n]['macro_f1']:.3f}  accuracy {results[n]['accuracy']:.3f}")
    print("Chosen:", best)
    print(evaluate.by_label(valid.label, fitted[best].predict(valid.clean)).round(2).to_string())


if __name__ == "__main__":
    main()
