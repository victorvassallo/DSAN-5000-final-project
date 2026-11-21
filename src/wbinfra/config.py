import os
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw-data"
PROCESSED = ROOT / "data" / "processed-data"
DOCS = RAW / "docs"
FIGURES = ROOT / "report" / "figures"

SECTORS = {
    "Transport and Logistics": "Transport",
    "Energy": "Energy",
    "Water": "Water",
    "Urban, Subnational Finance, Tourism, and Disaster Management": "Urban & Disaster",
    "Digital & AI": "Digital",
}

REGIONS = {
    "East Asia and Pacific": "East Asia & Pacific",
    "Europe and Central Asia": "Europe & Central Asia",
    "Latin America and Caribbean": "Latin America & Caribbean",
    "Eastern and Southern Africa": "Eastern & Southern Africa",
    "Western and Central Africa": "Western & Central Africa",
    "Africa": "Eastern & Southern Africa",
    "Middle East, North Africa, Afghanistan, and Pakistan": "Middle East, N. Africa, Afg. & Pak.",
    "South Asia": "South Asia",
}

OUTCOMES = [
    "Highly Unsatisfactory", "Unsatisfactory", "Moderately Unsatisfactory",
    "Moderately Satisfactory", "Satisfactory", "Highly Satisfactory",
]

INDICATORS = {
    "GOV_WGI_PV.EST": "political_stability",
    "GOV_WGI_GE.EST": "gov_effectiveness",
    "GOV_WGI_RQ.EST": "regulatory_quality",
    "GOV_WGI_CC.EST": "control_corruption",
    "NY.GDP.PCAP.KD": "gdp_pc",
    "EG.ELC.ACCS.ZS": "electricity_access",
    "SP.POP.TOTL": "population",
}

USE_NEWS = os.environ.get("USE_NEWS") == "1"
GUARDIAN_KEY = os.environ.get("GUARDIAN_API_KEY")
UA = {"User-Agent": "Mozilla/5.0"}
SEED = 5000

PALETTE = ["#1f4e79", "#d1495b", "#edae49", "#00798c", "#66a182", "#8d6a9f", "#2e4057", "#c97b63"]
OUTCOME_COLORS = {"Satisfactory": "#00798c", "Unsatisfactory": "#d1495b",
                  "Moderately Satisfactory": "#edae49", "Satisfactory or better": "#00798c",
                  "Moderately Unsatisfactory or worse": "#d1495b"}

LABELS = {
    "log_commit": "Commitment (log)", "planned_years": "Planned length (years)", "prep_months": "Preparation (months)",
    "eff_lag_months": "Effectiveness lag (months)", "n_cofinanciers": "Co-financiers", "mdb_cofinance": "Other MDB co-financing",
    "n_sites": "Sites", "log_sites": "Sites (log)", "site_spread_km": "Site spread (km)", "pdo_words": "Objective length (words)",
    "n_pdo_indicators": "Objective indicators", "political_stability": "Political stability", "gov_effectiveness": "Government effectiveness",
    "regulatory_quality": "Regulatory quality", "control_corruption": "Control of corruption", "log_gdp_pc": "GDP per capita (log)",
    "electricity_access": "Electricity access", "approval_year": "Approval year", "ttl_prior_projects": "Leader's prior projects",
    "disb_at_25": "Disbursed at 25% of life", "disb_at_50": "Disbursed at 50% of life", "outcome": "Outcome rating",
    "outcome_ord": "Outcome rating", "slip_years": "Slippage (years)", "loan_ratio": "Loan disbursed", "cost_ratio": "Cost ratio",
    "cancel_share": "Cancelled share", "results_met": "Results met", "delivery_index": "Delivery index", "region": "Region",
    "sector": "Sector", "income": "Income group", "agreement": "Financing terms", "env_cat": "Environmental category",
    "project text": "Project text",
}

pio.templates["wbinfra"] = go.layout.Template(layout=dict(
    font=dict(family="Source Sans Pro, Helvetica, Arial, sans-serif", size=13, color="#2e4057"),
    colorway=PALETTE,
    paper_bgcolor="white",
    plot_bgcolor="white",
    title=dict(x=0, xanchor="left", font=dict(size=17)),
    xaxis=dict(gridcolor="#e8ecf0", zerolinecolor="#cfd6dd", ticklabelstandoff=4),
    yaxis=dict(gridcolor="#e8ecf0", zerolinecolor="#cfd6dd", ticklabelstandoff=8),
    hoverlabel=dict(bgcolor="white"),
    margin=dict(l=60, r=30, t=60, b=50),
))
pio.templates.default = "plotly_white+wbinfra"
pio.renderers.default = "notebook_connected"
