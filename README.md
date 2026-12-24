# Zippto Night Owl – Late-Night Grocery Delivery Analytics

**Data Analytics Case Study | Python | SQL | Pandas | SciPy | Streamlit | Plotly**

## Project Overview

Zippto Night Owl is a business analytics project that investigates whether late-night grocery delivery operations are profitable.

The analysis evaluates order performance, customer behaviour, refunds, delivery costs, city-level profitability, and a free-delivery experiment.

The objective is to help management decide whether late-night operations should be expanded, optimized, or restricted.

## Business Objectives

- Measure late-night order volume and revenue contribution.
- Compare night and daytime business performance.
- Evaluate contribution margin and operating costs.
- Identify cities with weak night profitability.
- Analyze refund rates and customer repeat behaviour.
- Evaluate the impact of a free-delivery experiment.
- Provide data-driven recommendations.

## Key Business Findings

Analysis period: 28 September 2026 – 23 November 2026.

| Metric | Result |
|---|---:|
| Delivered orders (all 16 weeks) | 316,981 |
| Delivered orders since launch | 173,726 |
| Night orders since launch | 29,343 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night contribution margin/order | -₹25.62 |
| Day contribution margin/order | ₹94.88 |
| Night repeat customer rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |

### City-Level Night Profitability

| City | Contribution Margin per Night Order |
|---|---:|
| Bengaluru | -₹5.61 |
| Mumbai | -₹13.36 |
| Gurugram | -₹55.24 |
| Hyderabad | -₹56.49 |

All four cities have negative night contribution margins. Hyderabad and Gurugram require priority cost and operational reviews.

## Free-Delivery Experiment

The experiment compared customers assigned to a control group with customers assigned to a free-delivery group.

| Metric | Result |
|---|---:|
| Control assigned users | 20,902 |
| Free-delivery assigned users | 21,098 |
| Control average night orders/user | 0.6501 |
| Free-delivery average night orders/user | 0.7467 |
| Relative lift | 14.85% |
| Welch t-statistic | 6.3914 |
| Statistical significance | p < 0.05 |

The free-delivery group showed a statistically significant increase in average night orders per assigned user.

However, increased order activity does not automatically mean increased profitability. Additional revenue must be compared with delivery subsidies and operating costs.

## Interactive Dashboard

The Streamlit dashboard contains:

1. Executive Overview
2. Night vs Day Analysis
3. City Performance
4. Free Delivery Experiment
5. Business Questions
6. Management Recommendations

## Project Structure

```text
Zippto_Night_Owl/
│
├── 01_data_cleaning.py
├── 02_business_analysis.py
├── 03_experiment_validation.py
├── 04_sql_analysis.py
├── dashboard.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── sql/
│
└── reports/
    ├── business_answers.csv
    ├── CFO_recommendation.md
    ├── city_net_gmv.csv
    ├── city_night_contribution_margin.csv
    ├── experiment_summary.csv
    ├── experiment_validation.csv
    └── sql_results/