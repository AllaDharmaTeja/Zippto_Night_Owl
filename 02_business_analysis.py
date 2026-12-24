
import pandas as pd
import numpy as np
import json
import os

# ==========================================================
# ZIPPTO NIGHT OWL - COMPLETE BUSINESS ANALYSIS
# ==========================================================

print("\nLoading project data...")

os.makedirs("reports", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

orders = pd.read_csv("data/processed/orders_clean.csv")
stores = pd.read_csv("data/raw/stores.csv")
riders = pd.read_csv("data/raw/cost_rider_by_hour.csv")
experiment = pd.read_csv("data/raw/experiment_assignment.csv")
raw = pd.read_csv("data/raw/orders.csv")

with open("data/raw/cost_sheet.json", "r") as f:
    costs = json.load(f)

orders["created_at_IST"] = pd.to_datetime(orders["created_at_IST"])

# ==========================================================
# 1. SEPARATE DELIVERED, REFUNDED AND CANCELLED
# ==========================================================

delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[orders["status"] == "REFUNDED"].copy()

# Match refunds with original delivered orders
refunds["original_order_id"] = refunds["order_id"].str[:-2]

originals = delivered[
    ["order_id", "created_at_IST", "city", "store_id", "is_night"]
].rename(columns={
    "order_id": "original_order_id",
    "created_at_IST": "original_time",
    "city": "original_city",
    "store_id": "original_store_id",
    "is_night": "original_is_night"
})

refunds = refunds.merge(
    originals,
    on="original_order_id",
    how="left",
    validate="many_to_one"
)

if refunds["original_time"].isna().any():
    raise ValueError("Unmatched refund records found.")

print("Refunds matched:", len(refunds))

# ==========================================================
# 2. SINCE-LAUNCH DATA
# ==========================================================

launch_date = pd.Timestamp("2026-09-28")
end_date = orders["created_at_IST"].max().normalize()

since = delivered[
    delivered["created_at_IST"] >= launch_date
].copy()

refunds_since = refunds[
    refunds["original_time"] >= launch_date
].copy()

night = since[since["is_night"] == True].copy()
day = since[since["is_night"] == False].copy()

print("\nLaunch period:", launch_date.date(), "to", end_date.date())
print("Delivered orders (all 16 weeks):", len(delivered))
print("Delivered orders since launch:", len(since))
print("Night orders:", len(night))
print("Day orders:", len(day))

# ==========================================================
# QUESTION 1: TOTAL DELIVERED ORDERS - ALL 16 WEEKS
# ==========================================================

q1 = len(delivered)

# ==========================================================
# QUESTION 2: NET GMV BY CITY
# ==========================================================

city_gmv = since.groupby("city")["gmv"].sum()

refund_city = refunds_since.groupby("original_city")["gmv"].sum()

net_gmv = city_gmv.add(
    refund_city,
    fill_value=0
).sort_values(ascending=False)

# ==========================================================
# QUESTION 3: NIGHT ORDER SHARE
# ==========================================================

q3 = len(night) / len(since) * 100 if len(since) else 0

# ==========================================================
# QUESTION 4: AVERAGE ORDER VALUE
# ==========================================================

q4_night = night["gmv"].mean()
q4_day = day["gmv"].mean()

# ==========================================================
# QUESTION 5: ON-TIME DELIVERY
# ==========================================================

night_on_time = (
    night["delivered_minutes"] <= night["promised_minutes"]
)

day_on_time = (
    day["delivered_minutes"] <= day["promised_minutes"]
)

q5_night = night_on_time.mean() * 100
q5_day = day_on_time.mean() * 100

# ==========================================================
# QUESTION 6: CONTRIBUTION MARGIN
# ==========================================================

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
store_cost_per_night = costs[
    "night_store_cost_per_store_per_night_inr"
]

rider_map = riders.set_index("hour")["rider_cost_per_order"]

financial = since.copy()

financial["hour"] = financial["created_at_IST"].dt.hour
financial["rider_cost"] = financial["hour"].map(rider_map)

if financial["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for some order hours.")

financial["net_revenue"] = (
    gross_margin * (financial["gmv"] - financial["discount"])
    + financial["delivery_fee"]
)

financial["packaging_cost"] = packaging_cost

# Refund adjustment attributed to original order
refunds_since["refund_adjustment"] = (
    gross_margin * refunds_since["gmv"]
)

refund_adjustments = refunds_since.groupby(
    "original_order_id"
)["refund_adjustment"].sum()

financial["refund_adjustment"] = (
    financial["order_id"]
    .map(refund_adjustments)
    .fillna(0)
)

financial["contribution_before_store"] = (
    financial["net_revenue"]
    + financial["refund_adjustment"]
    - financial["rider_cost"]
    - financial["packaging_cost"]
)

# Include all night-enabled stores and empty store-nights
enabled_stores = stores[
    stores["night_enabled"] == True
].copy()

night_dates = pd.date_range(
    launch_date,
    end_date,
    freq="D"
)

total_store_nights = len(enabled_stores) * len(night_dates)

total_night_store_cost = (
    total_store_nights * store_cost_per_night
)

city_store_cost = (
    enabled_stores.groupby("city")["store_id"].nunique()
    * len(night_dates)
    * store_cost_per_night
)

night_orders_by_city = night.groupby("city").size()

city_cost_per_order = (
    city_store_cost / night_orders_by_city
)

financial["store_cost"] = 0.0

night_mask = financial["is_night"] == True

financial.loc[night_mask, "store_cost"] = (
    financial.loc[night_mask, "city"]
    .map(city_cost_per_order)
)

if financial.loc[night_mask, "store_cost"].isna().any():
    raise ValueError(
        "A night order has no corresponding city store-cost allocation."
    )

financial["contribution_margin"] = (
    financial["contribution_before_store"]
    - financial["store_cost"]
)

night_financial = financial[financial["is_night"] == True]
day_financial = financial[financial["is_night"] == False]

q6_night = night_financial["contribution_margin"].mean()
q6_day = day_financial["contribution_margin"].mean()

# ==========================================================
# QUESTION 7: WORST CITY BY NIGHT CONTRIBUTION
# ==========================================================

city_cm = (
    night_financial.groupby("city")["contribution_margin"]
    .mean()
    .sort_values()
)

q7_city = city_cm.index[0]
q7_value = city_cm.iloc[0]

# ==========================================================
# QUESTION 8: NIGHT REPEAT RATE
# ==========================================================

customer_night_orders = night.groupby("customer_id").size()

repeat_customers = (customer_night_orders >= 2).sum()

q8 = (
    repeat_customers / len(customer_night_orders) * 100
    if len(customer_night_orders) else 0
)

# ==========================================================
# QUESTION 9: REFUND RATE
# ==========================================================

night_gmv = night["gmv"].sum()
day_gmv = day["gmv"].sum()

night_refund_gmv = -refunds_since.loc[
    refunds_since["original_is_night"] == True,
    "gmv"
].sum()

day_refund_gmv = -refunds_since.loc[
    refunds_since["original_is_night"] == False,
    "gmv"
].sum()

q9_night = (
    night_refund_gmv / night_gmv * 100
    if night_gmv else 0
)

q9_day = (
    day_refund_gmv / day_gmv * 100
    if day_gmv else 0
)

# ==========================================================
# QUESTION 10: DUPLICATE ROWS REMOVED
# ==========================================================

q10 = int(raw["order_id"].duplicated().sum())

# ==========================================================
# QUESTION 11: UTC TIMESTAMP ROWS
# ==========================================================

q11 = int(
    raw["created_at"].astype(str).str.endswith("Z").sum()
)

# ==========================================================
# QUESTION 12: FREE DELIVERY EXPERIMENT
# ==========================================================

experiment["experiment_group"] = (
    experiment["experiment_group"].astype(str)
)

experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"]
)

night_counts = night.groupby("customer_id").size()

experiment_result = experiment.merge(
    night_counts.rename("night_orders"),
    on="customer_id",
    how="left",
    validate="one_to_one"
)

experiment_result["night_orders"] = (
    experiment_result["night_orders"].fillna(0)
)

experiment_summary = experiment_result.groupby(
    "experiment_group"
)["night_orders"].agg(
    mean="mean",
    total="sum",
    assigned_users="count"
)

free_mean = experiment_summary.loc[
    "free_delivery", "mean"
]

control_mean = experiment_summary.loc[
    "control", "mean"
]

q12_lift = (
    (free_mean - control_mean) / control_mean * 100
    if control_mean else 0
)

# ==========================================================
# PRINT ALL RESULTS
# ==========================================================

print("\n" + "=" * 65)
print("          ZIPPTO NIGHT OWL - FINAL ANALYSIS")
print("=" * 65)

print("\nQ1. TOTAL DELIVERED ORDERS - ALL 16 WEEKS")
print(q1)

print("\nQ2. NET GMV BY CITY - RANKED")
print(net_gmv.round(2).to_string())

print("\nQ3. NIGHT ORDER SHARE")
print(f"{q3:.2f}%")
print("Night:", len(night), "| Total:", len(since))

print("\nQ4. AVERAGE ORDER VALUE")
print(f"Night: Rs. {q4_night:.2f}")
print(f"Day:   Rs. {q4_day:.2f}")

print("\nQ5. ON-TIME DELIVERY")
print(f"Night: {q5_night:.2f}%")
print(f"Day:   {q5_day:.2f}%")

print("\nQ6. CONTRIBUTION MARGIN PER ORDER")
print(f"Night: Rs. {q6_night:.2f}")
print(f"Day:   Rs. {q6_day:.2f}")
print(f"Total night store cost: Rs. {total_night_store_cost:,.2f}")
print(f"Store-nights included: {total_store_nights}")

print("\nQ7. CITY WITH MOST NEGATIVE NIGHT CM")
print(q7_city, f"Rs. {q7_value:.2f}")

print("\nQ8. NIGHT REPEAT RATE")
print(f"{q8:.2f}%")
print("Repeat customers:", repeat_customers)
print("Night customers:", len(customer_night_orders))

print("\nQ9. REFUND RATE")
print(f"Night: {q9_night:.2f}%")
print(f"Day:   {q9_day:.2f}%")

print("\nQ10. DUPLICATE ROWS REMOVED")
print(q10)

print("\nQ11. RAW UTC TIMESTAMP ROWS")
print(q11)

print("\nQ12. FREE DELIVERY EXPERIMENT")
print(experiment_summary.round(4).to_string())
print(f"Control orders/user: {control_mean:.4f}")
print(f"Free delivery orders/user: {free_mean:.4f}")
print(f"Free delivery lift: {q12_lift:.2f}%")

print("\nCITY NIGHT CONTRIBUTION MARGIN")
print(city_cm.round(2).to_string())

# ==========================================================
# SAVE REPORTS
# ==========================================================

net_gmv.rename("net_gmv").to_csv(
    "reports/city_net_gmv.csv"
)

city_cm.rename(
    "contribution_margin_per_night_order"
).to_csv(
    "reports/city_night_contribution_margin.csv"
)

experiment_summary.to_csv(
    "reports/experiment_summary.csv"
)

financial.to_csv(
    "data/processed/order_financials.csv",
    index=False
)

# ==========================================================
# SAVE COMPLETE BUSINESS QUESTION ANSWER TABLE
# ==========================================================

answer_rows = []

def add_answer(question, answer, query):
    answer_rows.append({
        "question": question,
        "answer": answer,
        "query": query
    })

# Q1
add_answer(
    "Q1 Delivered orders (all 16 weeks)",
    q1,
    'len(delivered)'
)

# Q2
for rank, (city, value) in enumerate(net_gmv.items(), start=1):
    add_answer(
        f"Q2 Rank {rank} - {city} net GMV",
        round(value, 2),
        'city_gmv = since.groupby("city")["gmv"].sum(); '
        'refund_city = refunds_since.groupby("original_city")["gmv"].sum(); '
        'net_gmv = city_gmv.add(refund_city, fill_value=0).sort_values(ascending=False)'
    )

# Q3
add_answer(
    "Q3 Night order share (%)",
    round(q3, 2),
    "len(night) / len(since) * 100"
)

# Q4
add_answer("Q4 Night AOV", round(q4_night, 2),
           'night["gmv"].mean()')

add_answer("Q4 Day AOV", round(q4_day, 2),
           'day["gmv"].mean()')

# Q5
add_answer("Q5 Night on-time (%)", round(q5_night, 2),
           '(night["delivered_minutes"] <= night["promised_minutes"]).mean() * 100')

add_answer("Q5 Day on-time (%)", round(q5_day, 2),
           '(day["delivered_minutes"] <= day["promised_minutes"]).mean() * 100')

# Q6
add_answer("Q6 Night contribution margin per order",
           round(q6_night, 2),
           'night_financial["contribution_margin"].mean()')

add_answer("Q6 Day contribution margin per order",
           round(q6_day, 2),
           'day_financial["contribution_margin"].mean()')

# Q7
add_answer("Q7 Worst city", q7_city,
           'city_cm = night_financial.groupby("city")["contribution_margin"].mean().sort_values()')

add_answer("Q7 Worst city night contribution margin",
           round(q7_value, 2),
           "city_cm.iloc[0]")

# Q8
add_answer("Q8 Night repeat rate (%)", round(q8, 2),
           '(customer_night_orders >= 2).sum() / len(customer_night_orders) * 100')

# Q9
add_answer("Q9 Night refund rate (%)", round(q9_night, 2),
           'night_refund_gmv / night_gmv * 100')

add_answer("Q9 Day refund rate (%)", round(q9_day, 2),
           'day_refund_gmv / day_gmv * 100')

# Q10
add_answer("Q10 Duplicate rows removed", q10,
           'raw["order_id"].duplicated().sum()')

# Q11
add_answer("Q11 Raw UTC timestamp rows", q11,
           'raw["created_at"].astype(str).str.endswith("Z").sum()')

# Q12
add_answer("Q12 Control night orders per assigned user",
           round(control_mean, 4),
           'experiment_summary.loc["control", "mean"]')

add_answer("Q12 Free-delivery night orders per assigned user",
           round(free_mean, 4),
           'experiment_summary.loc["free_delivery", "mean"]')

add_answer("Q12 Free-delivery relative lift (%)",
           round(q12_lift, 2),
           '(free_mean - control_mean) / control_mean * 100')

answers = pd.DataFrame(answer_rows)

answers.to_csv(
    "reports/business_answers.csv",
    index=False
)

print("\nCOMPLETE BUSINESS ANSWER TABLE")
print(answers.to_string(index=False))

print("\n" + "=" * 65)
print("ANALYSIS COMPLETED SUCCESSFULLY")
print("Saved: reports/business_answers.csv")
print("Saved: reports/city_net_gmv.csv")
print("Saved: reports/city_night_contribution_margin.csv")
print("Saved: reports/experiment_summary.csv")
print("Saved: data/processed/order_financials.csv")
print("=" * 65)
