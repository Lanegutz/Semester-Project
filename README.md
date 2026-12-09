# U.S. Labor Market Dashboard

Semester project for Econ 8320, Tools for Data Analysis.

An interactive Streamlit dashboard of monthly U.S. Bureau of Labor Statistics
(BLS) data. It covers total nonfarm employment, unemployment rates (overall and
for several groups), other measures of the labor market, and import and export
price indexes. The data are collected automatically with the BLS Public API, so
the dashboard stays current as new data are released.

## How it works

1. A GitHub Actions workflow (`.github/workflows/yaml.yml`) runs
   `collect_data.py` every day at 21:00 UTC.
2. `collect_data.py` requests the series listed in `series.py` from the BLS
   Public API and merges them into `data/bls_data.csv`. A newly released month is
   added, and revised values replace the old ones.
3. The workflow commits `data/bls_data.csv` to the repository only if the file
   changed.
4. `app.py` reads the saved CSV and builds the dashboard.