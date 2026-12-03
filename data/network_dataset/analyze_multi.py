import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "processed" / "multi_destination_data.csv"

OUTPUT_FILE = BASE_DIR / "processed" / "destination_comparison.csv"


def analyze_multi():

    print("\nDATAROUTE AI - DESTINATION COMPARISON")
    print("=" * 55)

    df = pd.read_csv(INPUT_FILE)

    print("\nTotal measurements:", len(df))

    print("\nAvailable destinations:")
    print(df["destination"].unique())

    # Compare destinations
    comparison = (
        df.groupby("destination")
        .agg(
            total_measurements=("average_latency_ms", "count"),
            average_latency=("average_latency_ms", "mean"),
            minimum_latency=("average_latency_ms", "min"),
            maximum_latency=("average_latency_ms", "max")
        )
        .reset_index()
    )

    comparison["average_latency"] = (
        comparison["average_latency"].round(2)
    )

    comparison["minimum_latency"] = (
        comparison["minimum_latency"].round(2)
    )

    comparison["maximum_latency"] = (
        comparison["maximum_latency"].round(2)
    )

    comparison = comparison.sort_values(
        by="average_latency"
    )

    print("\nDESTINATION PERFORMANCE COMPARISON")
    print(comparison.to_string(index=False))

    comparison.to_csv(OUTPUT_FILE, index=False)

    print("\nComparison saved successfully!")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    analyze_multi()