import csv
import random

random.seed(42)

def generate_dataset():
    with open("ml_model/network_dataset.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "distance_km",
            "bandwidth_mbps",
            "congestion",
            "packet_loss",
            "jitter",
            "reliability",
            "latency_ms"
        ])

        for i in range(1500):

            distance = random.randint(100, 5000)
            bandwidth = random.randint(20, 1000)
            congestion = random.uniform(0, 100)
            packet_loss = random.uniform(0, 5)
            jitter = random.uniform(0, 30)
            reliability = random.uniform(90, 100)

            latency = (
                5
                + distance / 100
                + congestion * 0.15
                + packet_loss * 2
                + jitter * 0.4
                - (reliability - 90) * 0.1
                + random.uniform(-2, 2)
            )

            latency = max(1, latency)

            writer.writerow([
                distance,
                bandwidth,
                round(congestion, 2),
                round(packet_loss, 2),
                round(jitter, 2),
                round(reliability, 2),
                round(latency, 2)
            ])

    print("Dataset generated successfully!")
    print("Total records: 1500")


if __name__ == "__main__":
    generate_dataset()