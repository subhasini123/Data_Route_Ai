import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
import time


# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "processed"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_FILE = OUTPUT_DIR / "multi_destination_data.csv"


# =========================================
# 2. RIPE ATLAS MEASUREMENTS
# =========================================

MEASUREMENTS = {
    1009: "a.root-servers.net",
    1010: "b.root-servers.net",
    1011: "c.root-servers.net",
    1012: "d.root-servers.net",
    1013: "e.root-servers.net"
}


# =========================================
# 3. FETCH DATA
# =========================================

def fetch_multi_live_data():

    print("\n======================================")
    print("DATAROUTE AI - NETWORK DATA COLLECTION")
    print("======================================")

    all_records = []

    collection_time = datetime.now(
        timezone.utc
    ).isoformat()

    for measurement_id, destination in MEASUREMENTS.items():

        print(f"\nFetching: {destination}")

        url = (
            "https://atlas.ripe.net/api/v2/"
            f"measurements/{measurement_id}/latest/"
        )

        params = {
            "lookback_days": 7
        }

        try:

            response = requests.get(
                url,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            results = response.json()

            count = 0

            for item in results:

                avg_latency = item.get("avg")

                probe_id = item.get("prb_id")

                timestamp = item.get("timestamp")

                if (
                    avg_latency is None
                    or probe_id is None
                    or timestamp is None
                ):
                    continue

                avg_latency = float(avg_latency)

                if avg_latency <= 0:
                    continue

                measurement_time = datetime.fromtimestamp(
                    int(timestamp),
                    tz=timezone.utc
                ).isoformat()

                record = {

                    "measurement_id": measurement_id,

                    "destination": destination,

                    "probe_id": probe_id,

                    "source_ip": item.get("from"),

                    "destination_ip": item.get("dst_addr"),

                    "average_latency_ms": avg_latency,

                    "minimum_latency_ms": item.get("min"),

                    "maximum_latency_ms": item.get("max"),

                    "packets_sent": item.get("sent"),

                    "packets_received": item.get("rcvd"),

                    "timestamp": timestamp,

                    "measurement_time_utc": measurement_time,

                    "collected_at_utc": collection_time

                }

                all_records.append(record)

                count += 1

            print("New API records received:", count)

        except requests.exceptions.RequestException as error:

            print("API connection error:", error)

        except (ValueError, TypeError) as error:

            print("Data processing error:", error)

        time.sleep(1)


    # =====================================
    # 4. CHECK NEW DATA
    # =====================================

    if not all_records:

        print("\nNo valid measurements received.")

        return


    new_df = pd.DataFrame(all_records)

    print("\nNew records received:", len(new_df))


    # =====================================
    # 5. LOAD EXISTING DATA
    # =====================================

    if OUTPUT_FILE.exists():

        print("\nLoading existing historical data...")

        old_df = pd.read_csv(OUTPUT_FILE)

        print("Existing records:", len(old_df))

        combined_df = pd.concat(
            [old_df, new_df],
            ignore_index=True
        )

    else:

        print("\nCreating new historical dataset...")

        combined_df = new_df


    # =====================================
    # 6. REMOVE DUPLICATES
    # =====================================

    before_count = len(combined_df)

    combined_df = combined_df.drop_duplicates(
        subset=[
            "measurement_id",
            "probe_id",
            "timestamp"
        ],
        keep="last"
    )

    after_count = len(combined_df)

    duplicates_removed = before_count - after_count

    print("\nDuplicate records removed:", duplicates_removed)


    # =====================================
    # 7. SORT DATA
    # =====================================

    combined_df["timestamp"] = pd.to_numeric(
        combined_df["timestamp"],
        errors="coerce"
    )

    combined_df = combined_df.sort_values(
        by="timestamp"
    )


    # =====================================
    # 8. SAVE HISTORICAL DATA
    # =====================================

    combined_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n======================================")
    print("DATA COLLECTION COMPLETED")
    print("======================================")

    print("New API records:", len(new_df))

    print("Duplicates removed:", duplicates_removed)

    print("Total historical records:", len(combined_df))

    print("\nDestination-wise measurements:")

    print(
        combined_df.groupby("destination")[
            "average_latency_ms"
        ].agg(["count", "mean", "median"]).round(2)
    )

    print("\nCSV saved successfully:")

    print(OUTPUT_FILE)


# =========================================
# 9. MAIN
# =========================================

if __name__ == "__main__":

    fetch_multi_live_data()