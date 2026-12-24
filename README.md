# 🌙 Zippto Night Owl – Late-Night Grocery Delivery Analytics

**End-to-End Data Analytics Project | Python | SQL | Pandas | SciPy | Streamlit | Plotly**

<p align="center">
  <a href="https://zippto-night-owl-analytics-project.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Dashboard-Open%20App-brightgreen?style=for-the-badge&logo=streamlit" alt="Live Dashboard">
  </a>
  <a href="https://github.com/AllaDharmaTeja/Zippto_Night_Owl">
    <img src="https://img.shields.io/badge/GitHub-View%20Repository-black?style=for-the-badge&logo=github" alt="GitHub Repository">
  </a>
</p>

## 🔗 Project Links

- **Live Dashboard:** https://zippto-night-owl-analytics-project.streamlit.app/
- **GitHub Repository:** https://github.com/AllaDharmaTeja/Zippto_Night_Owl
- **Business Analysis Results:** [View Business Answers](https://github.com/AllaDharmaTeja/Zippto_Night_Owl/blob/main/reports/business_answers.csv)
- **SQL Business Queries:** [View SQL Queries](https://github.com/AllaDharmaTeja/Zippto_Night_Owl/blob/main/sql/business_questions.sql)
- **CFO Recommendation Report:** [View CFO Report](https://github.com/AllaDharmaTeja/Zippto_Night_Owl/blob/main/reports/CFO_recommendation.md)

## 1. Project Overview

Zippto Night Owl is an end-to-end business analytics case study that investigates whether late-night grocery delivery operations are financially sustainable.

The project analyzes order transactions, customer behaviour, delivery performance, refunds, operating costs, city-level profitability, and a free-delivery experiment.

**Main Business Question:** Are late-night grocery orders generating profit, or are they increasing operational losses?

The objective is to help management make data-driven decisions about whether late-night operations should be expanded, optimized, or restricted.

## 2. Business Objectives

- Measure late-night order volume and revenue contribution.
- Compare night and daytime business performance.
- Calculate contribution margin and evaluate operating costs.
- Identify cities with weak late-night profitability.
- Analyze refund rates and repeat customer behaviour.
- Evaluate the impact of a free-delivery experiment.
- Provide actionable business recommendations.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and transformation |
| SQL | Business queries and analytical validation |
| SciPy | Statistical experiment validation |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualizations |
| Git & GitHub | Version control and project hosting |

## 4. Project Workflow

1. **Data Cleaning:** Process raw datasets, handle duplicates, and prepare analysis-ready data.
2. **Business Analysis:** Calculate KPIs, compare night and day performance, and analyze city-level profitability using Python.
3. **Experiment Validation:** Evaluate the free-delivery experiment and test statistical significance.
4. **SQL Analysis:** Execute 12 business questions using SQL and save query results.
5. **Dashboard Development:** Build an interactive Streamlit dashboard with Plotly visualizations.
6. **Business Recommendations:** Convert analytical findings into actionable management recommendations.

## 5. Key Business Findings

**Analysis Period:** 28 September 2026 – 23 November 2026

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

**Key Insight:** All four cities have negative night contribution margins. Hyderabad and Gurugram require priority operational and cost reviews.

## 6. Free-Delivery Experiment

The experiment compares customers assigned to a control group with customers assigned to a free-delivery group.

| Metric | Result |
|---|---:|
| Control assigned users | 20,902 |
| Free-delivery assigned users | 21,098 |
| Control average night orders/user | 0.6501 |
| Free-delivery average night orders/user | 0.7467 |
| Relative lift | 14.85% |
| Welch t-statistic | 6.3914 |
| Statistical significance | p < 0.05 |

**Key Insight:** The free-delivery group recorded a 14.85% increase in average night orders per assigned user, with a statistically significant difference.

However, increased order volume does not automatically mean increased profitability. Delivery subsidies and additional operating costs must also be considered.

## 7. Interactive Dashboard

The project includes six interactive dashboard sections:

1. Executive Overview
2. Night vs Day Analysis
3. City Performance
4. Free Delivery Experiment
5. Business Questions
6. Management Recommendations

**Explore the live application:**
https://zippto-night-owl-analytics-project.streamlit.app/

## 8. Python and SQL Analysis

The project uses both Python and SQL for business analysis.

- Python performs data cleaning, KPI calculations, business analysis, and experiment validation.
- SQL independently answers 12 business questions.
- SQL query results are saved as CSV files.
- Python and SQL outputs are compared to validate analytical consistency.

## 9. Project Structure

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
│   └── business_questions.sql
│
└── reports/
    ├── business_answers.csv
    ├── CFO_recommendation.md
    ├── city_net_gmv.csv
    ├── city_night_contribution_margin.csv
    ├── experiment_summary.csv
    ├── experiment_validation.csv
    └── sql_results/
```

## 10. Run Locally

Clone the repository:

```bash
git clone https://github.com/AllaDharmaTeja/Zippto_Night_Owl.git
cd Zippto_Night_Owl
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

## 11. Business Recommendations

- Avoid expanding late-night operations across all cities without improving unit economics.
- Prioritize cost reviews in Hyderabad and Gurugram.
- Investigate the higher night-time refund rate.
- Review rider scheduling and store operating costs.
- Evaluate free-delivery campaigns using incremental contribution profit, not order growth alone.
- Monitor city-level contribution margins regularly.

## 12. Final Outcome

This project demonstrates an end-to-end data analytics workflow combining:

- Data cleaning and preprocessing
- Python-based business analysis
- SQL querying and validation
- Statistical experiment testing
- Interactive dashboard development
- Business insights and recommendations

The findings highlight the difference between increasing order volume and achieving sustainable profitability.

---

**Developed as a Final-Year Data Science Analytics Project.**

**GitHub:** https://github.com/AllaDharmaTeja

**Live Project:** https://zippto-night-owl-analytics-project.streamlit.app/