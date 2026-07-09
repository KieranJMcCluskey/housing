# Why Can't We Afford a Home?
### Australia's Housing Crisis — Explained with Data

A single-file, standalone infographic dashboard that traces the structural causes of Australia's sustained housing price growth since 1999. Built for general audiences: factual, neutral, and evidential.

**[View the live dashboard →](https://housing-affordability-data.netlify.app/)**

Or open locally: **[index.html](index.html)**

---

## What it covers

Eight causal theme modules, each with charts, KPI tiles, and policy annotations:

| # | Theme |
|---|-------|
| 1 | CGT discount and negative gearing — the 1999 inflection point |
| 2 | Supply: dwelling commencements vs estimated demand |
| 3 | Population: net overseas and interstate migration |
| 4 | Interest rates and borrowing costs |
| 5 | Zoning and planning restrictions |
| 6 | Construction costs and labour shortages |
| 7 | Foreign investment (FIRB approvals) |
| 8 | Government grants and demand stimulus |

Plus a scrolling headline ticker and a vacant dwellings panel with AHURI classification.

---

## Files

| File | Purpose |
|---|---|
| `index.html` | The dashboard — open this in a browser |
| `housing-data.js` | All data arrays and editable content (edit this to update figures) |
| `update_data.py` | Python script to fetch latest ABS and RBA data automatically |
| `housing-crisis-dashboard-requirements-brief.md` | Original requirements and data source reference |

---

## Keeping the data current

### Automatic (ABS + RBA series)

```bash
# See what has changed since the last update
python update_data.py

# Write the changes to housing-data.js
python update_data.py --update

# Update a single series only
python update_data.py --update --series HPI
```

Requires Python 3.8+ and two packages:

```bash
pip install requests openpyxl
```

**What gets updated automatically:**

| Series | Source | Frequency |
|---|---|---|
| House Price Index | ABS Residential Property Price Index (cat. 6416) | Quarterly |
| Consumer Price Index | ABS CPI (cat. 6401) | Quarterly |
| Dwelling commencements | ABS Building Activity (cat. 8752) | Quarterly |
| Construction cost index | ABS Producer Price Index (cat. 6427) | Quarterly |
| Net overseas migration | ABS Overseas Migration (cat. 3412) | Annual |
| RBA cash rate | RBA Statistical Table F13 | Each board meeting |

### Manual (annual or proprietary sources)

Edit `housing-data.js` directly for:

- **FIRB approvals** — update annually from [firb.gov.au/annual-report](https://firb.gov.au/annual-report) (usually released Nov–Feb)
- **Dwelling demand estimate** — update when NHFIC publishes its State of the Nation's Housing report (annual, mid-year)
- **Government grant expenditure** — aggregate from state revenue offices and Commonwealth Budget/MYEFO papers
- **Ticker bar values and milestone descriptions** — update after major data releases or policy events

After any manual edit, update the `last_updated` date in the `_meta` block at the top of `housing-data.js`.

---

## Data sources

All charts cite their source inline. Three tiers are used:

- **Tier 1** — Primary government data (ABS, RBA, FIRB, Treasury). Highest confidence.
- **Tier 2** — Industry and research estimates (SQM Research, AHURI, CoreLogic). Clearly labelled.
- **Tier 3** — Analytical commentary (Grattan Institute, AHURI research papers). Flagged as interpretation.

---

## Running locally

No build step, no server required. Just open the HTML file:

```bash
open index.html
```

Or drag it into any browser. `housing-data.js` must be in the same folder as the HTML file.

---

## Data as at

May 2026. 2026 values are partial-year estimates based on data available to that date.
