
import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# COLOURFUL DARK THEME
# ============================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10152b, #171d3b, #211b45);
    color: #f8fafc;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #191d3d, #29204d);
}
h1 {
    color: #ffffff !important;
    font-size: 42px !important;
    font-weight: 800 !important;
}
h2 { color: #a78bfa !important; font-weight: 750 !important; }
h3 { color: #67e8f9 !important; }
p, label { color: #e2e8f0; }
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #292b59, #303d70);
    border: 1px solid #6366f1;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
}
[data-testid="stMetricLabel"] { color: #c4b5fd !important; }
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800;
}
[data-testid="stDataFrame"] {
    border: 1px solid #6366f1;
    border-radius: 12px;
}
.stDownloadButton button {
    background: linear-gradient(90deg, #7c3aed, #0891b2);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
}
.stDownloadButton button:hover {
    background: linear-gradient(90deg, #9333ea, #06b6d4);
    color: white;
}
hr { border-color: #45416f; }
</style>
""", unsafe_allow_html=True)

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#a78bfa", "#22d3ee", "#fb923c",
    "#4ade80", "#f472b6", "#facc15"
]

# ============================================================
# LOAD REPORTS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(BASE_DIR, "reports")


def load_report(filename):
    path = os.path.join(REPORT_DIR, filename)

    if not os.path.exists(path):
        st.error(f"Required report not found: {filename}")
        st.info("Run python 02_business_analysis.py first.")
        st.stop()

    return pd.read_csv(path)


answers = load_report("business_answers.csv")
city_gmv = load_report("city_net_gmv.csv")
city_cm = load_report("city_night_contribution_margin.csv")
experiment = load_report("experiment_summary.csv")

required_answer_columns = {"question", "answer", "query"}

if not required_answer_columns.issubset(answers.columns):
    st.error(
        "business_answers.csv must contain question, answer and query columns."
    )
    st.stop()

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_answer(keyword):
    result = answers[
        answers["question"].astype(str).str.contains(
            keyword, case=False, regex=False
        )
    ]

    if result.empty:
        return None

    return result.iloc[0]["answer"]


def number_answer(keyword, default=0):
    value = get_answer(keyword)

    if value is None:
        return default

    return float(value)


def format_inr(value):
    """Format numbers using Indian currency grouping."""
    value = float(value)
    sign = "-" if value < 0 else ""
    value = abs(value)

    integer_part, decimal_part = f"{value:.2f}".split(".")

    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]
        groups = []

        while remaining:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        integer_part = ",".join(groups) + "," + last_three

    return f"{sign}₹{integer_part}.{decimal_part}"


def prepare_answer_display(data):
    """Format answers for display without changing source calculations."""
    result = data.copy()

    def format_row(row):
        value = row["answer"]
        question = str(row["question"]).lower()

        if not isinstance(value, (int, float)):
            return str(value)

        if "per assigned user" in question:
            return f"{value:.4f}"

        if any(word in question for word in [
            "gmv", "aov", "contribution margin"
        ]):
            return format_inr(value)

        if any(word in question for word in [
            "share", "rate", "lift", "on-time"
        ]):
            return f"{value:.2f}%"

        return f"{value:,.0f}"

    result["answer"] = result.apply(format_row, axis=1)
    return result


# ============================================================
# HEADER
# ============================================================

st.title("🌙 ZIPPTO NIGHT OWL")

st.markdown(
    "### Late-Night Grocery Delivery | Business Intelligence Dashboard"
)

st.markdown("""
This dashboard evaluates late-night grocery delivery performance,
customer behaviour, contribution margins, refunds and the free-delivery
experiment.
""")

st.divider()

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🌙 Night Owl")
st.sidebar.markdown("**Business Analytics Dashboard**")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigate Dashboard",
    [
        "Executive Overview",
        "Night vs Day Analysis",
        "City Performance",
        "Free Delivery Experiment",
        "Business Questions",
        "Recommendations"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Zippto Night Owl | 2026")

# ============================================================
# PROJECT METRICS
# ============================================================

ALL_DELIVERED = number_answer("Q1 Delivered orders", 316981)

DELIVERED_ORDERS = 173726
NIGHT_ORDERS = 29343

NIGHT_SHARE = number_answer("Q3 Night order share", 16.89)
REPEAT_RATE = number_answer("Q8 Night repeat rate", 85.72)

NIGHT_AOV = number_answer("Q4 Night AOV", 475.08)
DAY_AOV = number_answer("Q4 Day AOV", 575.30)

NIGHT_ON_TIME = number_answer("Q5 Night on-time", 80.31)
DAY_ON_TIME = number_answer("Q5 Day on-time", 66.58)

NIGHT_CM = number_answer("Q6 Night contribution margin", -25.62)
DAY_CM = number_answer("Q6 Day contribution margin", 94.88)

NIGHT_REFUND = number_answer("Q9 Night refund rate", 2.72)
DAY_REFUND = number_answer("Q9 Day refund rate", 1.81)

CONTROL_AVG = number_answer("Q12 Control night orders", 0.6501)
FREE_AVG = number_answer("Q12 Free-delivery night orders", 0.7467)
EXPERIMENT_LIFT = number_answer("Q12 Free-delivery relative lift", 14.85)

# ============================================================
# EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":

    st.header("📊 Executive Overview")

    st.caption(
        "Night Owl launch period: 28 September – 23 November 2026"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Delivered Orders (Since Launch)", f"{DELIVERED_ORDERS:,}")
    col2.metric("Delivered Orders (All 16 Weeks)", f"{ALL_DELIVERED:,.0f}")
    col3.metric("Night Orders", f"{NIGHT_ORDERS:,}")
    col4.metric("Night Order Share", f"{NIGHT_SHARE:.2f}%")

    st.divider()

    st.subheader("🌗 Night vs Day Business Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Night AOV", format_inr(NIGHT_AOV))
    col2.metric("Day AOV", format_inr(DAY_AOV))
    col3.metric("Night Contribution", format_inr(NIGHT_CM))
    col4.metric("Day Contribution", format_inr(DAY_CM))

    st.divider()

    st.subheader("📌 Key Business Findings")

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "**Night orders:** 16.89% of delivered orders "
            "during the launch period."
        )

        st.warning(
            "**Night profitability:** Contribution margin is "
            "negative at ₹25.62 per night order."
        )

    with col2:
        st.success(
            "**Customer retention:** Night repeat rate is 85.72%."
        )

        st.warning(
            "**Refunds:** Night refund rate is 2.72%, higher "
            "than the daytime rate."
        )

# ============================================================
# NIGHT VS DAY ANALYSIS
# ============================================================

elif page == "Night vs Day Analysis":

    st.header("🌗 Night vs Day Analysis")

    st.markdown(
        "Comparison of order value, delivery performance, "
        "contribution margin and refund rates."
    )

    comparison = pd.DataFrame({
        "Period": ["Night", "Day"],
        "Average Order Value": [NIGHT_AOV, DAY_AOV],
        "On-Time Delivery (%)": [NIGHT_ON_TIME, DAY_ON_TIME],
        "Contribution Margin": [NIGHT_CM, DAY_CM],
        "Refund Rate (%)": [NIGHT_REFUND, DAY_REFUND]
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            comparison,
            x="Period",
            y="Average Order Value",
            color="Period",
            title="Average Order Value",
            text_auto=".2f",
            color_discrete_sequence=["#a78bfa", "#22d3ee"]
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")

    with col2:
        fig = px.bar(
            comparison,
            x="Period",
            y="On-Time Delivery (%)",
            color="Period",
            title="On-Time Delivery Performance",
            text_auto=".2f",
            color_discrete_sequence=["#fb923c", "#4ade80"]
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            comparison,
            x="Period",
            y="Contribution Margin",
            color="Period",
            title="Contribution Margin per Order",
            text_auto=".2f",
            color_discrete_sequence=["#f472b6", "#22d3ee"]
        )
        fig.add_hline(y=0, line_dash="dash", line_color="white")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")

    with col2:
        fig = px.bar(
            comparison,
            x="Period",
            y="Refund Rate (%)",
            color="Period",
            title="Refund Rate",
            text_auto=".2f",
            color_discrete_sequence=["#fb923c", "#a78bfa"]
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Detailed Comparison")

    display_comparison = comparison.copy()

    display_comparison["Average Order Value"] = (
        display_comparison["Average Order Value"].map(format_inr)
    )

    display_comparison["Contribution Margin"] = (
        display_comparison["Contribution Margin"].map(format_inr)
    )

    display_comparison["On-Time Delivery (%)"] = (
        display_comparison["On-Time Delivery (%)"].map(
            lambda x: f"{x:.2f}%"
        )
    )

    display_comparison["Refund Rate (%)"] = (
        display_comparison["Refund Rate (%)"].map(
            lambda x: f"{x:.2f}%"
        )
    )

    st.dataframe(display_comparison, width="stretch", hide_index=True)

# ============================================================
# CITY PERFORMANCE
# ============================================================

elif page == "City Performance":

    st.header("🏙️ City Performance Analysis")

    city_colors = {
        "Bengaluru": "#a78bfa",
        "Mumbai": "#22d3ee",
        "Gurugram": "#fb923c",
        "Hyderabad": "#4ade80"
    }

    # CITY FILTER

    st.subheader("Filter City")

    available_cities = sorted(
        city_gmv["city"].dropna().astype(str).unique().tolist()
    )

    selected_city = st.selectbox(
        "Select a City",
        ["All Cities"] + available_cities,
        key="city_performance_filter"
    )

    if selected_city == "All Cities":
        city_gmv_filtered = city_gmv.copy()
        city_cm_filtered = city_cm.copy()
    else:
        city_gmv_filtered = city_gmv[
            city_gmv["city"].astype(str) == selected_city
        ].copy()

        city_cm_filtered = city_cm[
            city_cm["city"].astype(str) == selected_city
        ].copy()

    # --------------------------------------------------------
    # NET GMV BY CITY
    # --------------------------------------------------------

    st.subheader("Net GMV by City")

    if {"city", "net_gmv"}.issubset(city_gmv_filtered.columns):

        city_gmv_display = city_gmv_filtered.sort_values(
            "net_gmv", ascending=False
        ).copy()

        city_gmv_display.insert(
            0, "Rank", range(1, len(city_gmv_display) + 1)
        )

        bar_colors = [
            city_colors.get(str(city), "#a78bfa")
            for city in city_gmv_display["city"]
        ]

        fig = px.bar(
            city_gmv_display,
            x="city",
            y="net_gmv",
            text=city_gmv_display["net_gmv"].map(format_inr),
            title="City-wise Net GMV"
        )

        fig.update_traces(
            marker_color=bar_colors,
            textposition="outside"
        )

        fig.update_layout(
            xaxis_title="City",
            yaxis_title="Net GMV (₹)",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="city_performance_net_gmv_chart"
        )

        city_gmv_table = city_gmv_display.copy()
        city_gmv_table["net_gmv"] = (
            city_gmv_table["net_gmv"].map(format_inr)
        )

        st.dataframe(
            city_gmv_table,
            width="stretch",
            hide_index=True
        )

    else:
        st.error(
            "Expected city and net_gmv columns in city_net_gmv.csv"
        )

    st.divider()

    # --------------------------------------------------------
    # NIGHT CONTRIBUTION MARGIN BY CITY
    # --------------------------------------------------------

    st.subheader("Night Contribution Margin by City")

    cm_column = "contribution_margin_per_night_order"

    if {"city", cm_column}.issubset(city_cm_filtered.columns):

        city_cm_display = city_cm_filtered.copy()

        cm_colors = [
            city_colors.get(str(city), "#a78bfa")
            for city in city_cm_display["city"]
        ]

        fig = px.bar(
            city_cm_display,
            x="city",
            y=cm_column,
            text=city_cm_display[cm_column].map(
                lambda value: f"₹{value:.2f}"
            ),
            title="Night Contribution Margin per Order"
        )

        fig.update_traces(
            marker_color=cm_colors,
            textposition="outside"
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="white"
        )

        fig.update_layout(
            xaxis_title="City",
            yaxis_title="Contribution Margin (₹)",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="city_performance_night_cm_chart"
        )

        city_cm_table = city_cm_display.copy()
        city_cm_table[cm_column] = (
            city_cm_table[cm_column].map(format_inr)
        )

        st.dataframe(
            city_cm_table,
            width="stretch",
            hide_index=True
        )

    else:
        st.error(
            f"Expected city and {cm_column} columns "
            "in city_night_contribution_margin.csv"
        )

    # --------------------------------------------------------
    # CITY INSIGHT
    # --------------------------------------------------------

    if selected_city == "All Cities":
        st.warning(
            "Hyderabad has the weakest night contribution margin "
            "at approximately -₹56.49 per night order."
        )

    elif selected_city == "Hyderabad":
        st.warning(
            "Hyderabad has a weak night contribution margin. "
            "Review its night operations carefully."
        )

    else:
        st.info(
            f"Showing Net GMV and Night Contribution Margin "
            f"for {selected_city}."
        )

# ============================================================
# FREE DELIVERY EXPERIMENT
# ============================================================

elif page == "Free Delivery Experiment":

    st.header("🧪 Free Delivery Experiment")

    st.markdown("""
    This experiment compares average night orders per assigned customer
    between the control group and free-delivery group.
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("Control Group Average", f"{CONTROL_AVG:.4f}")
    col2.metric("Free Delivery Average", f"{FREE_AVG:.4f}")
    col3.metric("Relative Lift", f"+{EXPERIMENT_LIFT:.2f}%")

    st.divider()

    experiment_chart = pd.DataFrame({
        "Experiment Group": ["Control", "Free Delivery"],
        "Average Night Orders per User": [CONTROL_AVG, FREE_AVG]
    })

    fig = px.bar(
        experiment_chart,
        x="Experiment Group",
        y="Average Night Orders per User",
        color="Experiment Group",
        text_auto=".4f",
        title="Average Night Orders per Assigned User",
        color_discrete_sequence=["#a78bfa", "#22d3ee"]
    )

    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, width="stretch")

    st.subheader("Statistical Validation")

    st.success(
        "Welch's two-sample t-test found a statistically significant "
        "difference between the groups (p < 0.05)."
    )

    st.markdown("""
    - Control users: 20,902
    - Free-delivery users: 21,098
    - Relative lift: 14.85%
    - T-statistic: 6.3914
    - P-value: less than 0.05
    """)

    st.warning(
        "Higher order activity does not automatically mean higher profit. "
        "Compare additional revenue with delivery subsidies and operating "
        "costs before scaling free delivery."
    )

    st.subheader("Experiment Summary Report")

    experiment_display = experiment.copy()

    if "mean" in experiment_display.columns:
        experiment_display["mean"] = (
            experiment_display["mean"].map(lambda x: f"{x:.4f}")
        )

    if "total" in experiment_display.columns:
        experiment_display["total"] = (
            experiment_display["total"].map(lambda x: f"{x:,.0f}")
        )

    if "assigned_users" in experiment_display.columns:
        experiment_display["assigned_users"] = (
            experiment_display["assigned_users"].map(
                lambda x: f"{x:,.0f}"
            )
        )

    st.dataframe(experiment_display, width="stretch")

# ============================================================
# BUSINESS QUESTIONS
# ============================================================

elif page == "Business Questions":

    st.header("📋 Zippto Night Owl - 12 Business Questions")

    st.markdown("""
    Explore the original business questions, Python analysis,
    SQL analysis and the calculation queries behind each answer.
    """)

    st.info("""
    **Definitions used in this analysis**

    - **Night:** Orders placed between 00:00 and 04:00 IST.
    - **Day:** All other orders.
    - **Since launch:** Orders placed on or after 28 September 2026, 00:00 IST.
    - Answers use cleaned data, with refunds treated as separate negative rows.
    - Costs include rider, packaging and night store costs.
    """)

    business_questions = {
        1: "How many delivered orders are there after cleaning (all 16 weeks)?",

        2: "What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.",

        3: "What share of orders since launch are night orders (%)?",

        4: "What is the average order value (GMV) of night orders and of day orders since launch?",

        5: "What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?",

        6: "What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?",

        7: "Which city has the most negative contribution margin per night order?",

        8: "What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?",

        9: "What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?",

        10: "How many duplicate order rows did you remove?",

        11: "How many raw rows have timestamps stamped in UTC?",

        12: "Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?"
    }

    # SQL FILE PATHS

    sql_file = os.path.join(
        BASE_DIR,
        "sql",
        "business_questions.sql"
    )

    sql_results_dir = os.path.join(
        REPORT_DIR,
        "sql_results"
    )

    # LOAD SQL QUERIES

    if not os.path.exists(sql_file):
        st.error("SQL file not found: sql/business_questions.sql")
        st.stop()

    with open(sql_file, "r", encoding="utf-8") as file:
        sql_text = file.read()

    sql_query_blocks = {
        int(number): query.strip()
        for number, query in re.findall(
            r"(?ms)^-- Q(\d+):[^\n]*\n(.*?)(?=^-- Q\d+:|\Z)",
            sql_text
        )
    }

    st.divider()

    st.subheader("📊 Python and SQL Analysis")

    st.caption(
        "Open each question to compare its results and inspect "
        "the Python and SQL calculation queries."
    )

    # DISPLAY EACH BUSINESS QUESTION

    for q_num in range(1, 13):

        python_rows = answers[
            answers["question"].astype(str).str.match(
                rf"Q{q_num}\b"
            )
        ]

        sql_result_file = os.path.join(
            sql_results_dir,
            f"sql_q{q_num:02d}.csv"
        )

        with st.expander(
            f"Q{q_num:02d}. {business_questions[q_num]}",
            expanded=False
        ):

            # PYTHON AND SQL RESULTS

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### 🐍 Python Analysis")

                if not python_rows.empty:

                    python_display = prepare_answer_display(
                        python_rows[["question", "answer"]].copy()
                    )

                    st.dataframe(
                        python_display,
                        width="stretch",
                        hide_index=True
                    )

                else:

                    st.warning("Python result not found.")

            with col2:

                st.markdown("### 🗄️ SQL Analysis")

                if os.path.exists(sql_result_file):

                    sql_result = pd.read_csv(sql_result_file)

                    st.dataframe(
                        sql_result,
                        width="stretch",
                        hide_index=True
                    )

                    st.download_button(
                        label="⬇️ Download SQL Result",
                        data=sql_result.to_csv(
                            index=False
                        ).encode("utf-8"),
                        file_name=f"sql_q{q_num:02d}.csv",
                        mime="text/csv",
                        key=f"download_sql_{q_num}"
                    )

                else:

                    st.error(
                        f"SQL result missing: sql_q{q_num:02d}.csv"
                    )

            st.divider()

            # PYTHON CALCULATION QUERY

            st.markdown("### 🐍 Python Calculation Query")

            if not python_rows.empty:

                python_queries = (
                    python_rows["query"]
                    .dropna()
                    .astype(str)
                    .drop_duplicates()
                    .tolist()
                )

                for query_index, python_query in enumerate(python_queries):

                    if len(python_queries) > 1:
                        st.caption(
                            f"Python calculation {query_index + 1}"
                        )

                    st.code(
                        python_query,
                        language="python",
                        line_numbers=True
                    )

            else:

                st.warning("Python calculation query not available.")

            # SQL CALCULATION QUERY

            st.markdown("### 🗄️ SQL Calculation Query")

            sql_query = sql_query_blocks.get(q_num)

            if sql_query:

                st.code(
                    sql_query,
                    language="sql",
                    line_numbers=True
                )

            else:

                st.warning(
                    "SQL query not found in business_questions.sql."
                )

    # DOWNLOAD REPORTS

    st.divider()

    st.subheader("📥 Download Reports")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="⬇️ Download Python Business Answers",
            data=answers.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="zippto_business_answers.csv",
            mime="text/csv"
        )

    with col2:

        sql_files = [
            os.path.join(
                sql_results_dir,
                f"sql_q{i:02d}.csv"
            )
            for i in range(1, 13)
        ]

        missing_files = [
            path for path in sql_files
            if not os.path.exists(path)
        ]

        if not missing_files:

            combined_sql = pd.concat(
                [
                    pd.read_csv(path).assign(
                        question=f"Q{i:02d}"
                    )
                    for i, path in enumerate(
                        sql_files,
                        start=1
                    )
                ],
                ignore_index=True,
                sort=False
            )

            st.download_button(
                label="⬇️ Download All SQL Results",
                data=combined_sql.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="zippto_all_sql_results.csv",
                mime="text/csv"
            )

        else:

            st.warning(
                "Some SQL result files are missing. "
                "Run python 04_sql_analysis.py first."
            )

# ============================================================
# RECOMMENDATIONS
# ============================================================

elif page == "Recommendations":

    st.header("💡 Business Recommendations")

    st.subheader("1. Improve Night Profitability")

    st.warning(
        "Night contribution margin is -₹25.62 per order. "
        "Review operating costs and delivery economics before expanding."
    )

    st.subheader("2. Review City-Level Performance")

    st.markdown("""
    - **Hyderabad:** Highest priority for cost and operational review.
    - **Gurugram:** Review night operating costs and order economics.
    - **Mumbai:** Monitor contribution margin and improve efficiency.
    - **Bengaluru:** Continue monitoring its comparatively stronger performance.
    """)

    st.subheader("3. Reduce Night Refunds")

    st.warning(
        "Night refund rate is 2.72%, compared with 1.81% during the day. "
        "Investigate stock availability, picking accuracy and delivery issues."
    )

    st.subheader("4. Evaluate Free Delivery Carefully")

    st.info(
        "Free delivery increased average night orders per assigned user "
        "by 14.85%. Evaluate incremental contribution profit before "
        "making the offer permanent."
    )

    st.subheader("5. Final Management Recommendation")

    st.success("""
    Do not expand night operations uniformly across all cities yet.

    First improve night contribution margin, investigate high-refund
    locations, and evaluate whether free delivery creates incremental
    profit after all additional costs.
    """)

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    "<center>🌙 <b>Zippto Night Owl Analytics</b> | "
    "Data-Driven Business Decisions | 2026</center>",
    unsafe_allow_html=True
)
