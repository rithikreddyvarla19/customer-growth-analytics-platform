# Customer Growth Analytics Platform

## Project Overview
This repository builds customer-growth measures for a synthetic subscription and ecommerce business. It cleans source tables, validates relationships, calculates KPIs, and exports dashboard inputs.

## Constraints and trade-offs

- SQLite and Pandas keep local execution simple but are not intended for concurrent or out-of-memory workloads.
- Generated CSV and workbook outputs are reproducible artifacts, not source-of-truth data.
- KPI definitions are examples and require agreement with finance and growth stakeholders before operational use.

## Business Problem
How can a growth organization improve customer acquisition efficiency, conversion quality, retention, churn prevention, and revenue growth while balancing campaign spend and support burden?

## Tools Used
- SQL (SQLite)
- Python (Pandas, NumPy, SciPy)
- Jupyter Notebook
- Matplotlib / Seaborn visualization
- CSV and Excel stakeholder outputs
- Git and GitHub-ready workflow

## Architecture / Workflow
1. Generate realistic synthetic raw data across customers, subscriptions, orders, campaigns, engagement, support, and churn signals.
2. Clean, standardize, deduplicate, and validate into processed analysis tables.
3. Load processed tables into SQLite analysis database.
4. Run SQL analytics for KPIs, cohorts, retention, segmentation, campaign performance, and funnel diagnostics.
5. Run Python analytics for deeper exploration, visualizations, uplift-style testing, and trend interpretation.
6. Export dashboard-ready extracts and Excel package for BI and stakeholder consumption.
7. Validate pipeline artifacts with lightweight tests.

## How to Run
```bash
python -m pip install -r requirements.txt
python scripts/run_pipeline.py
pytest tests
```

## Key Results Snapshot
- Total customers: **6,000**
- Active subscribers: **3,282**
- Subscription churn rate: **24.03%**
- MRR proxy: **$123,158**
- Average order value: **$72.41**
- Repeat purchase rate: **89.05%**
- Campaign ROI proxy: **4.81x**
- High-risk churn share: **21.88%**
- Mean month-3 retention: **13.9%**

## Generated Outputs
- Processed tables: `data/processed/*.csv`
- SQLite analysis DB: `data/processed/customer_growth_analytics.db`
- SQL outputs: `outputs/sql/*.csv`
- KPI summary: `outputs/kpi_summary.csv`
- Cohort output: `outputs/cohort_analysis_output.csv`
- Churn output: `outputs/churn_analysis_output.csv`
- Campaign output: `outputs/campaign_performance_output.csv`
- Segmentation output: `outputs/segmentation_output.csv`
- Dashboard extracts: `outputs/dashboard_ready/*.csv`
- Excel workbook: `outputs/customer_growth_analytics_outputs.xlsx`
- Visuals: `outputs/figures/*.png`

## Dashboard Layer
See `dashboard_spec/dashboard_spec.md` for four dashboard designs:
- Executive Overview
- Customer Retention & Churn
- Marketing & Conversion Performance
- Revenue & Customer Segmentation

## Documentation
- `docs/data_dictionary.md`
- `docs/analysis_methodology.md`
- `docs/kpi_definitions.md`
- `docs/business_insights.md`

## Why This Project Matters
This project reflects real analyst expectations: cleaning and validating imperfect data, writing production-grade analytical SQL, combining statistics with business judgment, and delivering actionable recommendations in stakeholder-ready formats.
