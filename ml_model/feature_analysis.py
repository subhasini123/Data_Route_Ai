import pandas as pd
import numpy as np
from pathlib import Path

# =========================================
# 1. LOAD DATASET
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "multi_destination_data.csv"
)

print("\n======================================")
print("DATAROUTE AI - FEATURE ANALYSIS")
print("======================================")

df = pd.read_csv(DATA_PATH)

print("\nDataset loaded successfully!")
print("Total records:", len(df))


# =========================================
# 2. PREPROCESS TIMESTAMP
# =========================================

df["measurement_time_utc"] = pd.to_datetime(
    df["measurement_time_utc"],
    utc=True,
    errors="coerce"
)

df["average_latency_ms"] = pd.to_numeric(
    df["average_latency_ms"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "probe_id",
        "destination",
        "measurement_time_utc",
        "average_latency_ms"
    ]
)

df = df.sort_values("measurement_time_utc")


# =========================================
# 3. CHECK REPEATED PROBE MEASUREMENTS
# =========================================

print("\n--- PROBE ANALYSIS ---")

probe_counts = df.groupby("probe_id").size()

print("Unique probes:", df["probe_id"].nunique())

print("Average records per probe:", round(probe_counts.mean(), 2))

print("Maximum records per probe:", probe_counts.max())

print("\nRecords per probe distribution:")

print(probe_counts.value_counts().sort_index())


# =========================================
# 4. CHECK PROBE-DESTINATION HISTORY
# =========================================

print("\n--- PROBE-DESTINATION HISTORY ---")

probe_destination_counts = (
    df.groupby(["probe_id", "destination"])
    .size()
)

print(
    "Unique probe-destination pairs:",
    len(probe_destination_counts)
)

print(
    "Pairs with repeated measurements:",
    int((probe_destination_counts > 1).sum())
)

print(
    "Pairs with only one measurement:",
    int((probe_destination_counts == 1).sum())
)


# =========================================
# 5. CHECK HISTORICAL DATA AVAILABILITY
# =========================================

print("\n--- HISTORICAL MEASUREMENT CHECK ---")

df["measurement_day"] = (
    df["measurement_time_utc"].dt.date
)

df["measurement_hour"] = (
    df["measurement_time_utc"].dt.hour
)

probe_days = (
    df.groupby("probe_id")["measurement_day"]
    .nunique()
)

print(
    "Probes measured on multiple days:",
    int((probe_days > 1).sum())
)

print(
    "Probes measured on only one day:",
    int((probe_days == 1).sum())
)


# =========================================
# 6. CHECK DESTINATION LATENCY PATTERNS
# =========================================

print("\n--- DESTINATION LATENCY ANALYSIS ---")

destination_stats = (
    df.groupby("destination")["average_latency_ms"]
    .agg([
        "count",
        "mean",
        "median",
        "std",
        "min",
        "max"
    ])
)

print(destination_stats.round(2))


# =========================================
# 7. CHECK TIME-BASED PATTERNS
# =========================================

print("\n--- HOURLY LATENCY ANALYSIS ---")

hourly_stats = (
    df.groupby("measurement_hour")["average_latency_ms"]
    .agg([
        "count",
        "mean",
        "median"
    ])
)

print(hourly_stats.round(2))


# =========================================
# 8. CHECK HISTORICAL LATENCY VARIATION
# =========================================

print("\n--- PROBE LATENCY VARIATION ---")

probe_latency = (
    df.groupby("probe_id")["average_latency_ms"]
    .agg([
        "mean",
        "median",
        "std",
        "count"
    ])
)

print("\nProbe latency summary:")

print(probe_latency.describe().round(2))


# =========================================
# 9. FINAL SUMMARY
# =========================================

print("\n======================================")
print("FEATURE ANALYSIS COMPLETED!")
print("======================================")

print("Total records:", len(df))

print(
    "Repeated probe-destination pairs:",
    int((probe_destination_counts > 1).sum())
)

print(
    "Probes measured on multiple days:",
    int((probe_days > 1).sum())
)

print(
    "Unique destinations:",
    df["destination"].nunique()
)

print("\nAnalysis completed successfully!")