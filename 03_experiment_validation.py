
import pandas as pd
from scipy.stats import ttest_ind

print("ZIPPTO NIGHT OWL - EXPERIMENT VALIDATION")
print("=" * 55)

# Load experiment data
experiment = pd.read_csv("data/raw/experiment_assignment.csv")

# Load cleaned orders
orders = pd.read_csv("data/processed/orders_clean.csv")

# Keep delivered orders since experiment launch
orders["created_at_IST"] = pd.to_datetime(orders["created_at_IST"])

launch_date = pd.Timestamp("2026-09-28")

delivered = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_IST"] >= launch_date)
].copy()

# Identify night orders
night_orders = delivered[delivered["is_night"] == True]

# Count night orders for each customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# Include customers with zero night orders
result = experiment.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

result["night_orders"] = result["night_orders"].fillna(0)

# Separate experiment groups
control = result.loc[
    result["experiment_group"] == "control", "night_orders"
]

treatment = result.loc[
    result["experiment_group"] == "free_delivery", "night_orders"
]

# Calculate averages
control_mean = control.mean()
treatment_mean = treatment.mean()

lift = ((treatment_mean - control_mean) / control_mean) * 100

# Welch's independent two-sample t-test
statistic, p_value = ttest_ind(
    treatment,
    control,
    equal_var=False
)

print("\nEXPERIMENT RESULTS")
print("-" * 55)
print(f"Control users: {len(control)}")
print(f"Free delivery users: {len(treatment)}")
print(f"Control average night orders: {control_mean:.4f}")
print(f"Free delivery average night orders: {treatment_mean:.4f}")
print(f"Percentage lift: {lift:.2f}%")
print(f"T-statistic: {statistic:.4f}")
print(f"P-value: {p_value:.6f}")

print("\nSTATISTICAL CONCLUSION")
print("-" * 55)

if p_value < 0.05:
    print("The difference is statistically significant.")
    print("There is evidence of a difference between the groups.")
else:
    print("The difference is not statistically significant.")
    print("There is insufficient evidence of a difference.")

print("\nSignificance level: 0.05")
print("=" * 55)

# Save results
summary = pd.DataFrame({
    "metric": [
        "Control average",
        "Free delivery average",
        "Percentage lift",
        "T-statistic",
        "P-value"
    ],
    "value": [
        control_mean,
        treatment_mean,
        lift,
        statistic,
        p_value
    ]
})

summary.to_csv(
    "reports/experiment_validation.csv",
    index=False
)

print("Saved: reports/experiment_validation.csv")
