import pandas as pd
import numpy as np

YEARS = list(range(2020, 2025))


def density_history(path, names, baseline):
    raw = pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    raw = raw.apply(lambda col: col.str.strip())
    panel = pd.DataFrame(index=names.index, columns=YEARS, dtype=float)
    for year in YEARS:
        rows = raw[raw.Year.eq(str(year)) & raw.Code.isin(names.index)].set_index("Code")
        if rows.empty or not rows["Indicators"].eq("population per 1 km2").all() or not rows["Measure Unit"].eq("person").all():
            print(year, "missing year or inconsistent density metadata")
            continue
        # drop both copies when a code repeats in a year
        rows = rows[~rows.index.duplicated(keep=False)]
        # flag name changes even when the code stays the same
        valid = rows.Name.eq(names.reindex(rows.index)) & ~rows.Attribute.isin(["x", "X", "n"])
        x = pd.to_numeric(rows.Value.str.replace(",", ".", regex=False), errors="coerce")
        panel[year] = x.where(valid & np.isfinite(x) & x.ge(0))
        print(year, "usable density rows", panel[year].count())
    if not panel[2024].eq(baseline).all():
        raise ValueError("Density history differs from 2024 reference")
    print("Complete density series:", len(panel.dropna()))
    return panel


def verify_terc(path, codes):
    frame = pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    frame.columns = frame.columns.str.strip()
    frame = frame.apply(lambda col: col.str.strip())
    frame = frame[frame.RODZ.isin(["1", "2", "3"])]
    if set(frame.STAN_NA) != {"2024-12-31"}:
        raise ValueError("Check STAN_NA in the year-end TERC file")
    # join the four text fields without losing leading zeros
    official = frame.WOJ + frame.POW + frame.GMI + frame.RODZ
    extra = sorted(set(codes) - set(official))
    absent = sorted(set(official) - set(codes))
    print("BDL only:", extra, "TERC only:", absent)
    if extra or absent or official.duplicated().any():
        raise ValueError("TERC mismatch or repeated official codes")
