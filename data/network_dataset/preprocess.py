import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "raw" / "data"
OUTPUT_DIR = BASE_DIR / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = RAW_DIR / "min-ping.csv"
OUTPUT_FILE = OUTPUT_DIR / "min_ping_clean.csv"


def preprocess_dataset():

    print("\nDATA ROUTE AI - DATA PREPROCESSING")
    print("-" * 50)

    # Original CSV does not contain column names
    columns = [
        "record_id",
        "hostname",
        "latency_ms",
        "continent",
        "country",
        "provider",
        "home",
        "datacenter"
    ]

    # Read dataset
    df = pd.read_csv(
        INPUT_FILE,
        header=None,
        names=columns
    )

    print("\nOriginal dataset shape:", df.shape)

    # Convert latency into numeric format
    df["latency_ms"] = pd.to_numeric(
        df["latency_ms"],
        errors="coerce"
    )

    # Remove records with invalid or non-positive latency
    df = df.dropna(subset=["latency_ms"])
    df = df[df["latency_ms"] > 0].copy()

    # Clean text columns
    text_columns = [
        "hostname",
        "continent",
        "country",
        "provider"
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    # Convert missing continent information into Unknown
    df["continent"] = df["continent"].fillna("Unknown")

    # Remove exact duplicate records
    df = df.drop_duplicates()

    # Remove unnecessary record ID from model dataset
    df = df.drop(columns=["record_id"])

    # Save cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nPreprocessing completed!")

    print("\nCleaned dataset shape:", df.shape)

    print("\nAvailable columns:")
    print(df.columns.tolist())

    print("\nCloud providers:")
    print(df["provider"].nunique())
    print(df["provider"].value_counts().to_string())

    print("\nLatency statistics:")
    print(df["latency_ms"].describe())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nClean dataset saved at:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    preprocess_dataset()