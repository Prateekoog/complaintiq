"""Fill the model card from the saved scores and draw its chart."""
import json
from pathlib import Path

from ..charts import BLUE, GRID, _finish, plt

R = Path("reports")


def chart(labels, path):
    labels = sorted(labels, key=lambda r: r["f1"])
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh([r["label"] for r in labels], [r["f1"] for r in labels], height=0.55, color=BLUE)
    for i, r in enumerate(labels):
        ax.text(r["f1"] + 0.01, i, f"{r['f1']:.2f}", va="center", fontsize=10)
    ax.set_xlim(0, 1)
    ax.tick_params(axis="y", labelcolor="#191919")
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_xlabel("F1 on the test months (1.00 is perfect)")
    fig.subplots_adjust(left=0.27, right=0.95, top=0.83, bottom=0.17)
    _finish(fig, "Strong on fees and disputes, weak on vague labels",
            "Labels with their own vocabulary are easy. \"General administration\" has almost none.", path,
            note="Real US complaints from the CFPB, January and February 2025.")


def main():
    t, v = (json.loads((R / f"classifier_{n}.json").read_text()) for n in ("test", "validation"))
    values = {f"{short}_{k}": x for short, key in (("both", "both_months"), ("jan", "january_surge"),
                                                   ("feb", "february_normal")) for k, x in t[key].items()}
    values |= {"f1_low": t["macro_f1_interval"][0], "f1_high": t["macro_f1_interval"][1], "cutoff": t["cutoff"],
               "train": v["train"], "valid": v["valid"],
               "ga_f1": next(r["f1"] for r in t["by_label"] if r["label"] == "General administration"),
               "fd_recall": next(r["recall"] for r in t["by_label"] if r["label"] == "Financial difficulties")}
    values |= dict(zip(("gain", "gain_low", "gain_high"), t["gain_over_rules"]))
    ordered = sorted(t["by_label"], key=lambda r: -r["f1"])
    values["label_rows"] = "\n".join(
        f"| {r['label']} | {r['complaints']:,.0f} | {r['precision']:.0%} | {r['recall']:.0%} | {r['f1']:.2f} |" for r in ordered)
    names = ["Up to 0.30", "0.30 to 0.50", "0.50 to 0.70", "0.70 to 0.90", "Above 0.90"]
    values["calibration_rows"] = "\n".join(
        f"| {n} | {r['complaints']:,.0f} | {r['said']:.0%} | {r['right']:.0%} |" for n, r in zip(names, t["calibration"]))
    (R / "03_classifier.md").write_text((R / "templates/text/03_classifier.md").read_text().format(**values))
    chart(t["by_label"], R / "figures/classifier_labels.png")


if __name__ == "__main__":
    main()
