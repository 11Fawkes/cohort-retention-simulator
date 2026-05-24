"""
Cohort Retention Simulator — HelloFresh Focus
Streamlit app modelling LTV impact of retention interventions for subscription businesses.
Grounded in HelloFresh FY2025 investor data and industry benchmarks.
"""

import streamlit as st
import numpy as np

import benchmarks as B
from model import simulate_with_and_without_intervention
from recommendations import generate_recommendations, payback_label
from charts import retention_curve, ltv_waterfall, revenue_waterfall_bar, sensitivity_heatmap

st.set_page_config(
    page_title="Cohort Retention Simulator | HelloFresh",
    page_icon="📊",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .provenance-disclosed {
        background:#166534; color:#BBF7D0; padding:2px 6px;
        border-radius:4px; font-size:0.72rem; font-weight:600;
    }
    .provenance-estimated {
        background:#1E3A5F; color:#BAE6FD; padding:2px 6px;
        border-radius:4px; font-size:0.72rem; font-weight:600;
    }
    .provenance-modelled {
        background:#4A1D96; color:#DDD6FE; padding:2px 6px;
        border-radius:4px; font-size:0.72rem; font-weight:600;
    }
    .metric-card {
        background:#1C1C2E; border-radius:8px; padding:16px;
        border-left:3px solid #6CC04A;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BADGE = {
    "DISCLOSED": '<span class="provenance-disclosed">DISCLOSED</span>',
    "ESTIMATED": '<span class="provenance-estimated">ESTIMATED</span>',
    "MODELLED": '<span class="provenance-modelled">MODELLED</span>',
    "DISCLOSED/MODELLED": '<span class="provenance-modelled">DISCLOSED/MODELLED</span>',
}


def badge(prov: str) -> str:
    return BADGE.get(prov, prov)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("Cohort Retention Simulator")
st.markdown(
    "**Target: HelloFresh (HFSG)** · Models the LTV impact of retention interventions "
    "for subscription businesses. All inputs grounded in FY2025 investor disclosures and "
    "published industry benchmarks."
)
st.markdown(
    "> **The Refresh context:** HelloFresh launched *The Refresh* in summer 2025 — "
    "the largest product investment in company history. Net revenue per conversion after "
    "**20 weeks is +21%** vs H2 2023. This tool models that same window. "
    "FY2026 guidance: –3% to –6% revenue. The problem is live."
)
st.divider()

# ---------------------------------------------------------------------------
# Sidebar — inputs
# ---------------------------------------------------------------------------
st.sidebar.header("Model Inputs")
st.sidebar.caption("Adjust parameters to explore different scenarios.")

with st.sidebar.expander("Cohort & Acquisition", expanded=True):
    cohort_size = st.number_input(
        f"Cohort Size {badge('MODELLED')}",
        min_value=100, max_value=10_000, value=B.COHORT_SIZE["value"], step=100,
        help=B.COHORT_SIZE["source"],
    )
    cac = st.slider(
        f"CAC per Subscriber (€) — {badge('DISCLOSED/MODELLED')}",
        min_value=int(B.CAC["range"][0]),
        max_value=int(B.CAC["range"][1]),
        value=int(B.CAC["value"]),
        help=B.CAC["source"],
    )

with st.sidebar.expander("Churn Rates", expanded=True):
    weekly_churn_base = st.slider(
        f"Weekly Churn, Weeks 1–8 (%) — {badge('ESTIMATED')}",
        min_value=int(B.WEEKLY_CHURN_BASE["range"][0] * 100),
        max_value=int(B.WEEKLY_CHURN_BASE["range"][1] * 100),
        value=int(B.WEEKLY_CHURN_BASE["value"] * 100),
        help=B.WEEKLY_CHURN_BASE["source"],
    ) / 100

    weekly_churn_stable = st.slider(
        f"Weekly Churn, Weeks 9+ (%) — {badge('ESTIMATED')}",
        min_value=int(B.WEEKLY_CHURN_STABLE["range"][0] * 100),
        max_value=int(B.WEEKLY_CHURN_STABLE["range"][1] * 100),
        value=int(B.WEEKLY_CHURN_STABLE["value"] * 100),
        help=B.WEEKLY_CHURN_STABLE["source"],
    ) / 100

    pause_rate = st.slider(
        f"Pause Rate (%) — {badge('ESTIMATED')}",
        min_value=10, max_value=30,
        value=int(B.PAUSE_RATE["value"] * 100),
        help=B.PAUSE_RATE["source"],
    ) / 100

    winback_rate = st.slider(
        f"Winback Rate (%) — {badge('ESTIMATED')}",
        min_value=20, max_value=50,
        value=int(B.WINBACK_RATE["value"] * 100),
        help=B.WINBACK_RATE["source"],
    ) / 100

with st.sidebar.expander("Revenue & Margin", expanded=True):
    revenue_per_week = st.slider(
        f"Revenue per Week per Sub (€) — {badge('DISCLOSED')}",
        min_value=int(B.REVENUE_PER_WEEK["range"][0]),
        max_value=int(B.REVENUE_PER_WEEK["range"][1]),
        value=int(B.REVENUE_PER_WEEK["value"]),
        help=B.REVENUE_PER_WEEK["source"],
    )

    gross_margin_pct = st.slider(
        f"Gross Margin (%) — {badge('DISCLOSED')}",
        min_value=int(B.GROSS_MARGIN_PCT["range"][0] * 100),
        max_value=int(B.GROSS_MARGIN_PCT["range"][1] * 100),
        value=int(B.GROSS_MARGIN_PCT["value"] * 100),
        help=B.GROSS_MARGIN_PCT["source"],
    ) / 100

with st.sidebar.expander("Retention Horizon", expanded=True):
    retention_horizon = st.select_slider(
        "Simulation Window (weeks)",
        options=B.RETENTION_HORIZON_OPTIONS,
        value=B.RETENTION_HORIZON_DEFAULT,
        help=B.RETENTION_HORIZON_NOTE,
    )

with st.sidebar.expander("Retention Intervention", expanded=True):
    apply_intervention = st.toggle("Apply Retention Intervention", value=True)

    intervention_cost = st.slider(
        f"Intervention Cost per Sub (€) — {badge('MODELLED')}",
        min_value=0, max_value=30,
        value=int(B.INTERVENTION_COST["value"]),
        help=B.INTERVENTION_COST["source"],
        disabled=not apply_intervention,
    )

    intervention_uplift = st.slider(
        f"Churn Uplift from Intervention (pp) — {badge('MODELLED')}",
        min_value=0, max_value=10,
        value=int(B.INTERVENTION_UPLIFT_PP["value"] * 100),
        help=B.INTERVENTION_UPLIFT_PP["source"],
        disabled=not apply_intervention,
    ) / 100

# ---------------------------------------------------------------------------
# Run simulation
# ---------------------------------------------------------------------------
baseline, intervention_result = simulate_with_and_without_intervention(
    cohort_size=cohort_size,
    weekly_churn_base=weekly_churn_base,
    weekly_churn_stable=weekly_churn_stable,
    revenue_per_week=float(revenue_per_week),
    gross_margin_pct=gross_margin_pct,
    cac=float(cac),
    retention_horizon=retention_horizon,
    pause_rate=pause_rate,
    winback_rate=winback_rate,
    intervention_cost=float(intervention_cost),
    intervention_uplift=intervention_uplift,
)

active_result = intervention_result if apply_intervention else baseline

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Net LTV / Subscriber",
        f"€{active_result['net_ltv'][-1]:.2f}",
        delta=f"€{intervention_result['ltv_delta']:.2f} vs baseline"
        if apply_intervention and intervention_result["ltv_delta"] != 0 else None,
    )

with col2:
    st.metric(
        "CAC Payback",
        payback_label(active_result["payback_week"], retention_horizon),
        delta=f"{baseline['payback_week'] - intervention_result['payback_week']} wks earlier"
        if (
            apply_intervention
            and baseline["payback_week"]
            and intervention_result["payback_week"]
            and baseline["payback_week"] > intervention_result["payback_week"]
        ) else None,
    )

with col3:
    retained_end = active_result["retained"][-1]
    st.metric(
        f"Active at Week {retention_horizon}",
        f"{retained_end / cohort_size * 100:.1f}%",
        delta=f"+{(intervention_result['retained'][-1] - baseline['retained'][-1]) / cohort_size * 100:.1f}pp"
        if apply_intervention else None,
    )

with col4:
    roi = intervention_result.get("net_intervention_roi")
    st.metric(
        "Intervention ROI",
        f"{roi:.1%}" if (apply_intervention and roi is not None) else "—",
        help="(LTV gain × cohort − intervention spend) / intervention spend",
    )

with col5:
    ltv_delta_total = intervention_result["ltv_delta"] * cohort_size
    st.metric(
        "Total LTV Uplift (cohort)",
        f"€{ltv_delta_total:,.0f}" if apply_intervention else "—",
    )

st.divider()

# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
tab_retention, tab_ltv, tab_waterfall, tab_sensitivity = st.tabs(
    ["Retention Curve", "Net LTV", "Gross Profit Breakdown", "Sensitivity Analysis"]
)

with tab_retention:
    fig = retention_curve(
        baseline,
        intervention_result if apply_intervention else None,
        cohort_size,
        retention_horizon,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        f"Baseline churn: {weekly_churn_base*100:.0f}% / week (weeks 1–8), "
        f"{weekly_churn_stable*100:.0f}% / week (weeks 9+). "
        "Dashed line shows intervention scenario."
    )

with tab_ltv:
    fig = ltv_waterfall(
        baseline,
        intervention_result if apply_intervention else None,
        retention_horizon,
        float(cac),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Net LTV = cumulative gross profit − CAC. "
        "The 20-week output is structurally identical to HelloFresh's disclosed metric: "
        "net revenue per conversion after 20 weeks."
    )

with tab_waterfall:
    fig = revenue_waterfall_bar(
        baseline,
        intervention_result if apply_intervention else None,
        cohort_size,
    )
    st.plotly_chart(fig, use_container_width=True)

with tab_sensitivity:
    st.markdown("##### LTV Delta across Churn Rate × Intervention Uplift combinations")
    churn_range = [c / 100 for c in range(8, 19, 2)]
    uplift_range = [u / 100 for u in range(0, 11, 2)]

    grid = []
    for c in churn_range:
        row = []
        for u in uplift_range:
            _, iv = simulate_with_and_without_intervention(
                cohort_size=cohort_size,
                weekly_churn_base=c,
                weekly_churn_stable=weekly_churn_stable,
                revenue_per_week=float(revenue_per_week),
                gross_margin_pct=gross_margin_pct,
                cac=float(cac),
                retention_horizon=retention_horizon,
                pause_rate=pause_rate,
                winback_rate=winback_rate,
                intervention_cost=float(intervention_cost),
                intervention_uplift=u,
            )
            row.append(round(iv["ltv_delta"], 2))
        grid.append(row)

    fig = sensitivity_heatmap(churn_range, uplift_range, grid)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Darker green = higher LTV delta. Use this to understand which churn scenarios "
        "make intervention most valuable."
    )

# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Growth Analysis")

recs = generate_recommendations(
    baseline=baseline,
    intervention=intervention_result,
    retention_horizon=retention_horizon,
    revenue_per_week=float(revenue_per_week),
    cohort_size=cohort_size,
    intervention_cost=float(intervention_cost),
    intervention_uplift=intervention_uplift,
)

for i, rec in enumerate(recs, 1):
    st.markdown(f"**{i}.** {rec}")

# ---------------------------------------------------------------------------
# Data provenance table
# ---------------------------------------------------------------------------
st.divider()
with st.expander("Data Provenance — All Inputs"):
    st.markdown(
        "Every input is labelled with its source. "
        "**DISCLOSED** = HelloFresh investor report. "
        "**ESTIMATED** = published industry benchmark. "
        "**MODELLED** = derived calculation."
    )
    prov_data = {
        "Variable": [
            "cohort_size", "weekly_churn_base", "weekly_churn_stable",
            "revenue_per_week", "gross_margin_pct", "cac",
            "pause_rate", "winback_rate", "intervention_cost", "intervention_uplift",
        ],
        "Value": [
            cohort_size, f"{weekly_churn_base*100:.0f}%", f"{weekly_churn_stable*100:.0f}%",
            f"€{revenue_per_week}", f"{gross_margin_pct*100:.0f}%", f"€{cac}",
            f"{pause_rate*100:.0f}%", f"{winback_rate*100:.0f}%",
            f"€{intervention_cost}", f"{intervention_uplift*100:.0f}pp",
        ],
        "Provenance": [
            B.COHORT_SIZE["provenance"], B.WEEKLY_CHURN_BASE["provenance"],
            B.WEEKLY_CHURN_STABLE["provenance"], B.REVENUE_PER_WEEK["provenance"],
            B.GROSS_MARGIN_PCT["provenance"], B.CAC["provenance"],
            B.PAUSE_RATE["provenance"], B.WINBACK_RATE["provenance"],
            B.INTERVENTION_COST["provenance"], B.INTERVENTION_UPLIFT_PP["provenance"],
        ],
        "Source": [
            B.COHORT_SIZE["source"], B.WEEKLY_CHURN_BASE["source"],
            B.WEEKLY_CHURN_STABLE["source"], B.REVENUE_PER_WEEK["source"],
            B.GROSS_MARGIN_PCT["source"], B.CAC["source"],
            B.PAUSE_RATE["source"], B.WINBACK_RATE["source"],
            B.INTERVENTION_COST["source"], B.INTERVENTION_UPLIFT_PP["source"],
        ],
    }
    st.dataframe(prov_data, use_container_width=True)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "Dhruv Kumar · Berlin 2026 · "
    "[GitHub](https://github.com/11fawkes) · "
    "[LinkedIn](https://linkedin.com/in/dhruv-kumar-a54a2916b) · "
    "[Portfolio](https://11fawkes.github.io/Portfolio)"
)
