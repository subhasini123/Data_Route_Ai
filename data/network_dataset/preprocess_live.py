import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "processed" / "live_network_data.csv"
OUTPUT_FILE = BASE_DIR / "processed" / "live_network_clean.csv"


def preprocess_live_data():

    print("\nDATAROUTE AI - LIVE DATA PREPROCESSING")
    print("=" * 50)

    df = pd.read_csv(INPUT_FILE)

    print("\nOriginal dataset shape:", df.shape)

    # Convert latency columns into numeric values
    latency_columns = [
        "average_latency_ms",
        "minimum_latency_ms",
        "maximum_latency_ms"
    ]

    for column in latency_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # Remove records without valid average latency
    df = df.dropna(subset=["average_latency_ms"])

    # Remove invalid latency values
    df = df[df["average_latency_ms"] > 0]

    # Remove duplicate records
    df = df.drop_duplicates(
        subset=["probe_id", "timestamp"]
    )

    # Calculate packet loss percentage
    df["packet_loss_percent"] = (
        (df["packets_sent"] - df["packets_received"])
        / df["packets_sent"].replace(0, pd.NA)
    ) * 100

    df["packet_loss_percent"] = (
        df["packet_loss_percent"].fillna(0)
    )

    # Save cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nPreprocessing completed!")

    print("\nClean dataset shape:", df.shape)

    print("\nLatency statistics:")
    print(df["average_latency_ms"].describe())

    print("\nAverage packet loss:")
    print(df["packet_loss_percent"].mean(), "%")

    print("\nClean dataset saved at:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    preprocess_live_data()