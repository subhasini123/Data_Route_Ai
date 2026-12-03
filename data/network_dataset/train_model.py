import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ---------------------------------
# 1. PATH CONFIGURATION
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "processed" / "min_ping_clean.csv"

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_FILE = MODEL_DIR / "latency_model.pkl"


# ---------------------------------
# 2. LOAD DATASET
# ---------------------------------

print("\nDATA ROUTE AI - ML MODEL TRAINING")
print("=" * 55)

df = pd.read_csv(DATA_FILE)

print("\nDataset loaded successfully!")
print("Dataset shape:", df.shape)


# ---------------------------------
# 3. SELECT FEATURES AND TARGET
# ---------------------------------

features = [
    "provider",
    "country",
    "continent",
    "home",
    "datacenter"
]

target = "latency_ms"

X = df[features].copy()
y = df[target].copy()

groups = df["hostname"]

categorical_features = [
    "provider",
    "country",
    "continent"
]

numerical_features = [
    "home",
    "datacenter"
]


# ---------------------------------
# 4. TRAIN-TEST SPLIT
# ---------------------------------

# Keep the same hostname records in one group.
# This reduces hostname-related data leakage.

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_indices, test_indices = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_indices]
X_test = X.iloc[test_indices]

y_train = y.iloc[train_indices]
y_test = y.iloc[test_indices]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

print(
    "Train/test hostname overlap:",
    len(
        set(groups.iloc[train_indices])
        & set(groups.iloc[test_indices])
    )
)


# ---------------------------------
# 5. PREPROCESSING
# ---------------------------------

preprocessor = ColumnTransformer(

    transformers=[

        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),

        (
            "numerical",
            "passthrough",
            numerical_features
        )

    ]
)


# ---------------------------------
# 6. BASELINE MODEL
# ---------------------------------

baseline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", DummyRegressor(strategy="median"))
    ]
)

baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)


# ---------------------------------
# 7. RANDOM FOREST MODEL
# ---------------------------------

model = Pipeline(

    steps=[

        ("preprocessor", preprocessor),

        (
            "model",
            RandomForestRegressor(
                n_estimators=150,
                max_depth=15,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        )

    ]
)


print("\nTraining Random Forest Model...")

model.fit(X_train, y_train)

print("Training completed!")


# ---------------------------------
# 8. PREDICTIONS
# ---------------------------------

predictions = model.predict(X_test)


# ---------------------------------
# 9. MODEL EVALUATION
# ---------------------------------

def evaluate_model(actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = mean_squared_error(
        actual,
        predicted
    ) ** 0.5

    r2 = r2_score(actual, predicted)

    print(f"MAE:  {mae:.4f} ms")
    print(f"RMSE: {rmse:.4f} ms")
    print(f"R2 Score: {r2:.4f}")

    return mae, rmse, r2


print("\nBASELINE MODEL RESULTS")
print("-" * 40)

baseline_metrics = evaluate_model(
    y_test,
    baseline_predictions
)


print("\nRANDOM FOREST RESULTS")
print("-" * 40)

model_metrics = evaluate_model(
    y_test,
    predictions
)


# ---------------------------------
# 10. SAVE MODEL
# ---------------------------------

joblib.dump(model, MODEL_FILE)

print("\nModel saved successfully!")

print("Model location:", MODEL_FILE)

print("\nMODEL TRAINING COMPLETED!")
print("=" * 55)