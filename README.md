# Polish Municipalities Socioeconomic Analytics Dashboard

**Public dashboard** · Streamlit Community Cloud link pending deployment

This project examines how socioeconomic conditions differed across Polish municipalities (_gminas_) in 2024. It also examines changes in reported population density within individual municipalities from 2020 to 2024.

The analysis covers 2,477 municipalities and 19 indicators drawn from [Statistics Poland’s Local Data Bank (BDL)](https://bdl.stat.gov.pl/bdl/start?lang=en). Each municipality contributes one observation per indicator, regardless of population size. The summaries therefore describe the distribution of conditions across municipalities. A population-weighted analysis would answer a different question about the conditions experienced by residents.

## Selected findings

Population density varied considerably across municipalities. In 2024, the median was 61.80 persons/km² and the mean was 208.65 persons/km². A small number of densely populated municipalities pulled the mean upwards. The same pattern was visible in Mazowieckie, where the middle half of the 314 municipalities had densities between 35.77 and 119.58 persons/km². The median was 51.80, and the upper tail extended beyond 4,000 persons/km².

| Municipality type | Municipalities | Mean density (persons/km²) | Mean natural increase (per 1,000 residents) | Mean net migration (per 1,000 residents) |
| ----------------- | -------------: | -------------------------: | ------------------------------------------: | ---------------------------------------: |
| Rural             |          1,464 |                      73.58 |                                       −4.25 |                                     0.35 |
| Urban             |            302 |                   1,127.22 |                                       −6.06 |                                    −2.68 |
| Urban-rural       |            711 |                      96.60 |                                       −5.26 |                                    −1.16 |

Across all municipalities, the median rate of natural increase was −4.59 per 1,000 residents. A negative rate means that deaths exceeded births. The median net migration rate was −1.70 per 1,000 residents, indicating more departures than arrivals in the median municipality.

Rural municipalities illustrate why the choice of summary statistic matters. Their mean net migration rate was positive (0.35 per 1,000), while their median was negative (−1.00 per 1,000). The distribution was right-skewed, with values reaching 34.80 per 1,000. The positive mean alone would obscure the fact that at least half of rural municipalities recorded negative net migration.

## Running the project locally

Run the following commands in PowerShell from the directory containing `app.py`. For a new installation, use Python 3.11 or 3.12. If the project already has a working virtual environment, skip the installation commands and use its Python executable.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force data\raw
```

Place the original BDL exports in `data/raw/`. The [input register](#input-register) lists the required filenames and export settings. Subdirectories are supported. If the files are stored elsewhere, replace `data/raw` in the first command below with the quoted path to their directory.

```powershell
.\.venv\Scripts\python.exe -m scripts.build --raw data/raw
.\.venv\Scripts\python.exe -m scripts.eda
.\.venv\Scripts\python.exe -m streamlit run app.py
```

1. **Build the database.** The importer checks the raw files and writes `data/municipalities.sqlite` relative to the project root. Confirm that the current run prints `Saved` and reports 2,477 municipalities, 19 indicators and 47,063 observations. A failed build can leave an earlier database in place.
2. **Review the descriptive statistics.** The EDA command prints the number of observations, missing values, mean, standard deviation, minimum, quartiles, maximum and skewness. It also compares selected indicators by municipality type. It creates no additional files.
3. **Explore the dashboard.** Select a voivodeship and municipality type to define the comparison group. Choose an indicator for the histogram, boxplot or mean comparison, two indicators for the scatterplot, or a municipality for the density series. Stop Streamlit with `Ctrl+C` before rebuilding the database.

## Data preparation and analysis

### Geographic coverage

The importer reads TERYT codes as text to preserve leading zeros. In the [TERC classification](https://eteryt.stat.gov.pl/eTeryt/rejestr_teryt/ogolna_charakterystyka_systemow_rejestru/ogolna_charakterystyka_systemow_rejestru.aspx?contrast=yellow-black), the first two digits identify the [voivodeship](https://stat.gov.pl/cps/rde/xbcr/bip/BIP_oz_wykaz_identyfikatorow.pdf#page=12). The final digit distinguishes urban (`1`), rural (`2`) and urban-rural (`3`) municipalities. Restricting the analysis to these seven-digit codes avoids counting the urban and rural parts of a mixed municipality separately.

The 2024 reference set comprises whole municipalities with a reported population density. Its size matches the expected count, but the individual codes have yet to be checked against the official year-end register.

To compare both sets of codes, download the basic [TERC register](https://eteryt.stat.gov.pl/eTeryt/rejestr_teryt/udostepnianie_danych/baza_teryt/uzytkownicy_indywidualni/pobieranie/pliki_pelne.aspx) for 31 December 2024. Save the semicolon-delimited UTF-8 file as `data/terc.csv`, outside the raw export directory. The check expects `WOJ`, `POW`, `GMI`, `RODZ` and `STAN_NA`, with the date in ISO format.

```powershell
.\.venv\Scripts\python.exe -m scripts.build --raw data/raw --terc data/terc.csv
```

### Data quality and derived indicators

The importer uses pandas to trim text, convert decimal commas and align observations by municipality code. It checks indicator labels and units and uses NumPy to detect nonfinite values. Duplicate codes within a selected series stop the import. The audit reports absent rows, missing measurements, name differences and populated codes outside the reference set separately.

Blank cells and values flagged `x`, `X` or `n` are treated as missing. Valid zeros are retained. The consultation series lacked observations for 26 municipalities, so it was excluded from the baseline without imputation. All 19 retained indicators have complete coverage. The EDA report describes this cleaned dataset. The build log documents gaps in the original exports.

Working-age and post-working-age population shares equal the relevant age-group count divided by the year-end population and multiplied by 100. The employment measure uses the December count of employed residents divided by the same denominator and multiplied by 1,000. BDL supplies the percentages of residents using water, sewerage and gas systems directly. The database retains total population as a denominator.

### Statistical analysis and limitations

SQLite stores municipalities, indicator definitions and observations in separate tables. A composite primary key prevents duplicate observations for the same municipality, indicator and year. Parameterized queries join the tables, apply geographic filters and calculate counts, means, minima and maxima by municipality type.

The histogram and boxplot show the distribution of municipal values. The bar chart compares group means. The scatterplot and Spearman heatmap describe associations between indicators. A blank heatmap cell can arise when an indicator is constant within the selected group. These comparisons do not establish causality.

The historical line chart uses annual density values for 2020–2024. Of the 2,477 municipalities in the 2024 reference set, 2,408 had usable observations in all five years. The historical checks cover code, name, year, unit, definition, duplicate records and value availability. The dashboard displays an incomplete series in a table and omits the line. It does not interpolate missing years.

Municipal boundaries can change even when codes and names remain stable. The series describes density as reported for each year. Interpreting a change as population growth or decline requires checking for changes in area. The analysis excludes 2025 and does not combine employment series across methodological changes.

## Project files

| File                      | Role                                                                                                            |
| ------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `scripts/sources.py`      | Defines source filenames, expected labels, units and voivodeship codes.                                         |
| `scripts/build.py`        | Validates and cleans exports, calculates indicators and builds SQLite tables.                                   |
| `scripts/history.py`      | Checks annual density coverage and optionally compares codes with TERC.                                         |
| `scripts/analysis_sql.py` | Runs filtered joins and group summaries and classifies natural increase as negative, zero, positive or missing. |
| `scripts/eda.py`          | Prints descriptive statistics and comparisons by municipality type.                                             |
| `scripts/charts.py`       | Creates the six Seaborn and Matplotlib visualizations.                                                          |
| `app.py`                  | Runs the Streamlit interface and renders the selected view.                                                     |
| `scripts/__init__.py`     | Makes the supporting modules importable as a package.                                                           |
| `requirements.txt`        | Lists the Python dependencies.                                                                                  |

## Input register

Use the English interface of the [BDL data portal](https://bdl.stat.gov.pl/bdl/start?lang=en). Select municipalities throughout Poland and the dimensions listed below. Use 2024 for the cross-section. The original density export spans 2015–2025 and must include at least 2020–2024 for the historical analysis. Export P2433 for 2024 only, with all three network types in a single file.

Export semicolon-delimited UTF-8 CSV files with one row per municipality, year and selected series. Retain `Code`, `Name`, `Year`, `Measure Unit`, `Value`, `Attribute` and the relevant dimension columns. Match the filenames below exactly. The table preserves BDL spelling, including unusual labels and literal dashes in the unit field. Avoid spreadsheet conversions that strip leading zeros.

The original collection contains 20 files. The importer requires 19, including the consultation file for its missingness audit. The multiyear natural increase export is optional. For unemployment, select the share of the working-age population for both sexes. For the three financial measures, select per-capita figures for municipalities including cities with powiat status.

The metadata references cover [population density, variable 60559](https://bdl.stat.gov.pl/bdl/metadane/cechy/2425), [natural increase, variable 450551](https://bdl.stat.gov.pl/bdl/metadane/cechy/3428), [population group P1336](https://bdl.stat.gov.pl/bdl/metadane/cechy/1336) and [network coverage group P2433](https://bdl.stat.gov.pl/bdl/metadane/cechy/2433). The exact population variable within P1336 and other unlisted identifiers still require confirmation against the original selections and [BDL API metadata](https://api.stat.gov.pl/Home/BdlApi). The importer validates local labels and units and leaves unknown identifiers as `NULL`. The analysis keeps new private-sector registrations (1548700) separate from the all-sector series (60528).

| Local filename                                                                                       | Selection and source unit                                                                                                     |
| ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `population_total_2024.csv`                                                                          | Locations = `total` · Domicile = `place of residence` · As of = `as of 31 December` · Sex = `total` · Measure Unit = `person` |
| `natural_increase_per_1000_2024.csv`                                                                 | Live births and deaths = `natural increase per 1000 population` · Measure Unit = `-`                                          |
| `Population density per 1km.csv`                                                                     | Indicators = `population per 1 km2` · Measure Unit = `person`                                                                 |
| `net migration per 1000 population.csv`                                                              | Migration directions = `net migration per 1000 population` · Measure Unit = `person`                                          |
| `Registered unemployed as a share of working-age population.csv`                                     | Sex = `total` · Measure Unit = `%`                                                                                            |
| `REGON registered entities per 10,000 inhabitants.csv`                                               | List = `entities entered in the REGON register per 10 thousand population` · Measure Unit = `-`                               |
| `newly registered entities of the national economy in private sector per 10 thousand population.csv` | List = `newly registered entities of the national economy in private sector per 10 thousand population` · Measure Unit = `-`  |
| `entities unregistered from the REGON register per 10 thousand population.csv`                       | List = `entities unregistered from the REGON register per 10 thousand population` · Measure Unit = `-`                        |
| `average useful floor area per 1 person.csv`                                                         | Indicators = `average useful floor area per 1 person` · Measure Unit = `m2`                                                   |
| `dwelling stocks per 1000 population.csv`                                                            | Indicators = `dwelling stocks per 1000 population` · Measure Unit = `-`                                                       |
| `Social assistance beneficiaries per 10,000 inhabitants.csv`                                         | Specification = `beneficiaries od social assistance pre 10 thousand population` · Measure Unit = `person`                     |
| `gminas include cities with powiat status investment expenditure per capita.csv`                     | Indicators = `investment  expenditure` · Measure Unit = `PLN`                                                                 |
| `Own-revenue gminas include cities with powiat status per capita.csv`                                | Indicators = `own revenue` · Measure Unit = `PLN`                                                                             |
| `Total gminas include cities with powiat status revenue per capita.csv`                              | Indicators = `grand total` · Measure Unit = `PLN`                                                                             |
| `Population at working age by sex.csv`                                                               | Age = `at working age` · Sex = `total` · Measure Unit = `person`                                                              |
| `Post-working-age population share.csv`                                                              | Age = `at post-working age` · Sex = `total` · Measure Unit = `person`                                                         |
| `Employed persons in the national economy by sex and place of residence (monthly data).csv`          | Mounth = `December` · Data coverage = `persons employed` · Sex = `total` · Measure Unit = `person`                            |
| `number of doctors consultations.csv`                                                                | Types of advice = `number of doctors consultations` · Measure Unit = `-`                                                      |
| `Persons using systems in % of total population.csv`                                                 | Types of fittings = `water supply system, sewage system, gas` · Locations = `total` · Measure Unit = `%` · Year = `2024 only` |
| `natural_increase_per_1000_2015_2025.csv`                                                            | Optional archive only = `2015–2025 natural increase, unused`                                                                  |

## Streamlit Community Cloud

The deployment repository contains the root project files, the `scripts/` package and the authorized BDL exports under `data/raw/`. The code-only Moodle archive excludes the exports, generated database, virtual environment, credentials and caches.

To [deploy the dashboard](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), select the GitHub repository and branch in [Streamlit Community Cloud](https://share.streamlit.io/), set `app.py` as the entry point and select Python 3.12. When the database is absent, the application builds it from the exports on first launch. Subsequent sessions reuse the database. After updating the source files, rebuild in a fresh runtime and check the import log.

Check the [sharing settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app) and test the public URL in a signed-out browser. Verify that filters and all six views work before recording the link at the top of this file.
