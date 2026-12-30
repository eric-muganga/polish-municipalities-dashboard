import pandas as pd

JOIN = """
FROM observation o
JOIN indicator i ON o.indicator_key = i.key
JOIN municipality m ON m.code = o.code
WHERE o.year = :year
  AND (:region = '' OR substr(m.code, 1, 2) = :region)
  AND (:kind = '' OR m.kind = :kind)
"""


def selection(db, key, kind, region):
    params = dict(year=2024, kind=kind, region=region, key=key)
    rows = pd.read_sql_query("SELECT m.code, m.name, m.kind, i.key, o.value " + JOIN,
                             db, params=params)
    summary = pd.read_sql_query("""
        SELECT m.kind, i.unit, COUNT(o.value) AS n, AVG(o.value) AS mean,
               MIN(o.value) AS minimum, MAX(o.value) AS maximum
        """ + JOIN + """
        AND i.key = :key GROUP BY m.kind, i.unit ORDER BY m.kind
        """, db, params=params)
    # put each indicator in its own column for comparisons
    return rows.pivot(index=["code", "name", "kind"], columns="key", values="value").reset_index(), summary


# keep missing rates separate from reported zeros
def classify(value):
    if pd.isna(value):
        return "Missing"
    elif value < 0:
        return "More deaths"
    elif value > 0:
        return "More births"
    else:
        return "Zero reported rate"
