"""
Business-language recommendation engine for the Cohort Retention Simulator.
Produces plain-English insights a growth analyst would write for a stakeholder.
"""

from __future__ import annotations


def generate_recommendations(
    baseline: dict,
    intervention: dict,
    retention_horizon: int,
    revenue_per_week: float,
    cohort_size: int,
    intervention_cost: float,
    intervention_uplift: float,
) -> list[str]:
    """
    Return a list of stakeholder-grade recommendation strings.

    Parameters
    ----------
    baseline          : result dict from simulate_cohort(apply_intervention=False)
    intervention      : result dict from simulate_cohort(apply_intervention=True)
    retention_horizon : weeks simulated
    revenue_per_week  : €/week per active subscriber
    cohort_size       : starting cohort size
    intervention_cost : € cost per at-risk subscriber actioned
    intervention_uplift : churn rate reduction in pp
    """
    recs = []

    base_ltv = baseline["net_ltv"][-1]
    int_ltv = intervention["net_ltv"][-1]
    ltv_delta = intervention["ltv_delta"]
    payback = baseline["payback_week"]
    int_payback = intervention["payback_week"]
    retained_pct_end = (
        baseline["retained"][-1] / cohort_size * 100
        if cohort_size > 0
        else 0
    )
    int_retained_pct_end = (
        intervention["retained"][-1] / cohort_size * 100
        if cohort_size > 0
        else 0
    )

    # ---- Payback assessment ------------------------------------------------
    if payback is None:
        recs.append(
            f"At current churn rates, this cohort does NOT recover its CAC within "
            f"{retention_horizon} weeks. Early-cohort retention is the critical lever — "
            f"even a 1–2pp reduction in weeks 1–8 churn materially changes unit economics."
        )
    else:
        recs.append(
            f"Baseline CAC payback: week {payback}. "
            f"Each week of earlier payback compounds across every cohort HelloFresh acquires — "
            f"at ~500K new subscribers per quarter, accelerating payback by 2 weeks would "
            f"meaningfully improve cash conversion."
        )

    # ---- Retention at end of horizon ---------------------------------------
    recs.append(
        f"After {retention_horizon} weeks, {retained_pct_end:.1f}% of this cohort remains active "
        f"(baseline). HelloFresh's disclosed target metric: net revenue per conversion after "
        f"20 weeks, now +21% vs H2 2023 following The Refresh. "
        f"This tool models the same window."
    )

    # ---- Intervention impact -----------------------------------------------
    if intervention_uplift > 0 and intervention_cost >= 0:
        if ltv_delta > 0:
            total_gain_eur = ltv_delta * cohort_size
            roi = intervention["net_intervention_roi"]
            roi_str = f"{roi:.1%}" if roi is not None else "n/a"

            recs.append(
                f"A {intervention_uplift * 100:.0f}pp reduction in early-cohort churn "
                f"(intervention cost: €{intervention_cost:.0f}/subscriber) adds "
                f"€{ltv_delta:.2f} net LTV per subscriber over {retention_horizon} weeks. "
                f"Across a cohort of {cohort_size:,}, that is €{total_gain_eur:,.0f} in "
                f"incremental gross profit. Estimated intervention ROI: {roi_str}."
            )

            if int_payback and payback and int_payback < payback:
                weeks_saved = payback - int_payback
                recs.append(
                    f"With the intervention applied, CAC payback accelerates to week "
                    f"{int_payback} — {weeks_saved} week(s) earlier than baseline."
                )
        else:
            recs.append(
                f"At the selected intervention cost (€{intervention_cost:.0f}/subscriber), "
                f"the intervention does not generate positive ROI over {retention_horizon} weeks. "
                f"Consider reducing intervention cost or targeting only the highest-risk segment."
            )

    # ---- End-of-horizon retention gap -------------------------------------
    if intervention_uplift > 0:
        delta_retained = int_retained_pct_end - retained_pct_end
        recs.append(
            f"Intervention lifts end-of-horizon active subscribers from "
            f"{retained_pct_end:.1f}% to {int_retained_pct_end:.1f}% of original cohort "
            f"(+{delta_retained:.1f}pp). At HelloFresh's scale, each retained subscriber "
            f"continues generating ~€{revenue_per_week:.0f}/week in order value."
        )

    # ---- FY2026 context ----------------------------------------------------
    recs.append(
        "FY2026 guidance: –3% to –6% revenue. Churn remains HelloFresh's central investor "
        "concern. The Refresh is improving early-retention metrics but has not resolved the "
        "structural active-customer decline. Retention investment remains commercially justified."
    )

    return recs


def payback_label(payback_week: int | None, horizon: int) -> str:
    if payback_week is None:
        return f"No payback within {horizon}wks"
    return f"Week {payback_week}"
