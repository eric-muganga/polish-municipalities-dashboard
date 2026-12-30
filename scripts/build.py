from pathlib import Path
from contextlib import closing
import sqlite3
import argparse
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
from . import sources as s
from .history import density_history, verify_terc

# save the database under the project root even with external input files
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "municipalities.sqlite"
TYPES = {"1": "urban", "2": "rural", "3": "urban-rural"}


def inventory(folder):
    required = [s.population, s.natural, *s.direct.values(), s.network_filename,
                *(item[0] for item in s.derived.values())]
    files = {}
    for path in folder.rglob("*.csv"):
        files.setdefault(path.name, []).append(path)
    print("CSV files:", sum(map(len, files.values())), "required:", len(required))
    print("Unused for 2024:", sorted(set(files) - set(required)))
    errors = [f"{name}: {files.get(name, [])}" for name in required if len(files.get(name, [])) != 1]
    if errors:
        raise ValueError("Missing or duplicate files:\n" + "\n".join(errors))
    return {name: files[name][0] for name in required}


def read(path, labels):
    # keep leading zeros in municipality codes
    frame = pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    frame = frame.apply(lambda col: col.str.strip())
    required = {"Code", "Name", "Value", "Year", "Attribute", "Measure Unit", *labels}
    if not required.issubset(frame):
        raise ValueError(f"{path.name} missing columns {required - set(frame)}")
    if path.name == s.network_filename and set(frame.Year) != {"2024"}:
        raise ValueError("Expected 2024-only P2433 export")
    rows = frame[frame.Year == "2024"]
    for col, expected in labels.items():
        actual = set(rows[col])
        if actual != {expected}:
            raise ValueError(f"{path.name} / {col}: expected {expected!r}, got {actual}")
    return rows[rows.Code.str.fullmatch(r"[0-9]{6}[123]")].set_index("Code")


def values(rows, key, reference=None):
    duplicates = rows.index[rows.index.duplicated()].unique()
    if len(duplicates):
        raise ValueError(f"{key} duplicate codes: {len(duplicates)}, {list(duplicates[:5])}")
    # treat source flags as missing even when the cell contains zero
    unavailable = rows.Attribute.isin(["x", "X", "n"]) | rows.Value.eq("")
    x = pd.to_numeric(rows.Value.str.replace(",", ".", regex=False).mask(unavailable)).astype(float)
    if not np.isfinite(x.dropna()).all():
        raise ValueError(f"{key} nonfinite values")
    if reference is None:
        print("Density whole rows:", len(x), "missing:", x.isna().sum())
        reference = rows.loc[x.notna(), "Name"].sort_index()
    # check both sides of the match before aligning rows
    outside = x.dropna().index.difference(reference.index)
    absent = reference.index.difference(rows.index)
    common = reference.index.intersection(rows.index)
    variants = (reference.loc[common] != rows.loc[common, "Name"]).sum()
    x = x.reindex(reference.index)
    print(f"{key} | duplicates=0 absent={len(absent)} outside={len(outside)} "
          f"name_variants={variants} missing={x.isna().sum()} unit={rows['Measure Unit'].iloc[0] if len(rows) else '?'}")
    if len(outside):
        raise ValueError(f"{key} populated outside reference: {list(outside[:5])}")
    return x


def prepare(files):
    rows = read(files[s.direct[s.density]], {"Indicators": "population per 1 km2", "Measure Unit": "person"})
    density = values(rows, s.density)
    names = rows.Name.reindex(density.index)
    counts = names.index.str[-1].value_counts().to_dict()
    print("Municipalities:", len(names), "types:", counts)
    if counts != {"1": 302, "2": 1464, "3": 711}:
        raise ValueError("Unexpected density reference")
    pop = values(read(files[s.population], s.pop_labels), "population", names)
    if not (pop.gt(0) & pop.mod(1).eq(0)).all():
        raise ValueError("Expected a positive whole population for every code")
    table = pd.DataFrame({s.density: density})
    table[s.births] = values(read(files[s.natural], s.nat_labels), s.births, names)
    for key, filename in s.direct.items():
        if key == s.density:
            continue
        column, label, unit = s.direct_metadata[key]
        table[key] = values(read(files[filename], {column: label, "Measure Unit": unit}), key, names)

    # calculate rates from counts and the same year-end denominator
    for key, (filename, factor, unit) in s.derived.items():
        rows = read(files[filename], {**s.derived_metadata[key], "Measure Unit": unit})
        count = values(rows, key, names)
        table[key] = count / pop * factor
        if count.lt(0).any() or (factor > 1 and count.gt(pop).any()):
            raise ValueError(f"Check numerator for {key}")

    # these three percentages are already calculated by bdl
    network = read(files[s.network_filename], {"Locations": "total", "Measure Unit": "%"})
    fittings = network["Types of fittings"]
    if set(fittings) != set(s.network_types):
        raise ValueError(f"Unexpected P2433 fittings: {set(fittings)}")
    for fitting, key in s.network_types.items():
        table[key] = values(network[fittings == fitting], key, names)

    gaps = table[s.doctor].isna().sum()
    print("Consultations excluded. Missing:", gaps, "(prior notebook: 26)")
    # leave consultations out of the complete baseline
    table = table[list(s.labels)]
    for key, x in table.items():
        if x.isna().any():
            raise ValueError(f"{key} missing codes: {list(x[x.isna()].index[:8])}")
        if key not in (s.births, "net_migration_per_1000") and x.lt(0).any():
            raise ValueError(f"Unexpected negative {key}")
        if s.labels[key][1].startswith("%") and x.gt(100).any():
            raise ValueError(f"Percentage exceeds 100: {key}")
    print("Final values by indicator (see sources.py for units)")
    print(table.agg(["min", "median", "max"]).T.to_string())
    return names, pop, table


def save(names, pop, table, panel):
    DB.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE municipality(code TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL,
            kind TEXT NOT NULL, population_2024 INTEGER NOT NULL);
        CREATE TABLE indicator(key TEXT PRIMARY KEY NOT NULL, label TEXT UNIQUE NOT NULL,
            unit TEXT NOT NULL, bdl_id INTEGER);
        CREATE TABLE observation(code TEXT NOT NULL REFERENCES municipality(code),
            indicator_key TEXT NOT NULL REFERENCES indicator(key), year INTEGER NOT NULL,
            value REAL NOT NULL, PRIMARY KEY(code, indicator_key, year));
        """)
        with db:
            db.executemany("INSERT INTO municipality VALUES (?,?,?,?)",
                           [(c, name, TYPES[c[-1]], int(pop[c])) for c, name in names.items()])
            for key, (label, unit) in s.labels.items():
                db.execute("INSERT INTO indicator VALUES (?,?,?,?)", (key, label, unit, s.ids.get(key)))
                db.executemany("INSERT INTO observation VALUES (?,?,2024,?)",
                               [(c, key, float(v)) for c, v in table[key].items()])
            db.execute("""CREATE TABLE density_history(
                code TEXT NOT NULL REFERENCES municipality(code), year INTEGER NOT NULL,
                value REAL, PRIMARY KEY(code, year))""")
            for year in panel:
                db.executemany("INSERT INTO density_history VALUES (?,?,?)",
                               [(code, year, None if pd.isna(v) else float(v))
                                for code, v in panel[year].items()])
        totals = [db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ("municipality", "indicator", "observation")]
        if totals != [2477, 19, 47063]:
            raise ValueError(totals)
        # write only after the row counts pass
        with TemporaryDirectory(dir=DB.parent) as folder:
            pending = Path(folder) / DB.name
            with closing(sqlite3.connect(pending)) as output:
                db.backup(output)
            pending.replace(DB)
        print("Saved", DB, "municipalities, indicators, observations:", totals)


def build(raw, terc=None):
    files = inventory(raw)
    names, pop, table = prepare(files)
    if not names.index.str[:2].isin(s.regions).all():
        raise ValueError("Unknown voivodeship prefix")
    if terc:
        verify_terc(terc, names.index)
    else:
        print("Official TERC membership unchecked")
    panel = density_history(files[s.direct[s.density]], names, table[s.density])
    save(names, pop, table, panel)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--terc", type=Path)
    args = parser.parse_args()
    build(args.raw, args.terc)
