"""
HelloFresh FY2025 benchmarks and model inputs.
Provenance labels:
  DISCLOSED  = taken directly from HelloFresh investor reports / earnings calls
  ESTIMATED  = published industry benchmark with source cited
  MODELLED   = derived calculation from disclosed + estimated inputs
"""

# ---------------------------------------------------------------------------
# Cohort
# ---------------------------------------------------------------------------

COHORT_SIZE = {
    "value": 1000,
    "provenance": "MODELLED",
    "source": (
        "Scales to any size. HelloFresh acquires ~500K–800K new subscribers per "
        "quarter (derived from active customer change + estimated churn, "
        "HelloFresh FY2025 Annual Report)."
    ),
    "range": (100, 10_000),
}

# ---------------------------------------------------------------------------
# Churn
# ---------------------------------------------------------------------------

WEEKLY_CHURN_BASE = {
    "value": 0.12,
    "provenance": "ESTIMATED",
    "source": "Recurly Research 2024 — subscription industry churn benchmark, weeks 1–8.",
    "range": (0.08, 0.18),
}

WEEKLY_CHURN_STABLE = {
    "value": 0.04,
    "provenance": "ESTIMATED",
    "source": "Recurly Research 2024 — post-habit-formation benchmark, weeks 9+.",
    "range": (0.02, 0.07),
}

PAUSE_RATE = {
    "value": 0.18,
    "provenance": "ESTIMATED",
    "source": "Subscription industry benchmark. Range: 10–30%.",
    "range": (0.10, 0.30),
}

WINBACK_RATE = {
    "value": 0.35,
    "provenance": "ESTIMATED",
    "source": "Subscription industry benchmark. Range: 20–50%.",
    "range": (0.20, 0.50),
}

# ---------------------------------------------------------------------------
# Revenue & margin
# ---------------------------------------------------------------------------

REVENUE_PER_WEEK = {
    "value": 49.0,
    "provenance": "DISCLOSED",
    "source": "HelloFresh FY2025 Annual Report — disclosed average order value (€).",
    "range": (35.0, 65.0),
}

GROSS_MARGIN_PCT = {
    "value": 0.25,
    "provenance": "DISCLOSED",
    "source": (
        "HelloFresh FY2025 — meal kit AEBITDA margin 13.5%; "
        "gross margin approximately 24–27%. Range: 22–28%."
    ),
    "range": (0.22, 0.28),
}

# ---------------------------------------------------------------------------
# Acquisition cost
# ---------------------------------------------------------------------------

CAC = {
    "value": 70.0,
    "provenance": "DISCLOSED/MODELLED",
    "source": (
        "Derived from HelloFresh disclosed marketing spend (~€1.4B FY2025) "
        "divided by new customers acquired (~18–20M gross). Range: €55–€90."
    ),
    "range": (55.0, 90.0),
}

# ---------------------------------------------------------------------------
# Retention horizon
# ---------------------------------------------------------------------------

RETENTION_HORIZON_OPTIONS = [10, 20, 52]
RETENTION_HORIZON_DEFAULT = 20  # matches HelloFresh's own disclosed metric window

RETENTION_HORIZON_NOTE = (
    "HelloFresh disclosed net revenue per conversion after 20 weeks = +21% vs "
    "H2 2023 (at 10 weeks: +16%). Default set to 20 weeks to match their metric."
)

# ---------------------------------------------------------------------------
# Intervention
# ---------------------------------------------------------------------------

INTERVENTION_COST = {
    "value": 8.0,
    "provenance": "MODELLED",
    "source": "Cost of executing one retention action per at-risk subscriber. Adjustable €0–€30.",
    "range": (0.0, 30.0),
}

INTERVENTION_UPLIFT_PP = {
    "value": 0.02,
    "provenance": "MODELLED",
    "source": "Churn rate reduction (percentage points) from the intervention. Adjustable 0–10pp.",
    "range": (0.0, 0.10),
}

# ---------------------------------------------------------------------------
# Context (for UI display)
# ---------------------------------------------------------------------------

HELLOFRESH_CONTEXT = {
    "fy2025_revenue_eur_bn": 6.8,
    "fy2025_revenue_change_pct": -9,
    "active_customers_peak": 8_100_000,
    "active_customers_q1_2025": 5_900_000,
    "marketing_spend_eur_bn": 1.4,
    "the_refresh_20wk_uplift_pct": 21,
    "the_refresh_10wk_uplift_pct": 16,
    "fy2026_guidance_low_pct": -6,
    "fy2026_guidance_high_pct": -3,
}
