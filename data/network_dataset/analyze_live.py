import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "processed" / "live_network_clean.csv"
OUTPUT_DIR = BASE_DIR / "processed" / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def analyze_data():

    print("\nDATAROUTE AI - LIVE DATA ANALYSIS")
    print("=" * 50)

    df = pd.read_csv(INPUT_FILE)

    print("\nTotal records:", len(df))

    print("\nDataset columns:")
    print(df.columns.tolist())

    print("\nLatency Statistics:")
    print(df["average_latency_ms"].describe())

    print("\nAverage Latency:",
          round(df["average_latency_ms"].mean(), 2), "ms")

    print("Minimum Latency:",
          round(df["average_latency_ms"].min(), 2), "ms")

    print("Maximum Latency:",
          round(df["average_latency_ms"].max(), 2), "ms")

    if "packet_loss_percent" in df.columns:
        print("\nAverage Packet Loss:",
              round(df["packet_loss_percent"].mean(), 2), "%")

    # Chart 1: Latency Distribution
    plt.figure(figsize=(9, 5))

    plt.hist(
        df["average_latency_ms"].dropna(),
        bins=20
    )

    plt.title("Live Network Latency Distribution")
    plt.xlabel("Average Latency (ms)")
    plt.ylabel("Number of Measurements")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "latency_distribution.png")
    plt.close()

    # Chart 2: Latency by Probe
    plt.figure(figsize=(10, 5))

    plt.plot(
        df["probe_id"].astype(str),
        df["average_latency_ms"],
        marker="o"
    )

    plt.title("Latency Across Network Probes")
    plt.xlabel("Probe ID")
    plt.ylabel("Average Latency (ms)")
    plt.xticks(rotation=90)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "latency_by_probe.png")
    plt.close()
    print("Latency by Probe chart created!")

    print("\nCharts saved successfully!")
    print("Location:", OUTPUT_DIR)


if __name__ == "__main__":
    analyze_data()