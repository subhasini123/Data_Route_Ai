import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ==========================================
# DATAROUTE AI - HISTORICAL LATENCY MODEL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "live_network_data.csv"
)

MODEL_FILE = BASE_DIR / "ml_model" / "historical_latency_model.pkl"

REPORT_FILE = BASE_DIR / "ml_model" / "historical_model_evaluation.json"


def main():

    print("\nDATAROUTE AI - HISTORICAL LATENCY MODEL")
    print("=" * 55)

    # 1. Load dataset
    print("\nLoading historical network data...")

    df = pd.read_csv(DATA_FILE)

    df["measurement_time"] = pd.to_datetime(
        df["timestamp"], unit="s", utc=True
    )

    df = df.sort_values("timestamp")

    print("Total records:", len(df))

    # 2. Create previous latency feature
    grouped = df.groupby(
        ["probe_id", "destination_ip"],
        sort=False
    )

    df["previous_latency_ms"] = grouped[
        "average_latency_ms"
    ].shift(1)

    df["previous_timestamp"] = grouped[
        "timestamp"
    ].shift(1)

    df["time_gap_minutes"] = (
        df["timestamp"] - df["previous_timestamp"]
    ) / 60

    df["previous_hour"] = (
        pd.to_datetime(
            df["previous_timestamp"],
            unit="s",
            utc=True
        ).dt.hour
    )

    # 3. Keep only repeated measurements
    data = df.dropna(
        subset=[
            "previous_latency_ms",
            "time_gap_minutes",
            "previous_hour"
        ]
    ).copy()

    print("Historical training examples:", len(data))

    # 4. Features and target
    FEATURES = [
        "previous_latency_ms",
        "time_gap_minutes",
        "previous_hour"
    ]

    X = data[FEATURES]

    y = data["average_latency_ms"]

    # 5. Split by probe
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    print("Training examples:", len(X_train))
    print("Testing examples:", len(X_test))

    # 6. Baseline: previous latency
    baseline_predictions = X_test["previous_latency_ms"]

    # 7. Train Random Forest
    models = {
        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=12,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        ),

        "Extra Trees": ExtraTreesRegressor(
            n_estimators=200,
            max_depth=12,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )
    }

    results = {}

    best_model = None
    best_model_name = None
    best_mae = float("inf")

    print("\nMODEL EVALUATION")
    print("=" * 55)

    # Baseline evaluation
    baseline_mae = mean_absolute_error(
        y_test, baseline_predictions
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_test, baseline_predictions)
    )

    baseline_r2 = r2_score(
        y_test, baseline_predictions
    )

    print("\nPrevious Latency Baseline")
    print("MAE:", round(baseline_mae, 4), "ms")
    print("RMSE:", round(baseline_rmse, 4), "ms")
    print("R2:", round(baseline_r2, 4))

    results["Previous Latency Baseline"] = {
        "MAE": float(baseline_mae),
        "RMSE": float(baseline_rmse),
        "R2": float(baseline_r2)
    }

    # Train ML models
    for name, model in models.items():

        print("\nTraining", name, "...")

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)

        rmse = np.sqrt(
            mean_squared_error(y_test, predictions)
        )

        r2 = r2_score(y_test, predictions)

        print("MAE:", round(mae, 4), "ms")
        print("RMSE:", round(rmse, 4), "ms")
        print("R2:", round(r2, 4))

        results[name] = {
            "MAE": float(mae),
            "RMSE": float(rmse),
            "R2": float(r2)
        }

        if mae < best_mae:
            best_mae = mae
            best_model = model
            best_model_name = name

    # 8. Save model
    joblib.dump(best_model, MODEL_FILE)

    # 9. Save evaluation report
    report = {
        "dataset": "RIPE Atlas historical measurements",
        "total_records": int(len(df)),
        "training_examples": int(len(X_train)),
        "testing_examples": int(len(X_test)),
        "features": FEATURES,
        "target": "average_latency_ms",
        "best_model": best_model_name,
        "results": results
    }

    with open(REPORT_FILE, "w") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 55)
    print("TRAINING COMPLETED!")
    print("=" * 55)

    print("Best ML model:", best_model_name)
    print("Model saved:", MODEL_FILE)
    print("Report saved:", REPORT_FILE)


if __name__ == "__main__":
    main()