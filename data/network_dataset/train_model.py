import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor
)

from sklearn.dummy import DummyRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "multi_destination_data.csv"
)

MODEL_PATH = (
    BASE_DIR
    / "ml_model"
    / "dns_latency_model.pkl"
)

EVALUATION_PATH = (
    BASE_DIR
    / "ml_model"
    / "model_evaluation.json"
)


# =========================================
# 2. LOAD DATASET
# =========================================

print("\n======================================")
print("DATAROUTE AI - ML MODEL TRAINING")
print("======================================")

print("\nLoading actual network dataset...")

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

data = pd.read_csv(DATA_PATH)

print("\nDataset loaded successfully!")

print("Dataset path:", DATA_PATH)
print("Total records:", len(data))
print("Total columns:", len(data.columns))


# =========================================
# 3. VALIDATE DATASET
# =========================================

required_columns = [
    "destination",
    "probe_id",
    "average_latency_ms",
    "measurement_time_utc"
]

for column in required_columns:

    if column not in data.columns:
        raise ValueError(
            f"Missing required column: {column}"
        )

print("\nDataset validation successful!")


# =========================================
# 4. DATA PREPROCESSING
# =========================================

print("\nPreprocessing dataset...")

data["measurement_time_utc"] = pd.to_datetime(
    data["measurement_time_utc"],
    utc=True,
    errors="coerce"
)

data["average_latency_ms"] = pd.to_numeric(
    data["average_latency_ms"],
    errors="coerce"
)

# Extract time-based features
data["hour"] = (
    data["measurement_time_utc"].dt.hour
)

data["day_of_week"] = (
    data["measurement_time_utc"].dt.dayofweek
)

# Remove rows with missing required values
data = data.dropna(
    subset=[
        "destination",
        "probe_id",
        "average_latency_ms",
        "hour",
        "day_of_week"
    ]
)

# Remove invalid negative latency
data = data[
    data["average_latency_ms"] >= 0
]

print("Records after preprocessing:", len(data))

print(
    "Unique destinations:",
    data["destination"].nunique()
)

print(
    "Unique probes:",
    data["probe_id"].nunique()
)


# =========================================
# 5. SELECT FEATURES AND TARGET
# =========================================

# Input features
X = data[
    [
        "destination",
        "hour",
        "day_of_week"
    ]
]

# Target variable
y = data["average_latency_ms"]

# Probe ID is used for splitting only
groups = data["probe_id"]


# =========================================
# 6. TRAIN TEST SPLIT
# =========================================

print("\nSplitting dataset into training and testing...")

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_index, test_index = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_index]
X_test = X.iloc[test_index]

y_train = y.iloc[train_index]
y_test = y.iloc[test_index]

train_probes = set(
    groups.iloc[train_index]
)

test_probes = set(
    groups.iloc[test_index]
)

overlapping_probes = train_probes.intersection(
    test_probes
)

print("\nData splitting completed!")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("Training probes:", len(train_probes))
print("Testing probes:", len(test_probes))

print("Overlapping probes:", len(overlapping_probes))

if len(overlapping_probes) > 0:
    raise ValueError(
        "Probe overlap detected. Check data splitting."
    )


# =========================================
# 7. DEFINE PREPROCESSING
# =========================================

def create_pipeline(model):

    preprocessor = ColumnTransformer(
        transformers=[

            (
                "destination",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                ["destination"]
            ),

            (
                "numeric",
                "passthrough",
                [
                    "hour",
                    "day_of_week"
                ]
            )
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ]
    )

    return pipeline


# =========================================
# 8. DEFINE ML MODELS
# =========================================

models = {

    "Dummy Baseline": DummyRegressor(
        strategy="mean"
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=150,
        max_depth=20,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=150,
        max_depth=20,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

}


# =========================================
# 9. TRAIN AND EVALUATE
# =========================================

print("\n======================================")
print("STARTING MODEL TRAINING")
print("======================================")

results = {}

best_model = None
best_model_name = None
best_mae = float("inf")

for name, algorithm in models.items():

    print(f"\nTraining {name}...")

    pipeline = create_pipeline(algorithm)

    pipeline.fit(
        X_train,
        y_train
    )

    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test,
            predictions
        )
    )

    r2 = r2_score(
        y_test,
        predictions
    )

    results[name] = {

        "MAE": round(float(mae), 4),

        "RMSE": round(float(rmse), 4),

        "R2_Score": round(float(r2), 4)

    }

    print("\nModel:", name)
    print("MAE:", round(mae, 4), "ms")
    print("RMSE:", round(rmse, 4), "ms")
    print("R2 Score:", round(r2, 4))

    print("--------------------------------------")

    # Do not save the baseline as the final ML model
    if name != "Dummy Baseline" and mae < best_mae:

        best_mae = mae
        best_model = pipeline
        best_model_name = name


# =========================================
# 10. SAVE BEST MODEL
# =========================================

print("\nSaving trained model...")

joblib.dump(
    best_model,
    MODEL_PATH
)

print("Best model:", best_model_name)
print("Saved model:", MODEL_PATH)


# =========================================
# 11. SAVE EVALUATION REPORT
# =========================================

evaluation = {

    "project": "DataRoute AI",

    "dataset": "multi_destination_data.csv",

    "total_records": int(len(data)),

    "training_records": int(len(X_train)),

    "testing_records": int(len(X_test)),

    "unique_probes": int(groups.nunique()),

    "unique_destinations": int(
        data["destination"].nunique()
    ),

    "overlapping_probes": int(
        len(overlapping_probes)
    ),

    "best_model": best_model_name,

    "model_results": results,

    "input_features": [
        "destination",
        "hour",
        "day_of_week"
    ],

    "target": "average_latency_ms"

}

with open(
    EVALUATION_PATH,
    "w"
) as file:

    json.dump(
        evaluation,
        file,
        indent=4
    )


# =========================================
# 12. FINAL RESULTS
# =========================================

print("\n======================================")
print("MODEL TRAINING COMPLETED!")
print("======================================")

print("Dataset records:", len(data))

print("Training records:", len(X_train))

print("Testing records:", len(X_test))

print("Best model:", best_model_name)

print("Best MAE:", round(best_mae, 4), "ms")

print("\nModel Evaluation:")

for name, metrics in results.items():

    print("\n", name)

    print("MAE:", metrics["MAE"])

    print("RMSE:", metrics["RMSE"])

    print("R2 Score:", metrics["R2_Score"])


print("\nTrained model saved successfully!")

print("Model file:", MODEL_PATH)

print("Evaluation report:", EVALUATION_PATH)

print("\n======================================")
