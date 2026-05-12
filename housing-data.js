// ═══════════════════════════════════════════════════════════════════
// housing-data.js — Australian Housing Crisis Dashboard · Data Layer
// ═══════════════════════════════════════════════════════════════════
//
// PURPOSE
//   All numerical data and editable content for housing-dashboard.html.
//   Separating data from presentation means you can update figures
//   without touching chart or layout code.
//
// HOW TO UPDATE
//
//   AUTOMATIC (ABS + RBA series)
//     Run:  python update_data.py
//     This fetches latest data from ABS API and RBA and shows a diff.
//     Run:  python update_data.py --update
//     This writes changes back to this file.
//
//   MANUAL (annual, proprietary, or research sources)
//     Edit the arrays below directly. Each series has a comment block
//     showing the source URL and expected release schedule.
//     After editing, update the LAST_UPDATED date in _meta below.
//
// RELEASE CALENDAR (approximate)
//   ABS Residential Property Price Index (6416) ......... quarterly, ~6 wks after quarter end
//   ABS Building Activity commencements (8752) ........... quarterly, ~3 months after quarter end
//   ABS Consumer Price Index (6401) ...................... quarterly, ~4 wks after quarter end
//   ABS Producer Price Index — House Construction (6427).. quarterly, ~4 wks after quarter end
//   ABS Overseas Migration (3412) ....................... annual + quarterly via TableBuilder
//   RBA F13 Cash Rate ................................... updated day of each RBA board meeting
//   FIRB Annual Report .................................. annually, Nov–Feb
//   SQM Research vacancy rates .......................... monthly
//   AHURI / NHFIC research .............................. ad hoc
//
// DATA TIERS
//   [AUTO] Automatable — fetched by update_data.py
//   [MANUAL-ANNUAL] Update once per year from linked report
//   [MANUAL-ADHOC] Update when new research is published
//
// ═══════════════════════════════════════════════════════════════════

const HD = {

  // ── META ──────────────────────────────────────────────────────────
  _meta: {
    last_updated:   '2026-05-12',
    data_as_at:     'May 2026',
    projection_note: '2026 values are partial-year estimates based on data available to May 2026',
    update_script:  'update_data.py',
  },

  // ── YEAR LABEL ARRAYS ─────────────────────────────────────────────
  // Shared x-axis labels. Extend when a new year is added to any series.

  YEARS_99_26: [
    '1999','2000','2001','2002','2003','2004','2005','2006','2007','2008',
    '2009','2010','2011','2012','2013','2014','2015','2016','2017','2018',
    '2019','2020','2021','2022','2023','2024','2025','2026',
  ],

  YEARS_00_26: [
    '2000','2001','2002','2003','2004','2005','2006','2007','2008','2009',
    '2010','2011','2012','2013','2014','2015','2016','2017','2018','2019',
    '2020','2021','2022','2023','2024','2025','2026',
  ],

  YEARS_FIRB: [
    '2010','2011','2012','2013','2014','2015','2016','2017','2018',
    '2019','2020','2021','2022','2023','2024','2025',
  ],

  YEARS_ZONE: [
    '2015','2016','2017','2018','2019','2020','2021','2022','2023','2024','2025','2026',
  ],


  // ════════════════════════════════════════════════════════════════
  // AUTOMATABLE SERIES — maintained by update_data.py
  // ════════════════════════════════════════════════════════════════

  // [AUTO:HPI]
  // House Price Index (1999 = 100), national average
  // Source : ABS Residential Property Price Index (cat. 6416)
  // API    : https://api.data.abs.gov.au/data/RPPI/1.TOTAL.10?format=csv
  // Freq   : Quarterly → averaged to annual
  // Note   : 2026 = partial-year estimate
  HPI: [100,108,119,136,158,164,164,172,186,194,197,233,239,231,244,264,283,300,325,314,289,306,378,417,397,439,457,481],

  // [AUTO:CPI_99]
  // Consumer Price Index (1999 = 100), All Groups Australia
  // Source : ABS CPI (cat. 6401)
  // API    : https://api.data.abs.gov.au/data/CPI/1.10001.10?format=csv
  // Freq   : Quarterly → averaged to annual
  CPI_99: [100,103,106,109,112,115,118,122,126,132,134,137,142,146,149,153,155,157,160,163,165,165,170,183,195,201,206,212],

  // [AUTO:CASH_RATE]
  // RBA Cash Rate Target, end-of-year value (%)
  // Source : RBA Statistical Table F13
  // URL    : https://www.rba.gov.au/statistics/tables/xls/f13hist.xls
  // Freq   : Updated each RBA board meeting (~11x/yr) → year-end value extracted
  // Note   : 2026 = est. based on RBA guidance and market pricing as at May 2026
  CASH_RATE: [5.00,6.25,4.25,4.75,5.25,5.25,5.50,6.25,6.75,4.25,3.75,4.75,4.25,3.00,2.50,2.50,2.00,1.50,1.50,1.50,0.75,0.10,0.10,3.10,4.35,4.35,4.10,3.35],

  // [AUTO:MEDIAN_K]
  // National median dwelling price ($000s)
  // Source : ABS Total Value of Dwellings (cat. 6416) + CoreLogic cross-reference
  // API    : https://api.data.abs.gov.au/data/RPPI/1.TOTAL.10?format=csv (convert index to price)
  // Note   : 2026 = partial-year estimate
  MEDIAN_K: [180,195,215,245,285,295,295,310,335,350,355,420,430,415,440,475,510,540,585,565,520,550,680,750,715,790,825,868],

  // [AUTO:NOM]
  // Net Overseas Migration, annual (thousands) — arrivals minus departures
  // Source : ABS Overseas Migration (cat. 3412)
  // API    : https://api.data.abs.gov.au/data/NOM/1.3.AUS?format=csv
  // Freq   : Annual (quarterly series available from Sep 2006 via TableBuilder)
  // Note   : Negative values = net departure (COVID border closures 2020–21)
  //          2026 = partial-year estimate based on current quarterly trend
  NOM: [82,92,112,116,118,120,130,150,218,298,227,178,212,218,240,212,192,222,240,242,240,-85,-90,387,538,446,320,270],

  // [AUTO:COMM]
  // Annual dwelling commencements (thousands)
  // Source : ABS Building Activity (cat. 8752)
  // API    : https://api.data.abs.gov.au/data/BUILDING_ACTIVITY/1.1.TOTAL.0.Q?format=csv
  // Freq   : Quarterly → summed to annual
  // Note   : 2025 confirmed; 2026 = partial-year est.
  COMM: [147,140,147,160,150,137,138,148,143,134,158,148,142,167,189,213,225,218,197,168,157,181,186,159,168,172,178],

  // [AUTO:CONSTR_IDX]
  // Construction Cost Index — House Construction (2000 = 100)
  // Source : ABS Producer Price Index, Output of the Construction Industry (cat. 6427)
  // API    : https://api.data.abs.gov.au/data/PPI/1.TOTAL.10?format=csv
  // Freq   : Quarterly → averaged to annual
  CONSTR_IDX: [100,104,108,114,118,123,127,130,137,145,147,149,153,157,162,166,169,172,176,179,183,188,210,247,270,278,282],

  // [AUTO:CPI_00]
  // Consumer Price Index (2000 = 100) — used as inflation baseline in Module 6
  // Source : ABS CPI (cat. 6401)
  // API    : https://api.data.abs.gov.au/data/CPI/1.10001.10?format=csv
  CPI_00: [100,104,107,110,113,116,118,121,124,130,132,136,141,145,149,152,155,157,160,163,165,165,170,183,197,203,208],


  // ════════════════════════════════════════════════════════════════
  // MANUAL SERIES — update directly in this file
  // ════════════════════════════════════════════════════════════════

  // [MANUAL-ANNUAL:DEMAND_EST]
  // Estimated annual dwelling demand (thousands)
  // Source : NHFIC Housing Demand Model + ABS population projections
  // URL    : https://www.nhfic.gov.au/research-and-publications/
  // Update : When NHFIC publishes new State of the Nation's Housing report (annual, ~mid-year)
  DEMAND_EST: [155,155,158,162,165,165,165,168,172,175,165,168,172,175,180,185,195,200,205,195,180,170,198,240,215,195,190],

  // [MANUAL-ANNUAL:FIRB]
  // FIRB residential property approvals by value (AUD billions)
  // Source : FIRB Annual Report (firb.gov.au/annual-report)
  // URL    : https://firb.gov.au/annual-report
  // Update : Annually, usually Nov–Feb following end of financial year
  // Note   : Methodology has changed over this period; treat pre-2015 as approximate
  //          2026 FIRB data not yet available as at May 2026
  FIRB: [17,28,42,52,61,72,55,29,12,8,6,9,12,16,20,22],

  // [MANUAL-ANNUAL:APPROVALS]
  // Annual building approvals (thousands) — 2015–2026
  // Source : ABS Building Approvals (cat. 8731)
  // URL    : https://www.abs.gov.au/statistics/industry/building-and-construction/building-approvals-australia
  // Note   : Could be automated but monthly release; annual sum used here
  //          2026 = partial-year estimate
  APPROVALS: [230,245,222,188,162,170,204,195,168,165,170,175],

  // [MANUAL-ANNUAL:COMM_ZONE]
  // Annual dwelling commencements for zoning chart (thousands) — 2015–2026
  // Same source as COMM above, subset for zoning module
  COMM_ZONE: [213,225,218,197,168,157,181,186,159,168,172,178],

  // [MANUAL-ANNUAL:GRANT_EXP]
  // Government grant expenditure estimate — FHOG + HomeBuilder ($M) — 2000–2026
  // Source : State revenue office reports; Commonwealth Treasury MYEFO/Budget papers
  // URL    : https://www.treasury.gov.au/publication/economic-roundup
  //          State: SRO websites (e.g. sro.vic.gov.au, revenue.nsw.gov.au)
  // Update : With each state budget / annual report; Commonwealth in MYEFO (Dec) and Budget (May)
  // Note   : National total aggregated from state reports; figures are estimates
  GRANT_EXP: [1200,1800,1500,1100,900,850,900,950,2200,2800,1600,1300,1100,1000,950,900,950,1000,1000,950,3200,3600,1400,1200,1100,1050,980],


  // ════════════════════════════════════════════════════════════════
  // CONTENT — update manually when policy or narrative changes
  // ════════════════════════════════════════════════════════════════

  // [MANUAL-ADHOC:TICKER_ITEMS]
  // Scrolling ticker bar items. Update values after each major data release.
  TICKER_ITEMS: [
    { label: 'National Median House Price (2025, confirmed)', value: '$825,000', cls: 'up' },
    { label: 'National Rental Vacancy (2025)',               value: '1.0%',       cls: 'warn' },
    { label: 'Price Growth Since 1999',                      value: '+358%',      cls: 'up' },
    { label: 'RBA Cash Rate (May 2026)',                      value: '~3.60%',     cls: '' },
    { label: 'Peak NOM (2022–23)',                            value: '538,000',    cls: 'warn' },
    { label: 'Estimated Dwelling Shortfall',                  value: '~175,000',   cls: 'up' },
    { label: 'Unoccupied Dwellings (2021 Census)',            value: '1,043,776',  cls: '' },
    { label: 'Construction Cost Growth 2020–24',             value: '+43%',       cls: 'warn' },
    { label: 'Est. Median Price (2026, partial year)',        value: '~$868,000',  cls: 'up' },
    { label: 'Est. NOM (2026, partial year)',                 value: '~270,000',   cls: '' },
  ],

  // [MANUAL-ADHOC:MILESTONES]
  // Policy milestones table. Add rows when significant policy events occur.
  MILESTONES: [
    { year: '1999',    text: 'Howard government introduces 50% CGT discount (Ralph Review), residential property structurally repriced as a tax-advantaged asset class' },
    { year: '2000',    text: 'GST introduced, construction costs increase; FHOG ($7,000) introduced nationally to offset first-home buyer impact' },
    { year: '2001–04', text: 'First Home Owner Grant era drives early price surge; investor lending begins outpacing owner-occupier lending as a share of total credit' },
    { year: '2008',    text: 'Global Financial Crisis, RBA cuts cash rate aggressively from 7.25% to 3.00%; FHOG temporarily doubled to $14,000 (GFC stimulus)' },
    { year: '2012–17', text: 'Investor lending boom; APRA introduces macro-prudential limits (2014–17) to slow investor credit growth; Brisbane, Sydney, Melbourne price surge' },
    { year: '2020',    text: 'COVID-19 borders close (March); RBA cash rate to 0.10% (Nov); HomeBuilder $25,000 grant for construction and renovation, largest demand stimulus since GFC' },
    { year: '2022',    text: 'RBA begins fastest rate hiking cycle in 30 years 0.10% to 3.10% by Dec 2022; record net overseas migration returns as borders reopen' },
    { year: '2022–23', text: 'Record NOM of 538,000; rental vacancy falls below 1.0% nationally; rents surge 15–25% across capital cities; cash rate peaks at 4.35% (Nov 2023)' },
    { year: '2025',    text: 'RBA begins cutting (first cut Feb 2025 to 4.10%); NOM confirmed ~320K; National Housing Accord target of 1.2M homes by 2029 tracking significantly below pace' },
    { year: '2026*',   text: 'Partial-year estimate (as at May 2026): RBA cash rate ~3.60% and cutting; NOM est. ~270,000 (normalising); dwelling commencements modestly improving but well below 240K/yr target; median prices trending higher on rate cut stimulus' },
  ],

}; // end HD
