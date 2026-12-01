import joblib
import pandas as pd
import os

# Find the trained model
BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_latency(distance, bandwidth, congestion,
                    packet_loss, jitter, reliability):

    # Validate input ranges
    if not 100 <= distance <= 5000:
        raise ValueError("Distance must be between 100 and 5000 km")

    if not 20 <= bandwidth <= 1000:
        raise ValueError("Bandwidth must be between 20 and 1000 Mbps")

    if not 0 <= congestion <= 100:
        raise ValueError("Congestion must be between 0 and 100")

    if not 0 <= packet_loss <= 5:
        raise ValueError("Packet loss must be between 0 and 5")

    if not 0 <= jitter <= 30:
        raise ValueError("Jitter must be between 0 and 30 ms")

    if not 90 <= reliability <= 100:
        raise ValueError("Reliability must be between 90 and 100")

    # Prepare input data
    input_data = pd.DataFrame([{
        "distance_km": distance,
        "bandwidth_mbps": bandwidth,
        "congestion": congestion,
        "packet_loss": packet_loss,
        "jitter": jitter,
        "reliability": reliability
    }])

    # Predict latency
    prediction = model.predict(input_data)

    return round(float(prediction[0]), 2)


if __name__ == "__main__":

    print("===== DataRoute AI: Latency Prediction =====")

    try:
        distance = float(input("Enter Distance (100-5000 km): "))
        bandwidth = float(input("Enter Bandwidth (20-1000 Mbps): "))
        congestion = float(input("Enter Congestion (0-100%): "))
        packet_loss = float(input("Enter Packet Loss (0-5%): "))
        jitter = float(input("Enter Jitter (0-30 ms): "))
        reliability = float(input("Enter Reliability (90-100%): "))

        result = predict_latency(
            distance,
            bandwidth,
            congestion,
            packet_loss,
            jitter,
            reliability
        )

        print("\nPredicted Network Latency:", result, "ms")

    except ValueError as error:
        print("\nInvalid Input:", error)