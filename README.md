# Cohort Retention Simulator

Models the LTV impact of retention interventions for subscription businesses, grounded in **HelloFresh FY2025 investor data** and published industry benchmarks.

**Stack:** Python · Streamlit · Plotly · NumPy

---

## What it does

- Simulates weekly cohort retention, gross profit, and net LTV over 10, 20, or 52 weeks
- Models a retention intervention and calculates the LTV delta and ROI
- Mirrors HelloFresh's own disclosed metric: **net revenue per conversion after 20 weeks**
- Every input is labelled **DISCLOSED / ESTIMATED / MODELLED** for interview defensibility
- Sensitivity heatmap across churn rate × intervention uplift combinations

## Business context

HelloFresh (HFSG) lost over 2 million active subscribers between 2021 and 2025. In summer 2025 they launched **The Refresh** — the largest product investment in company history. They disclosed that net revenue per conversion after 20 weeks is now **+21% vs H2 2023**. FY2026 guidance remains –3% to –6% revenue. The problem is live.

## Key default inputs (all sourced)

| Variable | Value | Provenance |
|---|---|---|
| Revenue per week | €49 | DISCLOSED — HelloFresh FY2025 Annual Report |
| Gross margin | 25% | DISCLOSED — FY2025 meal kit AEBITDA |
| CAC | €70 | DISCLOSED/MODELLED — €1.4B spend / ~20M gross customers |
| Weekly churn (weeks 1–8) | 12% | ESTIMATED — Recurly Research 2024 |
| Weekly churn (weeks 9+) | 4% | ESTIMATED — Recurly Research 2024 |
| Retention horizon default | 20 weeks | NEW — matches HelloFresh's disclosed metric window |

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect the repo, set `app.py` as the entry point

---

*Dhruv Kumar · Berlin 2026 · [Portfolio](https://DhruvvKumar98.github.io/Portfolio)*
