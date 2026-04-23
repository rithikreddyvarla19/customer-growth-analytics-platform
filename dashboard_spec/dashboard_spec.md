# Dashboard Specification

## 1) Executive Overview Dashboard
- Target stakeholder: CEO, COO, Head of Growth
- Business questions answered:
  - Are we growing revenue and active customers sustainably?
  - Is churn improving or worsening over time?
  - Which macro KPIs require immediate action?
- KPIs shown:
  - Monthly revenue
  - Monthly active customers
  - New customers
  - Churn rate
  - Average order value
  - MRR proxy
- Core visuals:
  - Revenue trend line
  - Monthly KPI scorecards
  - Active customers vs new customers combo chart
  - Churn trend line
- Filters/slicers:
  - Month range
  - Geography
  - Acquisition channel

## 2) Customer Retention & Churn Dashboard
- Target stakeholder: Lifecycle Marketing Lead, Customer Success Lead
- Business questions answered:
  - Which cohorts are retaining better or worse?
  - Which risk bands are driving churn exposure?
  - How does support burden relate to churn risk?
- KPIs shown:
  - Cohort retention by month
  - High-risk customer share
  - Support ticket burden per customer
  - Average satisfaction score
- Core visuals:
  - Cohort retention heatmap
  - Risk band distribution chart
  - Support burden monthly trend
  - Churn risk by segment table
- Filters/slicers:
  - Cohort month
  - Device type
  - Acquisition channel
  - Country/state

## 3) Marketing & Conversion Performance Dashboard
- Target stakeholder: VP Marketing, Paid Media Manager
- Business questions answered:
  - Which campaigns and channels deliver strongest ROI proxy?
  - Where are funnel drop-offs highest?
  - How efficient is spend by channel and segment?
- KPIs shown:
  - Campaign ROI proxy
  - CAC proxy
  - Click-to-conversion rate
  - Funnel stage conversion rates
- Core visuals:
  - Campaign ranking bar chart by ROI proxy
  - Channel performance matrix (spend vs conversions vs ROI)
  - Funnel conversion waterfall
  - CAC proxy distribution by channel
- Filters/slicers:
  - Campaign
  - Channel
  - Target segment
  - Device type

## 4) Revenue & Customer Segmentation Dashboard
- Target stakeholder: Head of Revenue, Product Growth
- Business questions answered:
  - Which customer segments drive most revenue?
  - Which segments are at risk despite high value?
  - How does revenue mix vary by geography and channel?
- KPIs shown:
  - Segment revenue contribution
  - Segment churn rate
  - Repeat purchase rate
  - Revenue growth by geography/device/channel
- Core visuals:
  - Segment bubble chart (size=customers, x=avg_revenue, y=churn_rate)
  - Revenue by geography/device/channel heatmap
  - Repeat purchase trend by segment
  - Top segment/channel contribution stacked bars
- Filters/slicers:
  - Segment
  - Acquisition channel
  - Country/state
  - Device

## Data Sources for BI
- `outputs/dashboard_ready/dashboard_executive_overview.csv`
- `outputs/dashboard_ready/dashboard_retention_churn.csv`
- `outputs/dashboard_ready/dashboard_marketing_conversion.csv`
- `outputs/dashboard_ready/dashboard_revenue_segmentation.csv`
- `outputs/customer_growth_analytics_outputs.xlsx`
