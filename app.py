import sqlite3
import logging
from threading import Lock
from contextlib import closing
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from scripts.build import DB, TYPES, build
from scripts.analysis_sql import selection, classify
from scripts.charts import plot, VIEWS, title
from scripts.history import YEARS
from scripts import sources as s

st.set_page_config(page_title="Polish municipalities", layout="wide")
st.title("Polish municipalities")
st.caption("Statistics Poland · Local Data Bank | 2024 baseline | Equal weight per municipality")
view = st.sidebar.selectbox("Chart", VIEWS)
regions = {"All": "", **{name: code for code, name in s.regions.items()}}
region = st.sidebar.selectbox("Voivodeship", list(regions))
kind = st.sidebar.selectbox("Municipality type", ["All", *TYPES.values()])
options = {label: key for key, (label, unit) in s.labels.items()}
key = s.density
other = None
if view not in VIEWS[4:]:
    key = options[st.sidebar.selectbox("Indicator", list(options))]
if view == VIEWS[3]:
    other = options[st.sidebar.selectbox("Vertical axis", [k for k in options if options[k] != key])]



@st.cache_resource
def build_lock():
    # only one session should build the database on startup
    return Lock()


if not DB.is_file():
    raw = DB.parent / "raw"
    if not raw.is_dir():
        st.error("Missing data. Supply the BDL exports in data/raw or run python -m scripts.build --raw PATH locally.")
        st.stop()
    with build_lock():
        if not DB.is_file():
            try:
                with st.spinner("Checking BDL exports and building the database…"):
                    build(raw)
            except (ValueError, KeyError, OSError, sqlite3.Error):
                logging.exception("BDL import failed")
                st.error("Import failed. Check filenames, labels and coverage in the build logs.")
                st.stop()

series = None
# open the database for reading only
with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
    data, summary = selection(db, key, "" if kind == "All" else kind, regions[region])
    if data.empty:
        st.info("No municipalities match these filters.")
        st.stop()
    # query history only for the selected municipality
    if view == VIEWS[5]:
        choices = {f"{row.name} · {row.code}": row.code for row in data.itertuples()}
        chosen = st.selectbox("Municipality (2024)", sorted(choices))
        series = pd.read_sql_query("""
            SELECT year, value FROM density_history
            WHERE code = ? AND year BETWEEN ? AND ? ORDER BY year
            """, db, params=(choices[chosen], YEARS[0], YEARS[-1]))

st.subheader(f"{view} · {region} / {kind}")
if view == VIEWS[5]:
    st.caption("Density as reported, 2020–2024. Boundaries may have changed even with the same code and name.")
    st.dataframe(series)
    # leave gaps visible in the table and skip the line
    if series.year.tolist() != YEARS or series.value.isna().any():
        st.warning("Incomplete series. Check code, name, flags, units and duplicate years. Try another municipality.")
        st.stop()
elif view == VIEWS[4]:
    st.caption(f"{len(data):,} municipalities · Rank association, not causation. Blank cells indicate undefined correlations.")
    if len(data) < 3 or data[list(s.labels)].nunique().gt(1).sum() < 2:
        st.info("Select a wider group for correlations.")
        st.stop()
else:
    st.caption(title(key) + " · 2024")
    x = data[key]
    for col, (label, value) in zip(st.columns(4), [
        ("Municipalities", f"{x.count():,}"), ("25th percentile", f"{x.quantile(.25):,.2f}"),
        ("Median", f"{x.median():,.2f}"), ("75th percentile", f"{x.quantile(.75):,.2f}")]):
        col.metric(label, value)
    if key == s.births:
        st.caption("Natural increase excludes migration. Negative rates mean deaths exceeded births.")
        counts = x.map(classify).value_counts()
        st.write(" · ".join(f"{label} {n:,}" for label, n in counts.items()))
    if view == VIEWS[2]:
        st.caption("Each municipality has equal weight. These means describe municipalities, not individual residents.")

fig = plot(view, data, summary, key, other, series)
st.pyplot(fig)
plt.close(fig)
if view not in VIEWS[4:]:
    with st.expander("SQL summary by municipality type"):
        st.dataframe(summary)
if view != VIEWS[5]:
    with st.expander("Descriptive statistics · 2024"):
        st.dataframe(data[list(s.labels)].rename(columns=title).describe().T)
