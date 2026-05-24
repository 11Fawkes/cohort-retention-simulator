"""
Plotly chart builders for the Cohort Retention Simulator.
All functions return plotly.graph_objects.Figure objects ready for st.plotly_chart().
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

HELLOFRESH_GREEN = "#6CC04A"
INTERVENTION_BLUE = "#2563EB"
GRID_COLOR = "#2D2D2D"
BG_COLOR = "#0F1117"
PAPER_COLOR = "#0F1117"
FONT_COLOR = "#FAFAFA"


def _base_layout(title: str) -> dict:
    return dict(
        title=dict(text=title, font=dict(color=FONT_COLOR, size=16)),
        paper_bgcolor=PAPER_COLOR,
        plot_bgcolor=BG_COLOR,
        font=dict(color=FONT_COLOR, size=12),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=50, r=30, t=60, b=50),
    )


def retention_curve(
    baseline: dict,
    intervention: dict | None,
    cohort_size: int,
    retention_horizon: int,
) -> go.Figure:
    """Line chart: % of cohort retained each week, baseline vs intervention."""
    fig = go.Figure()

    base_pct = [r / cohort_size * 100 for r in baseline["retained"]]
    fig.add_trace(
        go.Scatter(
            x=baseline["weeks"],
            y=base_pct,
            name="Baseline",
            line=dict(color=HELLOFRESH_GREEN, width=2.5),
            hovertemplate="Week %{x}<br>Retained: %{y:.1f}%<extra>Baseline</extra>",
        )
    )

    if intervention and any(r > 0 for r in intervention["retained"]):
        int_pct = [r / cohort_size * 100 for r in intervention["retained"]]
        fig.add_trace(
            go.Scatter(
                x=intervention["weeks"],
                y=int_pct,
                name="With Intervention",
                line=dict(color=INTERVENTION_BLUE, width=2.5, dash="dash"),
                hovertemplate="Week %{x}<br>Retained: %{y:.1f}%<extra>Intervention</extra>",
            )
        )

    # HelloFresh 20-week reference line
    if retention_horizon >= 20:
        fig.add_vline(
            x=20,
            line_dash="dot",
            line_color="#F59E0B",
            annotation_text="HelloFresh 20-wk metric",
            annotation_position="top right",
            annotation_font_color="#F59E0B",
        )

    layout = _base_layout(f"Cohort Retention over {retention_horizon} Weeks")
    layout["yaxis"]["title"] = "% of Cohort Active"
    layout["xaxis"]["title"] = "Week"
    fig.update_layout(**layout)
    return fig


def ltv_waterfall(
    baseline: dict,
    intervention: dict | None,
    retention_horizon: int,
    cac: float,
) -> go.Figure:
    """Line chart: cumulative net LTV per subscriber over time."""
    fig = go.Figure()

    fig.add_hline(y=0, line_dash="solid", line_color="#6B7280", line_width=1)
    fig.add_hline(
        y=-cac,
        line_dash="dot",
        line_color="#EF4444",
        annotation_text=f"CAC = €{cac:.0f}",
        annotation_position="right",
        annotation_font_color="#EF4444",
    )

    fig.add_trace(
        go.Scatter(
            x=baseline["weeks"],
            y=baseline["net_ltv"],
            name="Baseline Net LTV",
            line=dict(color=HELLOFRESH_GREEN, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(108,192,74,0.08)",
            hovertemplate="Week %{x}<br>Net LTV: €%{y:.2f}<extra>Baseline</extra>",
        )
    )

    if intervention and intervention.get("ltv_delta", 0) != 0:
        fig.add_trace(
            go.Scatter(
                x=intervention["weeks"],
                y=intervention["net_ltv"],
                name="With Intervention",
                line=dict(color=INTERVENTION_BLUE, width=2.5, dash="dash"),
                hovertemplate="Week %{x}<br>Net LTV: €%{y:.2f}<extra>Intervention</extra>",
            )
        )

    layout = _base_layout(f"Cumulative Net LTV per Subscriber ({retention_horizon}-Week Window)")
    layout["yaxis"]["title"] = "Net LTV per Subscriber (€)"
    layout["xaxis"]["title"] = "Week"
    fig.update_layout(**layout)
    return fig


def revenue_waterfall_bar(
    baseline: dict,
    intervention: dict | None,
    cohort_size: int,
) -> go.Figure:
    """
    Bar chart comparing total gross profit: baseline vs intervention.
    Includes the cost of the intervention as a negative bar.
    """
    categories = ["Baseline GP"]
    values = [baseline["total_gross_profit"]]
    colors = [HELLOFRESH_GREEN]

    if intervention and intervention.get("ltv_delta", 0) != 0:
        categories += ["Intervention GP", "Intervention Cost", "Net Gain"]
        values += [
            intervention["total_gross_profit"],
            -intervention["intervention_spend"],
            intervention["total_gross_profit"] - intervention["intervention_spend"]
            - baseline["total_gross_profit"],
        ]
        colors += [INTERVENTION_BLUE, "#EF4444", "#F59E0B"]

    fig = go.Figure(
        go.Bar(
            x=categories,
            y=values,
            marker_color=colors,
            text=[f"€{v:,.0f}" for v in values],
            textposition="outside",
            textfont=dict(color=FONT_COLOR),
            hovertemplate="%{x}<br>€%{y:,.0f}<extra></extra>",
        )
    )
    layout = _base_layout("Cohort Gross Profit: Baseline vs Intervention (€)")
    layout["yaxis"]["title"] = "Total Gross Profit (€)"
    fig.update_layout(**layout)
    return fig


def sensitivity_heatmap(
    churn_range: list[float],
    uplift_range: list[float],
    base_results: list[list[float]],
) -> go.Figure:
    """
    Heatmap: LTV delta across a grid of churn base rates × intervention uplifts.
    base_results[i][j] = ltv_delta for churn_range[i], uplift_range[j]
    """
    fig = go.Figure(
        go.Heatmap(
            z=base_results,
            x=[f"{u*100:.0f}pp" for u in uplift_range],
            y=[f"{c*100:.0f}%" for c in churn_range],
            colorscale="RdYlGn",
            hovertemplate="Churn base: %{y}<br>Uplift: %{x}<br>LTV delta: €%{z:.2f}<extra></extra>",
            colorbar=dict(title="LTV Delta (€)", tickfont=dict(color=FONT_COLOR)),
        )
    )
    layout = _base_layout("LTV Delta Sensitivity: Churn Rate × Intervention Uplift")
    layout["xaxis"]["title"] = "Intervention Uplift (pp)"
    layout["yaxis"]["title"] = "Base Weekly Churn Rate"
    fig.update_layout(**layout)
    return fig
