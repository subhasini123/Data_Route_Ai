import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Get project folder path
BASE_DIR = os.path.dirname(__file__)

# Load dataset
dataset_path = os.path.join(BASE_DIR, "network_dataset.csv")
data = pd.read_csv(dataset_path)

# Separate input features and target
X = data.drop("latency_ms", axis=1)
y = data["latency_ms"]

# Split dataset: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Create Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

# Make predictions
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5
r2 = r2_score(y_test, predictions)

print("Model Training Completed!")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nModel Evaluation:")
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

# Save trained model
model_path = os.path.join(BASE_DIR, "model.pkl")
joblib.dump(model, model_path)

print("\nTrained model saved successfully!")