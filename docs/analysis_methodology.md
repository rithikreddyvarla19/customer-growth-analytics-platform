# Analysis Methodology

## 1. Business Problem Framing
The analysis is designed for a hybrid subscription + ecommerce business that must balance customer acquisition, conversion quality, retention, churn risk, and revenue growth.

## 2. Data Construction
Synthetic but realistic multi-domain datasets were generated for:
- Customers and profile dimensions
- Subscription lifecycle
- Ecommerce transactions
- Marketing campaigns
- Web/app events
- Support interactions
- Churn risk indicators

Purposeful data quality issues (duplicates, missing values, mixed null patterns) were injected to reflect real analyst workflows.

## 3. Cleaning and Validation
Cleaning logic includes:
- Type standardization
- Date parsing
- Deduplication by natural primary keys
- Missing value treatment with business-aware defaults
- Foreign key checks against customer dimension
- Nonzero row validations

A `data_quality_report.csv` is produced to document checks and outcomes.

## 4. Analytical Modeling Approach
- SQL layer for KPI-grade transformations, CTE-heavy logic, window functions, ranking, cohort/retention logic, funnel analysis, campaign economics, and segmentation.
- Python layer for exploratory and explanatory analytics, visual storytelling, risk banding, cohort heatmaps, campaign ROI diagnostics, and hypothesis-style testing.

## 5. KPI Framework
KPIs are defined to connect functional teams:
- Growth KPIs (revenue, active customers, conversion)
- Subscription KPIs (MRR proxy, churn)
- Commerce KPIs (AOV, repeat purchase)
- Marketing KPIs (ROI proxy, CAC proxy)
- Customer health KPIs (risk concentration, support burden)

## 6. Insight Generation and Decision Orientation
Findings are translated into practical recommendations:
- Which segments/channels to prioritize
- Where churn mitigation should focus
- How to rebalance campaign budgets
- What retention lifecycle stages need intervention

## 7. Dashboard Layer
Dashboard-ready extracts are generated for BI tools (Power BI/Tableau) with clear stakeholder-specific views for executive, retention, marketing, and segmentation use cases.
