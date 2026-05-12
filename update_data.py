#!/usr/bin/env python3
"""
update_data.py — Housing Crisis Dashboard Data Updater
=======================================================

Fetches the latest data from ABS API and RBA, compares it against
the current values in housing-data.js, and reports what has changed.

AUTOMATABLE SERIES
  ABS (via REST API):
    · Residential Property Price Index  (cat. 6416)  → HPI, MEDIAN_K
    · Consumer Price Index              (cat. 6401)  → CPI_99, CPI_00
    · Building Activity commencements   (cat. 8752)  → COMM
    · Producer Price Index, construction(cat. 6427)  → CONSTR_IDX
    · Overseas Migration                (cat. 3412)  → NOM
  RBA (via XLS download):
    · Statistical Table F13 (Cash Rate Target)       → CASH_RATE

MANUAL SERIES (edit housing-data.js directly)
  · DEMAND_EST  — NHFIC State of the Nation's Housing (annual)
  · FIRB        — FIRB Annual Report (annual, Nov–Feb)
  · APPROVALS   — ABS Building Approvals (cat. 8731, monthly → annual sum)
  · COMM_ZONE   — Same as COMM, subset
  · GRANT_EXP   — State SRO + Treasury budget papers

USAGE
  python update_data.py              # Diff only — shows what changed, no writes
  python update_data.py --update     # Fetch + write changes to housing-data.js
  python update_data.py --series HPI CPI_99   # Check specific series only
  python update_data.py --list-dataflows      # Browse available ABS dataflows

REQUIREMENTS
  pip install requests openpyxl

ABS API REFERENCE
  Base URL : https://api.data.abs.gov.au
  Docs     : https://api.data.abs.gov.au (OpenAPI spec linked on page)
  Browser  : https://explore.data.abs.gov.au (find dataflow IDs + key structures)
  Format   : CSV is used here (simpler than SDMX-JSON)
             Add ?format=csv&startPeriod=YYYY-Q1 to any data endpoint

  To find a dataflow's key structure:
    https://api.data.abs.gov.au/dataflow/ABS/{DATAFLOW_ID}?references=all
"""

import argparse
import csv
import io
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Optional

try:
    import requests
except ImportError:
    sys.exit("ERROR: 'requests' not installed.  Run: pip install requests openpyxl")

try:
    import openpyxl
except ImportError:
    sys.exit("ERROR: 'openpyxl' not installed.  Run: pip install requests openpyxl")


# ── PATHS ──────────────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent
DATA_FILE  = SCRIPT_DIR / "housing-data.js"

# ── ABS API CONFIG ─────────────────────────────────────────────────────────────
#
# Each entry maps a series name to its ABS API endpoint and processing rules.
#
# Keys:
#   dataflow    ABS dataflow identifier (verify at explore.data.abs.gov.au)
#   key         Dimension key (find via dataflow structure endpoint)
#   freq        'Q' = quarterly, 'A' = annual
#   aggregate   'avg' | 'sum' | 'last'  — how to convert quarterly → annual
#   start_year  First year to fetch
#   base_year   If set, values are rebased so base_year = 100
#   scale       Multiply raw values by this (e.g. 0.001 converts units to thousands)
#   note        Human-readable description for diff output
#
# IMPORTANT: ABS dataflow IDs and key structures sometimes change between API
# versions. If you get a 404 or empty response, browse to:
#   https://explore.data.abs.gov.au
# and search for the catalogue number (e.g. "6416") to find the current ID.
#
ABS_SERIES = {
    "CPI_99": {
        "dataflow":   "CPI",
        "key":        "1.10001.10",        # Measure=Index, Index=All groups, TSEST=Original
        "freq":       "Q",
        "aggregate":  "avg",
        "start_year": 1999,
        "base_year":  1999,
        "note":       "CPI All Groups Australia (1999=100)",
    },
    "CPI_00": {
        "dataflow":   "CPI",
        "key":        "1.10001.10",
        "freq":       "Q",
        "aggregate":  "avg",
        "start_year": 2000,
        "base_year":  2000,
        "note":       "CPI All Groups Australia (2000=100)",
    },
    "HPI": {
        "dataflow":   "RPPI",
        "key":        "1.TOTAL.10",        # Measure=Index, Region=Total 8 capitals, TSEST=Original
        "freq":       "Q",
        "aggregate":  "avg",
        "start_year": 1999,
        "base_year":  1999,
        "note":       "Residential Property Price Index, weighted avg 8 capitals (1999=100)",
    },
    "COMM": {
        "dataflow":   "BUILDING_ACTIVITY",
        "key":        "1.1.TOTAL.0.Q",    # Commencements, all dwelling types, total, original
        "freq":       "Q",
        "aggregate":  "sum",
        "start_year": 2000,
        "scale":      0.001,               # ABS reports in units → convert to thousands
        "note":       "Dwelling commencements, annual total (thousands)",
    },
    "CONSTR_IDX": {
        "dataflow":   "PPI",
        "key":        "2.290101.10",       # Output index, house construction, original
        "freq":       "Q",
        "aggregate":  "avg",
        "start_year": 2000,
        "base_year":  2000,
        "note":       "Producer Price Index, house construction (2000=100)",
    },
    "NOM": {
        "dataflow":   "NOM",
        "key":        "1.3.AUS",           # Net, all visa categories, Australia
        "freq":       "A",
        "aggregate":  "last",
        "start_year": 1999,
        "scale":      0.001,               # ABS reports persons → convert to thousands
        "note":       "Net overseas migration, annual (thousands)",
    },
}

ABS_BASE_URL = "https://api.data.abs.gov.au/data"
RBA_F13_URL  = "https://www.rba.gov.au/statistics/tables/xls/f13hist.xls"


# ── ABS FETCH ──────────────────────────────────────────────────────────────────

def fetch_abs_csv(dataflow: str, key: str, start_year: int) -> list[dict]:
    """Fetch a series from ABS API in CSV format. Returns list of row dicts."""
    start = f"{start_year}-Q1" if "-Q" not in str(start_year) else str(start_year)
    url = f"{ABS_BASE_URL}/{dataflow}/{key}"
    params = {"format": "csv", "startPeriod": start}
    try:
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
    except requests.HTTPError as e:
        if e.response.status_code == 404:
            print(f"  ⚠  404 for {dataflow}/{key}.")
            print(f"     Verify the dataflow ID and key at: https://explore.data.abs.gov.au")
            print(f"     (Search for the catalogue number, e.g. '6416' for RPPI)")
        else:
            print(f"  ⚠  HTTP {e.response.status_code} fetching {dataflow}: {e}")
        return []
    except requests.RequestException as e:
        print(f"  ⚠  Network error fetching {dataflow}: {e}")
        return []

    reader = csv.DictReader(io.StringIO(r.text))
    return list(reader)


def parse_period(period_str: str) -> Optional[tuple[int, Optional[int]]]:
    """Parse 'YYYY-Qn' or 'YYYY' into (year, quarter_or_None)."""
    if not period_str:
        return None
    m_q = re.match(r"(\d{4})-Q(\d)", period_str)
    if m_q:
        return int(m_q.group(1)), int(m_q.group(2))
    m_a = re.match(r"(\d{4})", period_str)
    if m_a:
        return int(m_a.group(1)), None
    return None


def rows_to_annual(rows: list[dict], aggregate: str, scale: float = 1.0) -> dict[int, float]:
    """Convert ABS CSV rows to a {year: value} dict using the requested aggregation."""
    # ABS CSV columns: ..., TIME_PERIOD, OBS_VALUE
    # Find columns case-insensitively
    if not rows:
        return {}
    col_period = next((c for c in rows[0] if "TIME_PERIOD" in c.upper()), None)
    col_value  = next((c for c in rows[0] if "OBS_VALUE"  in c.upper()), None)
    if not col_period or not col_value:
        print(f"  ⚠  Could not find TIME_PERIOD or OBS_VALUE columns in response.")
        print(f"     Columns found: {list(rows[0].keys())}")
        return {}

    quarterly: dict[int, list[float]] = {}
    annual:    dict[int, float]       = {}

    for row in rows:
        raw_period = row.get(col_period, "").strip()
        raw_value  = row.get(col_value,  "").strip()
        if not raw_value or raw_value in ("", ".."):
            continue
        parsed = parse_period(raw_period)
        if not parsed:
            continue
        year, quarter = parsed
        try:
            val = float(raw_value) * scale
        except ValueError:
            continue

        if quarter is not None:
            quarterly.setdefault(year, []).append(val)
        else:
            annual[year] = val

    # Aggregate quarterly → annual
    for year, vals in quarterly.items():
        if not vals:
            continue
        if aggregate == "avg":
            annual[year] = sum(vals) / len(vals)
        elif aggregate == "sum":
            annual[year] = sum(vals)
        elif aggregate == "last":
            annual[year] = vals[-1]

    return annual


def apply_base_year(annual: dict[int, float], base_year: int) -> dict[int, float]:
    """Rebase a series so base_year = 100."""
    base = annual.get(base_year)
    if base is None or base == 0:
        print(f"  ⚠  Base year {base_year} not found in data; cannot rebase.")
        return annual
    return {yr: round((v / base) * 100, 1) for yr, v in annual.items()}


def fetch_abs_series(name: str, cfg: dict) -> dict[int, float]:
    """Fetch one ABS series and return a {year: value} dict."""
    print(f"  Fetching ABS {cfg['dataflow']}/{cfg['key']}  ({cfg['note']}) …")
    rows = fetch_abs_csv(cfg["dataflow"], cfg["key"], cfg["start_year"])
    if not rows:
        return {}
    scale  = cfg.get("scale", 1.0)
    annual = rows_to_annual(rows, cfg["aggregate"], scale)
    if cfg.get("base_year"):
        annual = apply_base_year(annual, cfg["base_year"])
    return annual


# ── RBA FETCH ──────────────────────────────────────────────────────────────────

def fetch_rba_cash_rate(start_year: int = 1999) -> dict[int, float]:
    """
    Download RBA F13 XLS and extract the year-end cash rate target for each year.
    Returns {year: rate_pct}.
    """
    print(f"  Fetching RBA F13 from {RBA_F13_URL} …")
    try:
        r = requests.get(RBA_F13_URL, timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        # Try alternate URL pattern
        alt_url = "https://www.rba.gov.au/statistics/tables/xls-hist/f13hist.xls"
        print(f"  ⚠  Primary URL failed ({e}); trying {alt_url} …")
        try:
            r = requests.get(alt_url, timeout=30)
            r.raise_for_status()
        except requests.RequestException as e2:
            print(f"  ⚠  RBA F13 fetch failed: {e2}")
            print(f"     Download manually from: https://www.rba.gov.au/statistics/tables/")
            return {}

    try:
        wb = openpyxl.load_workbook(io.BytesIO(r.content), data_only=True)
    except Exception as e:
        print(f"  ⚠  Could not parse RBA XLS: {e}")
        return {}

    ws = wb.active
    # F13 layout: Column A = Date (e.g. 2-Jan-90), Column B = Cash Rate %
    # Find the header row, then iterate data rows
    year_end_rates: dict[int, tuple[date, float]] = {}

    for row in ws.iter_rows(min_row=1, values_only=True):
        date_cell, rate_cell = row[0], row[1]
        if date_cell is None or rate_cell is None:
            continue
        # Date may be a datetime object or a string
        if isinstance(date_cell, (datetime, date)):
            d = date_cell if isinstance(date_cell, date) else date_cell.date()
        elif isinstance(date_cell, str):
            for fmt in ("%d-%b-%y", "%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y"):
                try:
                    d = datetime.strptime(date_cell.strip(), fmt).date()
                    break
                except ValueError:
                    continue
            else:
                continue
        else:
            continue

        try:
            rate = float(rate_cell)
        except (TypeError, ValueError):
            continue

        if d.year < start_year:
            continue

        # Keep the latest date per year (= year-end value)
        existing = year_end_rates.get(d.year)
        if existing is None or d > existing[0]:
            year_end_rates[d.year] = (d, rate)

    return {yr: round(rate, 2) for yr, (_, rate) in sorted(year_end_rates.items())}


# ── ABS DATAFLOW DISCOVERY ─────────────────────────────────────────────────────

def list_abs_dataflows(search: str = "") -> None:
    """Print available ABS dataflows, optionally filtered by search term."""
    print("Fetching ABS dataflow list …")
    url = "https://api.data.abs.gov.au/dataflow/ABS"
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"Error: {e}")
        return

    # Response is SDMX-JSON; parse dataflow list
    data = r.json()
    dataflows = (
        data.get("data", {}).get("dataflows", [])
        or data.get("DataflowList", {}).get("Dataflow", [])
    )
    print(f"\n{'ID':<35}  NAME")
    print("-" * 80)
    for df in dataflows:
        df_id   = df.get("id") or df.get("Id") or ""
        df_name = (df.get("name") or df.get("Name") or [{}])
        if isinstance(df_name, list):
            df_name = df_name[0].get("value", "") if df_name else ""
        if search and search.lower() not in (df_id + df_name).lower():
            continue
        print(f"{df_id:<35}  {df_name}")


# ── CURRENT DATA PARSING ───────────────────────────────────────────────────────

def read_current_series(series_name: str) -> Optional[list[float]]:
    """
    Extract the current array for a named series from housing-data.js.
    Matches pattern:  // [AUTO:NAME]\n  NAME: [v, v, ...],
    Returns list of floats, or None if not found.
    """
    text = DATA_FILE.read_text(encoding="utf-8")
    # Match the array definition, allowing multi-line
    pattern = rf"\[AUTO:{re.escape(series_name)}\][^\n]*\n\s+{re.escape(series_name)}:\s*\[([^\]]+)\]"
    m = re.search(pattern, text, re.DOTALL)
    if not m:
        return None
    try:
        return [float(v.strip()) for v in m.group(1).split(",") if v.strip()]
    except ValueError:
        return None


def read_year_labels(label_array_name: str) -> Optional[list[int]]:
    """Extract year integers from a YEARS_* label array in housing-data.js."""
    text = DATA_FILE.read_text(encoding="utf-8")
    pattern = rf"{re.escape(label_array_name)}:\s*\[([^\]]+)\]"
    m = re.search(pattern, text, re.DOTALL)
    if not m:
        return None
    years = re.findall(r"'(\d{4})'", m.group(1))
    return [int(y) for y in years]


# ── DIFF & REPORT ─────────────────────────────────────────────────────────────

def diff_series(
    name:      str,
    years:     list[int],
    current:   list[float],
    fetched:   dict[int, float],
) -> dict:
    """
    Compare current values against fetched values.
    Returns a diff dict with changed/added/missing entries.
    """
    changes = []
    new_years = []

    for i, year in enumerate(years):
        fetched_val = fetched.get(year)
        if fetched_val is None:
            continue
        if i < len(current):
            current_val = current[i]
            delta = fetched_val - current_val
            if abs(delta) > 0.05:  # ignore tiny floating-point noise
                changes.append({
                    "year": year,
                    "old":  current_val,
                    "new":  fetched_val,
                    "delta": delta,
                })
        else:
            new_years.append({"year": year, "value": fetched_val})

    return {"changes": changes, "new_years": new_years}


def print_diff(name: str, diff: dict, cfg: dict) -> None:
    """Pretty-print a diff report for one series."""
    changes  = diff["changes"]
    new_yrs  = diff["new_years"]

    if not changes and not new_yrs:
        print(f"  ✓  {name}: no changes")
        return

    print(f"\n  ── {name}  ({cfg.get('note', '')})")
    if changes:
        print(f"     UPDATED VALUES ({len(changes)} year(s) changed):")
        for c in changes:
            arrow = "↑" if c["delta"] > 0 else "↓"
            print(f"       {c['year']}: {c['old']:.1f} → {c['new']:.1f}  {arrow}{abs(c['delta']):.1f}")
    if new_yrs:
        print(f"     NEW YEARS ({len(new_yrs)} added):")
        for ny in new_yrs:
            print(f"       {ny['year']}: {ny['value']:.1f}")


# ── FILE UPDATER ───────────────────────────────────────────────────────────────

def build_updated_array(
    years:    list[int],
    current:  list[float],
    fetched:  dict[int, float],
) -> list[float]:
    """Merge fetched values into the current array."""
    result = list(current)
    for i, year in enumerate(years):
        fv = fetched.get(year)
        if fv is None:
            continue
        if i < len(result):
            result[i] = fv
        else:
            # Extend to cover new years (pad with current last value if gaps)
            while len(result) < i:
                result.append(result[-1] if result else 0.0)
            result.append(fv)
    return result


def format_array(values: list[float]) -> str:
    """Format a float list as a compact JS array literal (values per line ~10)."""
    chunk_size = 14
    chunks = [values[i:i+chunk_size] for i in range(0, len(values), chunk_size)]
    lines = [",".join(f"{v}" if v == int(v) else f"{v:.1f}" for v in chunk) for chunk in chunks]
    return ",\n    ".join(lines)


def write_series_to_file(series_name: str, new_values: list[float]) -> bool:
    """Replace the data array for series_name in housing-data.js."""
    text = DATA_FILE.read_text(encoding="utf-8")
    pattern = (
        rf"(\[AUTO:{re.escape(series_name)}\][^\n]*\n"
        rf"\s+{re.escape(series_name)}:\s*\[)"
        rf"[^\]]+"
        rf"(\])"
    )
    formatted = format_array(new_values)
    replacement = rf"\g<1>{formatted}\g<2>"
    new_text, n = re.subn(pattern, replacement, text, flags=re.DOTALL)
    if n == 0:
        print(f"  ⚠  Could not find [{series_name}] marker in {DATA_FILE.name} — skipping write.")
        return False
    DATA_FILE.write_text(new_text, encoding="utf-8")
    return True


def update_meta_timestamp() -> None:
    """Update the last_updated date in _meta."""
    text     = DATA_FILE.read_text(encoding="utf-8")
    today    = date.today().isoformat()
    new_text = re.sub(
        r"(last_updated:\s*)'[^']*'",
        rf"\g<1>'{today}'",
        text,
    )
    DATA_FILE.write_text(new_text, encoding="utf-8")


# ── CASH RATE SERIES HELPERS ───────────────────────────────────────────────────

def diff_and_update_cash_rate(
    years:     list[int],
    fetched:   dict[int, float],
    do_update: bool,
) -> None:
    """Diff/update CASH_RATE, which uses the [AUTO:CASH_RATE] marker."""
    current = read_current_series("CASH_RATE")
    if current is None:
        print("  ⚠  Could not read CASH_RATE from housing-data.js")
        return

    diff = diff_series("CASH_RATE", years, current, fetched)
    print_diff("CASH_RATE", diff, {"note": "RBA Cash Rate Target, year-end (%)"})

    if do_update and (diff["changes"] or diff["new_years"]):
        new_vals = build_updated_array(years, current, fetched)
        if write_series_to_file("CASH_RATE", new_vals):
            print(f"  ✎  CASH_RATE written to {DATA_FILE.name}")


# ── MAIN ───────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch latest ABS + RBA data and diff/update housing-data.js"
    )
    parser.add_argument(
        "--update", action="store_true",
        help="Write changes back to housing-data.js (default: diff only)",
    )
    parser.add_argument(
        "--series", nargs="+", metavar="NAME",
        help="Check specific series only (e.g. --series HPI CPI_99)",
    )
    parser.add_argument(
        "--list-dataflows", action="store_true",
        help="List available ABS dataflows (useful for debugging API keys)",
    )
    parser.add_argument(
        "--search-dataflows", metavar="TERM",
        help="List ABS dataflows matching TERM",
    )
    args = parser.parse_args()

    if args.list_dataflows:
        list_abs_dataflows()
        return

    if args.search_dataflows:
        list_abs_dataflows(args.search_dataflows)
        return

    if not DATA_FILE.exists():
        sys.exit(f"ERROR: {DATA_FILE} not found. Run this script from the housing/ directory.")

    mode = "UPDATE MODE — changes will be written" if args.update else "DIFF MODE — read-only"
    print(f"\n{'═'*60}")
    print(f"  Housing Crisis Dashboard — Data Updater")
    print(f"  {mode}")
    print(f"  {date.today()}")
    print(f"{'═'*60}\n")

    years_99 = read_year_labels("YEARS_99_26")
    years_00 = read_year_labels("YEARS_00_26")

    if not years_99 or not years_00:
        sys.exit("ERROR: Could not read year label arrays from housing-data.js")

    series_to_run = args.series if args.series else list(ABS_SERIES.keys()) + ["CASH_RATE"]
    any_changes   = False

    # ── ABS SERIES ───────────────────────────────────────────────────
    print("ABS API SERIES")
    print("─" * 60)

    for name, cfg in ABS_SERIES.items():
        if name not in series_to_run:
            continue

        fetched = fetch_abs_series(name, cfg)
        if not fetched:
            print(f"  ✗  {name}: no data returned (check API key above)")
            continue

        years   = years_99 if cfg["start_year"] == 1999 else years_00
        current = read_current_series(name)
        if current is None:
            print(f"  ⚠  {name}: could not read current values from housing-data.js")
            continue

        diff = diff_series(name, years, current, fetched)
        print_diff(name, diff, cfg)

        if diff["changes"] or diff["new_years"]:
            any_changes = True
            if args.update:
                new_vals = build_updated_array(years, current, fetched)
                if write_series_to_file(name, new_vals):
                    print(f"  ✎  {name} written.")

    # ── RBA CASH RATE ────────────────────────────────────────────────
    if "CASH_RATE" in series_to_run:
        print(f"\nRBA SERIES")
        print("─" * 60)
        rba_data = fetch_rba_cash_rate(start_year=1999)
        if rba_data:
            diff_and_update_cash_rate(years_99, rba_data, do_update=args.update)
            if any(
                diff_series("CASH_RATE", years_99, read_current_series("CASH_RATE") or [], rba_data)["changes"]
            ):
                any_changes = True

    # ── SUMMARY ─────────────────────────────────────────────────────
    print(f"\n{'═'*60}")
    if any_changes:
        if args.update:
            update_meta_timestamp()
            print(f"  ✔  Done. housing-data.js updated. last_updated set to {date.today()}.")
            print(f"\n  MANUAL SERIES — update housing-data.js directly if needed:")
            print(f"    DEMAND_EST   https://www.nhfic.gov.au/research-and-publications/")
            print(f"    FIRB         https://firb.gov.au/annual-report")
            print(f"    APPROVALS    https://www.abs.gov.au/statistics/industry/building-and-construction/")
            print(f"    GRANT_EXP    https://www.treasury.gov.au + state SRO sites")
        else:
            print(f"  ℹ  Changes detected. Run with --update to write them.")
    else:
        print(f"  ✓  All series are current. No changes needed.")
    print(f"{'═'*60}\n")


if __name__ == "__main__":
    main()
