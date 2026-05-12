# Requirements Brief — Australian Housing Crisis Infographic Dashboard

**Project title:** *Why Can't We Afford a Home? — Australia's Housing Crisis Explained*
**Document status:** Draft v1.0
**Prepared by:** Business Analyst (Claude)
**Date:** May 2026

---

## 1. Purpose & Audience

The app is a **public awareness dashboard** aimed at general Australian audiences. Its goal is to explain, with verifiable data, the structural causes behind Australia's housing shortage and sustained price increases since 1999. The tone is journalistic — factual, neutral, and evidential — not advocacy or partisan commentary.

---

## 2. Scope & Boundaries

**In scope:**
- National-level data with state/territory breakdowns across all 8 themes
- Timeline: 1 July 1999 (introduction of the 50% CGT discount) through to latest available data
- Policy context annotations on charts (key events, legislation dates)
- Net migration: arrivals minus departures (not gross), by state and nationally
- Net interstate migration shown separately at state level

**Out of scope:**
- Real-time live data feeds (data will be baked in from verified sources)
- User login, data export, or CMS
- Local government / suburb-level granularity

---

## 3. Themes & Modules

The dashboard will present **8 causal theme modules**, each as a panel with charts, KPI tiles, and contextual callouts.

| # | Theme | Notes |
|---|-------|-------|
| 1 | CGT discount & negative gearing policy history | Policy timeline; starting inflection point |
| 2 | Supply — dwelling commencements vs demand | Core supply/demand gap |
| 3 | Population — net overseas & interstate migration | Arrivals minus departures; state drill-down |
| 4 | Interest rates & borrowing costs | RBA cash rate overlaid with house price index |
| 5 | Zoning & planning restrictions | Approvals vs commencements lag |
| 6 | Construction costs & labour shortages | Input cost index |
| 7 | Foreign investment | FIRB approvals data |
| 8 | Government grants & demand stimulus | FHOG, HomeBuilder timelines |

A scrolling **ticker bar** at the top will show live headline KPIs (national median price, vacancy rate, NOM, cash rate).

A **vacant/empty dwellings panel** sits between modules 2 and 3, with the AHURI/ABS breakdown clearly labelled.

---

## 4. Data Sources

All data must be cited inline on the chart. Three tiers of source credibility are used:

### Tier 1 — Primary government sources (highest confidence)

| Data series | Source | URL |
|---|---|---|
| Dwelling commencements & completions (quarterly, by state) | ABS Building Activity (cat. 8752) | abs.gov.au |
| Net overseas migration — national & by state | ABS Overseas Migration (annual & quarterly via NOM TableBuilder) | abs.gov.au |
| Net interstate migration — by state | ABS National, State & Territory Population | abs.gov.au |
| Residential Property Price Index (8 capitals) | ABS Total Value of Dwellings (cat. 6416 / 5204) | abs.gov.au |
| RBA cash rate — full history | RBA Statistical Table F13 | rba.gov.au |
| Foreign investment approvals | FIRB Annual Reports | firb.gov.au |
| First Home Owner Grant & HomeBuilder payments | Treasury / state revenue offices | treasury.gov.au |

### Tier 2 — Supplementary / industry sources (labelled as estimates)

| Data series | Source | Note |
|---|---|---|
| Rental vacancy rates (monthly, by capital city, from 2005) | SQM Research | Proprietary methodology; clearly labelled |
| Unoccupied/empty dwelling breakdown | AHURI Brief (Sep 2022); ABS 2021 Census | Census measures stock at one point in time |
| Housing affordability (income-to-mortgage ratio) | CoreLogic / RBA Bulletin | Cross-referenced with ABS wage data |
| Social housing shortfall | AHURI Final Report (2024) | Research estimate; clearly labelled |

### Tier 3 — Research/think-tank (clearly flagged as analytical commentary)

| Source | Coverage |
|---|---|
| Grattan Institute reports | CGT/negative gearing impact analysis; zoning barriers |
| AHURI research papers | Social housing, affordability, vacancy classification |

All Tier 2 and Tier 3 data will carry a visible **"Estimate / Research Source"** badge on the chart, distinguishing them from primary ABS/RBA data.

---

## 5. Empty Dwellings Panel — Data Constraints & Display

This panel requires careful framing. The ABS 2021 Census recorded **1,043,776 unoccupied dwellings** (10.1% of stock), but this figure is not equivalent to "empty homes available to rent." The panel will show:

- Total unoccupied dwellings (ABS Census 2016 & 2021 — two data points, not a continuous series)
- Breakdown by likely reason category (AHURI classification): holiday/second homes, frictional vacancy (for sale/rent), temporarily absent occupants, land banking, short-term rental platforms (Airbnb)
- A prominent caveat: *"ABS Census records occupancy on one night only. AHURI analysis suggests only a fraction of 'unoccupied' dwellings represent genuinely withheld housing stock."*
- Note that vacancy rate increased 35.2% between 2016 and 2021 (NSW Parliamentary Research Paper, 2025), while total dwelling stock rose only 9.6%

---

## 6. Migration Display Rules

Per the brief, migration must be displayed as **net figures only** (arrivals minus departures), not gross. The following applies:

- National net overseas migration: ABS annual series (1999–2025); quarterly series available from Sep 2006
- State/territory NOM: ABS annual series; available via NOM TableBuilder
- Net interstate migration: ABS National, State & Territory Population (quarterly)
- COVID period (2020–2022) to be clearly annotated as a structural break; border closure data labelled
- Emigration (departures) to be shown as a separate line where the data permits, so the audience can see both sides of the equation

---

## 7. Visual Design

- **Style:** Neutral / journalistic. Clean, editorial aesthetic. Light mode default.
- **Typography:** Distinctive serif display font for headlines; clean sans-serif for data labels and body
- **Colour palette:** Restrained — 2–3 primary data colours, with red/amber used only for critical indicators (e.g. vacancy below 1%, prices at record highs)
- **Layout:** Dashboard with scrollable themed panels. Sticky ticker bar at top. Each panel has: headline KPI tile(s), a primary chart, and a source citation footer
- **Policy annotations:** Vertical marker lines on time-series charts for key events (1999 CGT discount, 2008 GFC, 2020 COVID, 2022 RBA rate hikes, etc.)
- **Tier 2/3 data badges:** Visual indicator on any chart using non-government data

---

## 8. Key Policy Milestones to Annotate

| Year | Event |
|---|---|
| 1999 | Howard government introduces 50% CGT discount (Ralph Review) |
| 2000 | GST introduced — construction cost impact |
| 2001–2004 | First Home Owner Grant introduced; early house price surge |
| 2008 | GFC — RBA cuts; FHOG doubled temporarily |
| 2012–2015 | Investor lending boom; APRA macro-prudential limits introduced 2014–2017 |
| 2020 | COVID borders close; HomeBuilder grant; RBA cash rate to 0.1% |
| 2022 | RBA begins fastest rate hiking cycle in 30 years (0.1% → 4.35%) |
| 2022–23 | Record net overseas migration (peak 538,000 NOM in 2022–23) |
| 2025 | RBA begins cutting; NOM falling but rental vacancy still at 1.0% nationally |

---

## 9. Outstanding Data Gaps / Risks

| Issue | Mitigation |
|---|---|
| No continuous vacant dwelling series (ABS Census is 5-yearly) | Use 2016 & 2021 Census points; supplement with Prosper Australia water-use estimates (Tier 3, clearly labelled) |
| SQM vacancy series only starts 2005 | Pre-2005 rental vacancy: note data unavailable; use REIA survey data where possible |
| FIRB data quality varies year to year | Annotate known data quality changes; use Treasury-reported figures |
| State-level NOM TableBuilder requires ABS subscription | Public annual state-level data available in ABS Overseas Migration release; sufficient for annual chart |

---

## 10. Next Steps

Once confirmed, the build sequence will be:

1. Establish the data layer (hardcoded verified figures per source, labelled by tier)
2. Build the ticker bar and KPI tile components
3. Build each of the 8 theme panels with Chart.js time-series charts
4. Add policy milestone annotations
5. Add the empty dwellings panel with AHURI breakdown
6. Final styling pass — typography, colour, source badges
