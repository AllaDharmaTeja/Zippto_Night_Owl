
import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
PROCESSED = Path("data/processed")
PROCESSED.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(RAW / "orders.csv")

print("Original records:", len(df))

# Convert timestamps efficiently
df["created_at_IST"] = pd.NaT

app_mask = df["source_system"].eq("app")
legacy_mask = df["source_system"].eq("legacy_pos")

# App timestamps are already IST
df.loc[app_mask, "created_at_IST"] = (
    pd.to_datetime(df.loc[app_mask, "created_at"])
)

# Legacy POS timestamps are UTC: convert to IST
legacy_time = pd.to_datetime(
    df.loc[legacy_mask, "created_at"],
    utc=True
)

df.loc[legacy_mask, "created_at_IST"] = (
    legacy_time.dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

print("Timestamp conversion completed.")

# Standardize city names
df["city"] = df["city"].str.strip().str.title()

city_mapping = {
    "Bangalore": "Bengaluru",
    "Blr": "Bengaluru",
    "Bombay": "Mumbai",
    "Gurgaon": "Gurugram",
    "Hyd": "Hyderabad"
}

df["city"] = df["city"].replace(city_mapping)

# Count duplicate records
print(
    "Duplicate records before cleaning:",
    df["order_id"].duplicated().sum()
)

# Prefer app records
df["source_priority"] = df["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

df = df.sort_values(
    ["order_id", "source_priority"],
    kind="stable"
)

df = df.drop_duplicates(
    subset="order_id",
    keep="first"
)

df = df.drop(columns=["source_priority"])

print("Records after deduplication:", len(df))

# Remove test orders
test_mask = df["is_test"].astype(str).str.lower().isin(
    ["true", "1", "yes"]
)

print("Test orders removed:", int(test_mask.sum()))

df = df.loc[~test_mask].copy()

# Extract date and hour
df["order_date"] = df["created_at_IST"].dt.date
df["order_hour"] = df["created_at_IST"].dt.hour

# Night = 12 AM to before 4 AM
df["is_night"] = df["order_hour"].between(0, 3)

# Save cleaned dataset
output_file = PROCESSED / "orders_clean.csv"

df.to_csv(output_file, index=False)

print("\nCLEANING COMPLETED")
print("Final records:", len(df))
print("Night orders:", int(df["is_night"].sum()))
print("Day orders:", int((~df["is_night"]).sum()))
print("Saved to:", output_file)

print("\nOrder status summary:")
print(df["status"].value_counts().to_string())

print("\nCity summary:")
print(df["city"].value_counts().to_string())
