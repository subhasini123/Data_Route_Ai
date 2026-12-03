import pandas as pd
from pathlib import Path

# Dataset folder location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "raw" / "data"

# CSV files that contain column names
FILES_WITH_HEADERS = [
    "continents.csv",
    "hops.csv",
    "iso2-iso3.csv"
]

# CSV files without column names
FILES_WITHOUT_HEADERS = [
    "countries-under-20.csv",
    "countries-under-100.csv",
    "countries-under-250.csv",
    "datacenters.csv",
    "min-ping.csv",
    "pings.csv",
    "pings-closest-dcs.csv",
    "us-psa.csv"
]

# Analyse only first 10,000 rows
SAMPLE_SIZE = 10000


def analyse_csv(file_name, has_header):

    file_path = DATA_DIR / file_name

    print("\n" + "=" * 70)
    print("FILE:", file_name)
    print("=" * 70)

    if not file_path.exists():
        print("File not found!")
        return

    # Display file size
    size_mb = file_path.stat().st_size / (1024 * 1024)
    print(f"File size: {size_mb:.2f} MB")

    try:

        # US dataset uses semicolon-separated fields
        separator = ";" if file_name == "us-psa.csv" else ","

        header = 0 if has_header else None

        # Read only first 10,000 rows
        df = pd.read_csv(
            file_path,
            sep=separator,
            header=header,
            nrows=SAMPLE_SIZE,
            on_bad_lines="warn"
        )

        # Assign temporary column names where headers are absent
        if not has_header:
            df.columns = [
                f"column_{i + 1}"
                for i in range(len(df.columns))
            ]

        print("\nSample rows:", len(df))
        print("Number of columns:", len(df.columns))

        print("\nColumn names:")
        print(list(df.columns))

        print("\nFirst 5 records:")
        print(df.head().to_string(index=False))

        print("\nData types:")
        print(df.dtypes.to_string())

        print("\nMissing values in sample:")
        print(df.isnull().sum().to_string())

        print("\nBasic statistics:")
        print(df.describe(include="all").to_string())

    except Exception as error:
        print("Error:", error)


def main():

    print("\nDATA ROUTE AI - DATASET EXPLORATION")
    print("Dataset location:", DATA_DIR)
    print("Maximum sample size:", SAMPLE_SIZE)

    if not DATA_DIR.exists():
        print("\nDataset folder not found!")
        return

    all_files = FILES_WITH_HEADERS + FILES_WITHOUT_HEADERS

    for file_name in all_files:

        has_header = file_name in FILES_WITH_HEADERS

        analyse_csv(file_name, has_header)

    print("\n" + "=" * 70)
    print("DATASET ANALYSIS COMPLETED!")
    print("=" * 70)


if __name__ == "__main__":
    main()