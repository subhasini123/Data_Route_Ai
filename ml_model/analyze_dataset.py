import pandas as pd
import numpy as np
from pathlib import Path

# =====================================
# 1. LOAD DATASET
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "multi_destination_data.csv"
)

print("\n===================================")
print("DATAROUTE AI - DATASET ANALYSIS")
print("===================================")

df = pd.read_csv(DATA_PATH)

print("\nTotal Records:", len(df))
print("Total Columns:", len(df.columns))


# =====================================
# 2. BASIC INFORMATION
# =====================================

print("\n--- DATASET INFORMATION ---")

print(df.info())

print("\nMissing Values:")

print(df.isnull().sum())

print("\nDuplicate Rows:")

print(df.duplicated().sum())


# =====================================
# 3. LATENCY STATISTICS
# =====================================

latency = df["average_latency_ms"]

print("\n--- LATENCY STATISTICS ---")

print("Mean:", latency.mean())
print("Median:", latency.median())
print("Minimum:", latency.min())
print("Maximum:", latency.max())
print("Standard Deviation:", latency.std())

print("\nPercentiles:")

print(latency.quantile([
    0.25,
    0.50,
    0.75,
    0.90,
    0.95,
    0.99
]))


# =====================================
# 4. DESTINATION-WISE ANALYSIS
# =====================================

print("\n--- DESTINATION-WISE ANALYSIS ---")

destination_stats = df.groupby("destination")[
    "average_latency_ms"
].agg([
    "count",
    "mean",
    "median",
    "min",
    "max",
    "std"
])

print(destination_stats.round(2))


# =====================================
# 5. OUTLIER DETECTION
# =====================================

print("\n--- OUTLIER ANALYSIS ---")

Q1 = latency.quantile(0.25)
Q3 = latency.quantile(0.75)

IQR = Q3 - Q1

lower_limit = Q1 - 1.5 * IQR
upper_limit = Q3 + 1.5 * IQR

outliers = df[
    (latency < lower_limit) |
    (latency > upper_limit)
]

print("Q1:", Q1)
print("Q3:", Q3)
print("IQR:", IQR)

print("Lower Limit:", lower_limit)
print("Upper Limit:", upper_limit)

print("Total Outliers:", len(outliers))

print(
    "Outlier Percentage:",
    round(len(outliers) / len(df) * 100, 2),
    "%"
)


# =====================================
# 6. LATENCY DISTRIBUTION
# =====================================

print("\n--- LATENCY DISTRIBUTION ---")

print("Original Data Skewness:", latency.skew())

log_latency = np.log1p(latency)

print("Log Data Skewness:", log_latency.skew())


# =====================================
# 7. EXTREME LATENCY RECORDS
# =====================================

print("\n--- TOP 10 HIGHEST LATENCIES ---")

print(
    df.nlargest(
        10,
        "average_latency_ms"
    )[
        [
            "destination",
            "probe_id",
            "average_latency_ms",
            "measurement_time_utc"
        ]
    ].to_string(index=False)
)


# =====================================
# 8. FINAL SUMMARY
# =====================================

print("\n===================================")
print("DATASET ANALYSIS COMPLETED!")
print("===================================")

print("Total Records:", len(df))

print("Average Latency:", round(latency.mean(), 2), "ms")

print("Median Latency:", round(latency.median(), 2), "ms")

print("Outliers Found:", len(outliers))

print("Original Skewness:", round(latency.skew(), 2))

print("Log Skewness:", round(log_latency.skew(), 2))

print("\nAnalysis completed successfully!")