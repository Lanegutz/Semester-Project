# Collect data from the BLS Public API and save it to data/bls_data.csv

import datetime
import json
import os
import pandas as pd
import requests
from series import series

file_name = "data/bls_data.csv"
first_year = 2006

api_key = os.environ.get("BLS_API_KEY")
this_year = datetime.date.today().year


old_data = None
start_year = first_year


def get_bls_data(start_year, end_year, api_key):
    """Request all of our series for a range of years (10 years at most)"""
    url = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
    request_info = {
        "seriesid": list(series.keys()),
        "startyear": str(start_year),
        "endyear": str(end_year),
    }

    # Version 2 of the API allows more requests, but needs a key
    if api_key:
        url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
        request_info["registrationkey"] = api_key

    response = requests.post(url, json=request_info, timeout=60)
    results = json.loads(response.text)

    if results["status"] != "REQUEST_SUCCEEDED":
        raise Exception("BLS request failed: " + str(results["message"]))

    # Turn the nested results into one row per series per month
    rows = []
    for one_series in results["Results"]["series"]:
        series_id = one_series["seriesID"]
        for item in one_series["data"]:
            if item["period"] != "M13":  # M13 is an annual average
                rows.append({
                    "series_id": series_id,
                    "series_name": series[series_id],
                    "date": item["year"] + "-" + item["period"][1:] + "-01",
                    "value": item["value"],
                })

    return pd.DataFrame(rows, columns=["series_id", "series_name", "date", "value"])



if os.path.exists(file_name):
    old_data = pd.read_csv(file_name)
    # If we already have every series, only recent years need to be updated
    # (BLS sometimes revises numbers from the past few years)
    if set(series).issubset(old_data["series_id"]):
        start_year = this_year - 5

# Request the data in blocks of 10 years
pieces = []
year = start_year
while year <= this_year:
    last_year = min(year + 9, this_year)
    print("Requesting", year, "to", last_year)
    pieces.append(get_bls_data(year, last_year, api_key))
    year = last_year + 1

new_data = pd.concat(pieces)

# BLS uses "-" for missing values, which becomes NaN here
new_data["value"] = pd.to_numeric(new_data["value"], errors="coerce")

# Ensure that no series was left out
missing = set(series) - set(new_data["series_id"])
if missing:
    raise Exception("No data returned for: " + str(missing))

# Add the new data to the old data, keeping the newest version of each month
if old_data is not None:
    new_data = pd.concat([old_data, new_data])

new_data = new_data.drop_duplicates(subset=["series_id", "date"], keep="last")
new_data = new_data.sort_values(["series_id", "date"])

os.makedirs("data", exist_ok=True)
new_data.to_csv(file_name, index=False)

print("Saved", len(new_data), "rows. Latest month:", new_data["date"].max())
