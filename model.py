"""
Core cohort simulation engine.

simulate_cohort() models weekly subscriber retention, gross profit, and LTV
for a single acquisition cohort, with and without a retention intervention.
The 20-week output is structurally identical to HelloFresh's disclosed metric:
net revenue per conversion after 20 weeks.
"""

import numpy as np
from benchmarks import (
    COHORT_SIZE,
    WEEKLY_CHURN_BASE,
    WEEKLY_CHURN_STABLE,
    REVENUE_PER_WEEK,
    GROSS_MARGIN_PCT,
    CAC,
    PAUSE_RATE,
    WINBACK_RATE,
    INTERVENTION_COST,
    INTERVENTION_UPLIFT_PP,
    RETENTION_HORIZON_DEFAULT,
)


def simulate_cohort(
    cohort_size: int = COHORT_SIZE["value"],
    weekly_churn_base: float = WEEKLY_CHURN_BASE["value"],
    weekly_churn_stable: float = WEEKLY_CHURN_STABLE["value"],
    revenue_per_week: float = REVENUE_PER_WEEK["value"],
    gross_margin_pct: float = GROSS_MARGIN_PCT["value"],
    cac: float = CAC["value"],
    retention_horizon: int = RETENTION_HORIZON_DEFAULT,
    pause_rate: float = PAUSE_RATE["value"],
    winback_rate: float = WINBACK_RATE["value"],
    intervention_cost: float = INTERVENTION_COST["value"],
    intervention_uplift: float = INTERVENTION_UPLIFT_PP["value"],
    apply_intervention: bool = False,
) -> dict:
    """
    Simulate weekly cohort retention and return per-subscriber economics.

    Parameters
    ----------
    cohort_size            : starting subscriber count
    weekly_churn_base      : weekly churn rate, weeks 1–8
    weekly_churn_stable    : weekly churn rate, weeks 9+
    revenue_per_week       : average order value per active subscriber per week
    gross_margin_pct       : gross margin as a decimal
    cac                    : customer acquisition cost per subscriber
    retention_horizon      : simulation window in weeks (10, 20, or 52)
    pause_rate             : fraction of churned subscribers who pause (not cancel)
    winback_rate           : fraction of paused subscribers who reactivate
    intervention_cost      : cost to execute one retention action per at-risk sub
    intervention_uplift    : churn rate reduction (pp) from the intervention
    apply_intervention     : if True, reduces churn by intervention_uplift from week 1

    Returns
    -------
    dict with keys:
      weeks              : list of week numbers [1 … retention_horizon]
      retained           : subscribers still active each week
      gross_profit       : cumulative gross profit per subscriber
      net_ltv            : cumulative net LTV per subscriber (gross profit – CAC)
      payback_week       : first week where cumulative gross profit ≥ CAC
      ltv_delta          : difference in net_ltv between intervention and baseline
                           (0.0 when apply_intervention=False)
      total_gross_profit : absolute cumulative gross profit for the whole cohort
      intervention_spend : total cost of intervention (0 if not applied)
      net_intervention_roi: (ltv_delta * cohort_size - intervention_spend) / intervention_spend
                            None if intervention_spend == 0
    """
    weeks = list(range(1, retention_horizon + 1))
    retained = np.zeros(retention_horizon)
    gross_profit_weekly = np.zeros(retention_horizon)

    active = float(cohort_size)
    paused_pool = 0.0

    churn_adjustment = intervention_uplift if apply_intervention else 0.0

    for i, week in enumerate(weeks):
        churn_rate_raw = weekly_churn_base if week <= 8 else weekly_churn_stable
        churn_rate = max(0.0, churn_rate_raw - churn_adjustment)

        # Winback from paused pool
        winbacks = paused_pool * winback_rate
        active += winbacks
        paused_pool -= winbacks

        # Revenue this week
        gross_profit_weekly[i] = active * revenue_per_week * gross_margin_pct

        retained[i] = active

        # Churners split into paused vs cancelled
        churners = active * churn_rate
        paused_pool += churners * pause_rate
        active -= churners

    cumulative_gp = np.cumsum(gross_profit_weekly) / cohort_size  # per subscriber
    net_ltv = cumulative_gp - cac

    # Payback week: first week where cumulative gross profit covers CAC
    payback_week = None
    for i, gp in enumerate(cumulative_gp):
        if gp >= cac:
            payback_week = weeks[i]
            break

    # Intervention economics
    at_risk_subscribers = cohort_size * weekly_churn_base  # simplified: first-week risk pool
    intervention_spend = (at_risk_subscribers * intervention_cost) if apply_intervention else 0.0

    return {
        "weeks": weeks,
        "retained": retained.tolist(),
        "gross_profit": cumulative_gp.tolist(),
        "net_ltv": net_ltv.tolist(),
        "payback_week": payback_week,
        "ltv_delta": 0.0,
        "total_gross_profit": float(np.sum(gross_profit_weekly)),
        "intervention_spend": intervention_spend,
        "net_intervention_roi": None,
    }


def simulate_with_and_without_intervention(
    cohort_size: int = COHORT_SIZE["value"],
    weekly_churn_base: float = WEEKLY_CHURN_BASE["value"],
    weekly_churn_stable: float = WEEKLY_CHURN_STABLE["value"],
    revenue_per_week: float = REVENUE_PER_WEEK["value"],
    gross_margin_pct: float = GROSS_MARGIN_PCT["value"],
    cac: float = CAC["value"],
    retention_horizon: int = RETENTION_HORIZON_DEFAULT,
    pause_rate: float = PAUSE_RATE["value"],
    winback_rate: float = WINBACK_RATE["value"],
    intervention_cost: float = INTERVENTION_COST["value"],
    intervention_uplift: float = INTERVENTION_UPLIFT_PP["value"],
) -> tuple[dict, dict]:
    """
    Run both baseline and intervention simulations and populate ltv_delta.
    Returns (baseline_result, intervention_result).
    """
    kwargs = dict(
        cohort_size=cohort_size,
        weekly_churn_base=weekly_churn_base,
        weekly_churn_stable=weekly_churn_stable,
        revenue_per_week=revenue_per_week,
        gross_margin_pct=gross_margin_pct,
        cac=cac,
        retention_horizon=retention_horizon,
        pause_rate=pause_rate,
        winback_rate=winback_rate,
        intervention_cost=intervention_cost,
        intervention_uplift=intervention_uplift,
    )
    baseline = simulate_cohort(**kwargs, apply_intervention=False)
    with_int = simulate_cohort(**kwargs, apply_intervention=True)

    # LTV delta at the end of the horizon
    ltv_delta = with_int["net_ltv"][-1] - baseline["net_ltv"][-1]
    with_int["ltv_delta"] = ltv_delta

    # ROI on intervention
    if with_int["intervention_spend"] > 0:
        total_gain = ltv_delta * cohort_size
        with_int["net_intervention_roi"] = (
            total_gain - with_int["intervention_spend"]
        ) / with_int["intervention_spend"]

    return baseline, with_int
