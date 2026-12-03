import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# =====================================
# 1. PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR / "data" / "network_dataset"
    / "processed" / "multi_destination_data.csv"
)

MODEL_PATH = BASE_DIR / "ml_model" / "dns_latency_improved_model.pkl"

REPORT_PATH = BASE_DIR / "ml_model" / "improved_model_evaluation.json"


# =====================================
# 2. LOAD DATA
# =====================================

print("\nDATAROUTE AI - IMPROVED ML TRAINING")

df = pd.read_csv(DATA_PATH)

print("Total records:", len(df))


# =====================================
# 3. PREPROCESSING
# =====================================

df["measurement_time_utc"] = pd.to_datetime(
    df["measurement_time_utc"],
    utc=True,
    errors="coerce"
)

df["average_latency_ms"] = pd.to_numeric(
    df["average_latency_ms"],
    errors="coerce"
)

df["hour"] = df["measurement_time_utc"].dt.hour

df["day_of_week"] = df["measurement_time_utc"].dt.dayofweek

df = df.dropna(
    subset=[
        "destination",
        "probe_id",
        "average_latency_ms",
        "hour",
        "day_of_week"
    ]
)

df = df[df["average_latency_ms"] >= 0].copy()

print("Records after cleaning:", len(df))


# =====================================
# 4. FEATURES AND TARGET
# =====================================

X = df[
    ["destination", "hour", "day_of_week"]
]

# Log transform target
y = np.log1p(df["average_latency_ms"])

groups = df["probe_id"]


# =====================================
# 5. GROUP TRAIN TEST SPLIT
# =====================================

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

y_train = y.iloc[train_idx]
y_test = y.iloc[test_idx]

actual_latency = df["average_latency_ms"].iloc[test_idx]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

print(
    "Overlapping probes:",
    len(
        set(groups.iloc[train_idx])
        & set(groups.iloc[test_idx])
    )
)


# =====================================
# 6. DEFINE MODELS
# =====================================

models = {

    "Dummy Baseline": DummyRegressor(
        strategy="mean"
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

}


# =====================================
# 7. PREPROCESSOR
# =====================================

def create_pipeline(model):

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "destination",
                OneHotEncoder(handle_unknown="ignore"),
                ["destination"]
            ),
            (
                "numeric",
                "passthrough",
                ["hour", "day_of_week"]
            )
        ]
    )

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ]
    )


# =====================================
# 8. TRAIN AND EVALUATE
# =====================================

results = {}

best_model = None
best_name = None
best_mae = float("inf")

for name, algorithm in models.items():

    print("\nTraining:", name)

    pipeline = create_pipeline(algorithm)

    pipeline.fit(X_train, y_train)

    log_predictions = pipeline.predict(X_test)

    # Convert predictions back to milliseconds
    predictions = np.expm1(log_predictions)

    # Keep predicted latency non-negative
    predictions = np.maximum(predictions, 0)

    mae = mean_absolute_error(
        actual_latency,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            actual_latency,
            predictions
        )
    )

    r2 = r2_score(
        actual_latency,
        predictions
    )

    results[name] = {
        "MAE": round(float(mae), 4),
        "RMSE": round(float(rmse), 4),
        "R2_Score": round(float(r2), 4)
    }

    print("MAE:", round(mae, 4), "ms")
    print("RMSE:", round(rmse, 4), "ms")
    print("R2 Score:", round(r2, 4))

    if name != "Dummy Baseline" and mae < best_mae:

        best_mae = mae
        best_model = pipeline
        best_name = name


# =====================================
# 9. SAVE MODEL
# =====================================

joblib.dump(best_model, MODEL_PATH)

print("\nBest Model:", best_name)

print("Model saved:", MODEL_PATH)


# =====================================
# 10. SAVE EVALUATION
# =====================================

report = {
    "dataset": "multi_destination_data.csv",
    "records": int(len(df)),
    "training_records": int(len(X_train)),
    "testing_records": int(len(X_test)),
    "target_transformation": "log1p",
    "best_model": best_name,
    "results": results,
    "features": [
        "destination",
        "hour",
        "day_of_week"
    ],
    "target": "average_latency_ms"
}

with open(REPORT_PATH, "w") as file:
    json.dump(report, file, indent=4)


# =====================================
# 11. FINAL OUTPUT
# =====================================

print("\n===================================")
print("IMPROVED MODEL TRAINING COMPLETED")
print("===================================")

for name, metrics in results.items():

    print("\n", name)

    print("MAE:", metrics["MAE"])

    print("RMSE:", metrics["RMSE"])

    print("R2:", metrics["R2_Score"])

print("\nBest model:", best_name)

print("Evaluation report:", REPORT_PATH)

print("\nTraining completed successfully!")