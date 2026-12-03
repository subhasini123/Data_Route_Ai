import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Output directory
OUTPUT_DIR = BASE_DIR / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "live_network_data.csv"

# RIPE Atlas API
API_URL = "https://atlas.ripe.net/api/v2/measurements/1001/latest/"

PARAMS = {
    "lookback_days": 7
}


def fetch_live_data():

    print("\nDATAROUTE AI - LIVE DATA COLLECTION")
    print("=" * 50)

    try:

        print("\nConnecting to RIPE Atlas API...")

        response = requests.get(
            API_URL,
            params=PARAMS,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        print("API connected successfully!")

        records = []

        for item in data:

            record = {
                "measurement_id": item.get("msm_id"),
                "probe_id": item.get("prb_id"),
                "source_ip": item.get("from"),
                "destination_ip": item.get("dst_addr"),
                "protocol": item.get("proto"),
                "average_latency_ms": item.get("avg"),
                "minimum_latency_ms": item.get("min"),
                "maximum_latency_ms": item.get("max"),
                "packets_sent": item.get("sent"),
                "packets_received": item.get("rcvd"),
                "packet_loss": item.get("dup"),
                "timestamp": item.get("timestamp")
            }

            if record["average_latency_ms"] is not None:

                record["measurement_time_utc"] = (
                    datetime.fromtimestamp(
                        record["timestamp"],
                        tz=timezone.utc
                    ).isoformat()
                )

                records.append(record)

        if not records:

            print("No valid measurements found.")
            return

        df = pd.DataFrame(records)

        df.to_csv(OUTPUT_FILE, index=False)

        print("\nData collection completed!")

        print("Total records:", len(df))

        print("\nSample data:")
        print(df.head().to_string(index=False))

        print("\nCSV saved successfully at:")
        print(OUTPUT_FILE)

    except requests.exceptions.RequestException as error:

        print("API connection error:", error)

    except Exception as error:

        print("Error:", error)


if __name__ == "__main__":
    fetch_live_data()