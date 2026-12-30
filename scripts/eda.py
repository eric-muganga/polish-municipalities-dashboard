import sqlite3
from contextlib import closing
import pandas as pd

from . import sources as s
from .analysis_sql import selection, classify
from .build import DB


def describe(frame):
    # count missing values before calculating the distribution
    stats = frame.describe().T.rename(columns={"25%": "Q1", "50%": "median", "75%": "Q3"})
    stats.insert(1, "missing", frame.isna().sum())
    stats["skewness"] = frame.skew()
    stats.index = [f"{s.labels[k][0]} ({s.labels[k][1]})" for k in stats.index]
    return stats


def main():
    if not DB.is_file():
        raise SystemExit("Run python -m scripts.build first")
    with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
        data, summary = selection(db, s.density, "", "")
    print("2024 | all municipalities | equal weight per gmina")
    print(describe(data[list(s.labels)]).round(3).to_string())
    print("\nDensity by type from SQL")
    print(summary.round(3).to_string(index=False))
    keys = [s.density, s.births, "net_migration_per_1000"]
    for kind, group in data.groupby("kind"):
        print(f"\n{kind} | {len(group)} municipalities")
        print(describe(group[keys]).round(3).to_string())
    print("\nNatural increase by type")
    print(pd.crosstab(data.kind, data[s.births].map(classify)).to_string())


if __name__ == "__main__":
    main()
