import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
import time

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "multi_destination_data.csv"

# RIPE Atlas built-in measurements
MEASUREMENTS = {
    1009: "a.root-servers.net",
    1010: "b.root-servers.net",
    1011: "c.root-servers.net",
    1012: "d.root-servers.net",
    1013: "e.root-servers.net"
}


def fetch_multi_live_data():

    print("\nDATAROUTE AI - MULTI DESTINATION DATA")
    print("=" * 55)

    all_records = []

    for measurement_id, destination in MEASUREMENTS.items():

        print(f"\nFetching: {destination}")

        url = (
            f"https://atlas.ripe.net/api/v2/"
            f"measurements/{measurement_id}/latest/"
        )

        params = {"lookback_days": 7}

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

                if avg_latency is None or avg_latency <= 0:
                    continue

                record = {
                    "measurement_id": measurement_id,
                    "destination": destination,
                    "probe_id": item.get("prb_id"),
                    "source_ip": item.get("from"),
                    "destination_ip": item.get("dst_addr"),
                    "average_latency_ms": avg_latency,
                    "minimum_latency_ms": item.get("min"),
                    "maximum_latency_ms": item.get("max"),
                    "packets_sent": item.get("sent"),
                    "packets_received": item.get("rcvd"),
                    "timestamp": item.get("timestamp")
                }

                record["measurement_time_utc"] = (
                    datetime.fromtimestamp(
                        record["timestamp"],
                        tz=timezone.utc
                    ).isoformat()
                )

                all_records.append(record)
                count += 1

            print("Records collected:", count)

        except requests.exceptions.RequestException as error:

            print("API error:", error)

        time.sleep(1)

    if not all_records:

        print("\nNo measurements collected.")
        return

    df = pd.DataFrame(all_records)

    df.to_csv(OUTPUT_FILE, index=False)

    print("\nData collection completed!")
    print("Total records:", len(df))

    print("\nDestination-wise latency:")

    print(
        df.groupby("destination")["average_latency_ms"]
        .mean()
    )

    print("\nCSV saved at:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    fetch_multi_live_data()