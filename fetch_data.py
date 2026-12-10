"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

# HTTP requests and tabular data handling.
import pandas as pd
import requests

# ---- Settings: the only part you change for your own data ----------------

# API endpoint and optional query parameters.
URL = "https://disease.sh/v3/covid-19/countries"
PARAMS = {}
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)

# Column mapping, output fields, and required values.
RENAME = {}                       # ugly column name -> short column name
KEEP = ["country", "continent", "cases", "deaths", "recovered", "tests", "population", "active"]
MUST_HAVE = ["cases", "continent"]

# Resolve the CSV path relative to this script.
RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# ---- The functions ----------------------------------------------------------


def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
    try:
        # Send the GET request with a timeout to avoid waiting indefinitely.
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    except requests.RequestException as error:
        # Report connection, HTTP, timeout, and response errors.
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    # Use a nested key when present, otherwise treat the JSON reply as the records.
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


def tidy_data(df):
    """Rename, keep and clean the columns."""
    # Apply names, select output columns, and remove incomplete required rows.
    df = df.rename(columns=RENAME)
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    # Create the DATA directory if needed, then write without a dataframe index.
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    # Run the fetch, tidy, preview, and save steps in sequence.
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)