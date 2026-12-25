"""Pull banking complaints with text out of the CFPB archive files.

The files are read straight from the zips and the result stays in data/, which is never published.
"""
from pathlib import Path

import pandas as pd

SOURCE, OUT = Path("data/external/cfpb"), Path("data/text/banking.csv.gz")
PRODUCTS = ["Checking or savings account", "Credit card",
            "Money transfer, virtual currency, or money service"]
COLUMNS = {"Date received": "received", "Product": "product", "Issue": "issue", "Sub-issue": "sub_issue",
           "Consumer complaint narrative": "text", "Company": "company", "Complaint ID": "complaint_id"}


def main():
    parts = []
    for path in sorted(SOURCE.glob("CCDB_Export_*.zip")):
        for chunk in pd.read_csv(path, dtype=str, usecols=list(COLUMNS), chunksize=100_000):
            chunk = chunk.rename(columns=COLUMNS)
            parts.append(chunk[chunk["product"].isin(PRODUCTS) & chunk.text.notna()])
    df = pd.concat(parts).drop_duplicates("complaint_id").sort_values(["received", "complaint_id"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{len(df):,} banking complaints with text, {df.received.min()} to {df.received.max()}")


if __name__ == "__main__":
    main()
