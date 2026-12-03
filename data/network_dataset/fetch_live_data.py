import requests
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "processed"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_FILE = OUTPUT_DIR / "live_network_data.csv"


# =========================================
# 2. RIPE ATLAS API CONFIGURATION
# =========================================

MEASUREMENT_ID = 1001

API_URL = (
    f"https://atlas.ripe.net/api/v2/"
    f"measurements/{MEASUREMENT_ID}/latest/"
)

PARAMS = {
    "lookback_days": 7
}


# =========================================
# 3. FETCH LIVE NETWORK DATA
# =========================================

def fetch_live_data():

    print("\n======================================")
    print("DATAROUTE AI - LIVE DATA COLLECTION")
    print("======================================")

    all_records = []

    collection_time = datetime.now(
        timezone.utc
    ).isoformat()

    try:

        print("\nConnecting to RIPE Atlas API...")

        response = requests.get(
            API_URL,
            params=PARAMS,
            timeout=30
        )

        response.raise_for_status()

        results = response.json()

        if not isinstance(results, list):

            print("Unexpected API response format.")

            return

        print("API connected successfully!")

        print("API results received:", len(results))


        # =================================
        # 4. PROCESS MEASUREMENTS
        # =================================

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

            try:

                avg_latency = float(avg_latency)

                timestamp = int(timestamp)

                if avg_latency <= 0:
                    continue

                measurement_time = datetime.fromtimestamp(
                    timestamp,
                    tz=timezone.utc
                ).isoformat()

            except (ValueError, TypeError, OSError):

                continue


            record = {

                "measurement_id": item.get(
                    "msm_id",
                    MEASUREMENT_ID
                ),

                "probe_id": probe_id,

                "source_ip": item.get("from"),

                "destination_ip": item.get("dst_addr"),

                "protocol": item.get("proto"),

                "average_latency_ms": avg_latency,

                "minimum_latency_ms": item.get("min"),

                "maximum_latency_ms": item.get("max"),

                "packets_sent": item.get("sent"),

                "packets_received": item.get("rcvd"),

                "packet_loss": item.get("dup"),

                "timestamp": timestamp,

                "measurement_time_utc": measurement_time,

                "collected_at_utc": collection_time

            }

            all_records.append(record)


        # =================================
        # 5. CHECK COLLECTED DATA
        # =================================

        if not all_records:

            print("\nNo valid measurements found.")

            return

        new_df = pd.DataFrame(all_records)

        print("\nNew records collected:", len(new_df))


        # =================================
        # 6. LOAD EXISTING DATA
        # =================================

        if OUTPUT_FILE.exists():

            print("\nLoading existing historical data...")

            old_df = pd.read_csv(OUTPUT_FILE)

            print("Existing records:", len(old_df))

            combined_df = pd.concat(
                [old_df, new_df],
                ignore_index=True
            )

        else:

            print("\nCreating new dataset...")

            combined_df = new_df


        # =================================
        # 7. REMOVE DUPLICATES
        # =================================

        before_count = len(combined_df)

        combined_df = combined_df.drop_duplicates(
            subset=[
                "measurement_id",
                "probe_id",
                "timestamp"
            ],
            keep="last"
        )

        duplicates_removed = (
            before_count - len(combined_df)
        )

        print(
            "Duplicate records removed:",
            duplicates_removed
        )


        # =================================
        # 8. SORT DATA
        # =================================

        combined_df["timestamp"] = pd.to_numeric(
            combined_df["timestamp"],
            errors="coerce"
        )

        combined_df = combined_df.sort_values(
            "timestamp"
        )


        # =================================
        # 9. SAVE HISTORICAL DATA
        # =================================

        combined_df.to_csv(
            OUTPUT_FILE,
            index=False
        )


        # =================================
        # 10. FINAL SUMMARY
        # =================================

        print("\n======================================")
        print("DATA COLLECTION COMPLETED!")
        print("======================================")

        print("New API records:", len(new_df))

        print("Duplicates removed:", duplicates_removed)

        print(
            "Total historical records:",
            len(combined_df)
        )

        print("\nAverage latency:")

        print(
            round(
                combined_df["average_latency_ms"].mean(),
                2
            ),
            "ms"
        )

        print("\nCSV saved successfully:")

        print(OUTPUT_FILE)

        print("\nSample records:")

        print(
            combined_df.tail(5).to_string(
                index=False
            )
        )


    except requests.exceptions.Timeout:

        print("\nAPI request timed out.")

    except requests.exceptions.HTTPError as error:

        print("\nHTTP error:", error)

    except requests.exceptions.RequestException as error:

        print("\nAPI connection error:", error)

    except Exception as error:

        print("\nUnexpected error:", error)


# =========================================
# 11. MAIN
# =========================================

if __name__ == "__main__":

    fetch_live_data()