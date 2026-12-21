"""Pull population and median household income for California counties.

Source: Census Data API, most recent ACS 5-year dataset.
Needs CENSUS_API_KEY in the .env file at the repo root.
Run: .venv/Scripts/python workshop-03/pulls/census_counties.py
"""
import csv
import os
import sys
from datetime import date
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "workshop-03" / "data" / "census_counties.csv"
BASE = "https://api.census.gov/data"
CALIFORNIA = "06"
FIELDS = {
    "B01003_001E": "total_population",
    "B19013_001E": "median_household_income",
}


def fetch(url, **kwargs):
    """GET a URL. Errors never include the address, which may hold the key."""
    try:
        return requests.get(url, timeout=60, allow_redirects=False, **kwargs)
    except requests.RequestException as error:
        sys.exit(f"Request failed: {type(error).__name__}")


def latest_year():
    """Newest year whose ACS 5-year dataset the API lists."""
    this_year = date.today().year
    for year in range(this_year, this_year - 6, -1):
        reply = fetch(f"{BASE}/{year}/acs/acs5/variables/B01003_001E.json")
        if reply.status_code == 200:
            return year
        if reply.status_code != 404:
            sys.exit(f"Checking {year}: HTTP {reply.status_code}")
        print(f"{year}: no ACS 5-year dataset")
    sys.exit("No recent ACS 5-year dataset found")


load_dotenv(ROOT / ".env")
key = (os.getenv("CENSUS_API_KEY") or "").strip()
if not key:
    sys.exit("CENSUS_API_KEY is not set in .env")

year = latest_year()
print(f"Most recent ACS 5-year dataset: {year}")

for field in FIELDS:
    reply = fetch(f"{BASE}/{year}/acs/acs5/variables/{field}.json")
    if reply.status_code != 200:
        sys.exit(f"Checking {field}: HTTP {reply.status_code}")
    info = reply.json()
    print(f"{field}: {info['concept']} | {info['label']}")

url = f"{BASE}/{year}/acs/acs5"
params = {
    "get": ",".join(["NAME", *FIELDS]),
    "for": "county:*",
    "in": f"state:{CALIFORNIA}",
}
query = "&".join(f"{name}={value}" for name, value in params.items())
print(f"Request: {url}?{query}&key=KEY")

reply = fetch(url, params={**params, "key": key})
if reply.status_code != 200:
    sys.exit(f"Data request: HTTP {reply.status_code} (a redirect can mean a bad key)")
try:
    header, *rows = reply.json()
except ValueError:
    sys.exit("Data request: the reply was not JSON")
if not rows:
    sys.exit("The API returned no rows")

rows = sorted((dict(zip(header, row)) for row in rows), key=lambda r: r["county"])
with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["year", "state_fips", "county_fips", "name", *FIELDS.values()])
    for r in rows:
        writer.writerow([year, r["state"], r["county"], r["NAME"], *(r[c] for c in FIELDS)])

# Census uses blanks or large negative numbers where it has no estimate.
missing = [r["NAME"] for r in rows if any(r[c] is None or float(r[c]) < 0 for c in FIELDS)]
print(f"Saved {len(rows)} counties to {OUT.relative_to(ROOT).as_posix()}")
print(f"Counties without an estimate: {missing or 'none'}")
