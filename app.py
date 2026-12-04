from modules.optimizer import optimize_routes
import math
import csv
import joblib
import pandas as pd

from pathlib import Path
from flask import Flask, request, jsonify, render_template




# ==========================================
# INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# DATASET AND MODEL PATHS
# ==========================================

DESTINATION_CSV = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "destination_comparison.csv"
)

HISTORICAL_DATA_PATH = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "live_network_data.csv"
)

HISTORICAL_MODEL_PATH = (
    BASE_DIR
    / "ml_model"
    / "historical_latency_model.pkl"
)


# ==========================================
# LOAD HISTORICAL ML MODEL
# ==========================================

historical_model = None

if HISTORICAL_MODEL_PATH.exists():

    try:
        historical_model = joblib.load(HISTORICAL_MODEL_PATH)
        print("Historical latency model loaded successfully.")

    except Exception:
        app.logger.exception("Unable to load historical ML model")

else:
    print("Historical latency model file not found.")


# ==========================================
# HOME ROUTE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# CLOUD ROUTE OPTIMIZATION API
# ==========================================

@app.route("/api/optimize", methods=["POST"])
def optimize():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Input data is required"
            }), 400

        volume_gb = float(data.get("volume_gb", 0))
        max_latency = float(data.get("max_latency", 0))

        source_cloud = str(
            data.get("source_cloud", "")
        ).strip()

        destination_cloud = str(
            data.get("destination_cloud", "")
        ).strip()

        allowed_clouds = [
            "AWS",
            "Microsoft Azure",
            "Google Cloud"
        ]

        if source_cloud not in allowed_clouds:
            return jsonify({
                "error": "Please select a valid source cloud"
            }), 400

        if destination_cloud not in allowed_clouds:
            return jsonify({
                "error": "Please select a valid destination cloud"
            }), 400

        if not math.isfinite(volume_gb) or not math.isfinite(max_latency):
            return jsonify({
                "error": "Inputs must be finite numbers"
            }), 400

        if volume_gb <= 0 or max_latency <= 0:
            return jsonify({
                "error": "Values must be greater than zero"
            }), 400
        print("SELECTED CLOUDS:", source_cloud, destination_cloud)
        print("OPTIMIZER FILE:", optimize_routes.__module__)

        # Pass selected clouds to optimizer
        result = optimize_routes(
            volume_gb,
            max_latency,
            source_cloud,
            destination_cloud
        )

        if result is None:
            return jsonify({
                "message": "No suitable route found for the selected clouds and latency limit."
            }), 200

        best = result["recommended_route"]

        response = {
            "recommended_route": best["name"],
            "source": best["source"],
            "destination": best["destination"],
            "estimated_cost": best["cost"],
            "predicted_latency": best["predicted_latency"],
            "bandwidth": best["bandwidth"],
            "route_score": best["route_score"],
            "transfer_time": best["transfer_time"],
            "all_routes": result["all_routes"]
        }

        return jsonify(response), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Route optimization failed")

        return jsonify({
            "error": "An internal server error occurred"
        }), 500


# ==========================================
# DESTINATION PERFORMANCE API
# ==========================================

@app.route("/api/destination-performance", methods=["GET"])
def destination_performance():

    try:

        if not DESTINATION_CSV.exists():

            return jsonify({
                "error": "Destination comparison dataset not found.",
                "expected_file": str(DESTINATION_CSV)
            }), 404

        destinations = []

        with open(
            DESTINATION_CSV,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            required_columns = {
                "destination",
                "total_measurements",
                "average_latency",
                "minimum_latency",
                "maximum_latency"
            }

            if not required_columns.issubset(reader.fieldnames or []):

                return jsonify({
                    "error": "CSV columns are missing or incorrect."
                }), 400

            for row in reader:

                destinations.append({

                    "destination": row["destination"],

                    "total_measurements": int(
                        row["total_measurements"]
                    ),

                    "average_latency": float(
                        row["average_latency"]
                    ),

                    "minimum_latency": float(
                        row["minimum_latency"]
                    ),

                    "maximum_latency": float(
                        row["maximum_latency"]
                    )
                })

        if not destinations:

            return jsonify({
                "error": "No destination records found."
            }), 404

        destinations.sort(
            key=lambda item: item["average_latency"]
        )

        return jsonify({

            "success": True,

            "total_destinations": len(destinations),

            "total_measurements": sum(
                item["total_measurements"]
                for item in destinations
            ),

            "best_latency_destination": destinations[0]["destination"],

            "destinations": destinations,

            "data_source": "Processed destination comparison CSV",

            "measurement_note": (
                "These are DNS destination measurements, "
                "not direct cloud-to-cloud latency measurements."
            )

        }), 200

    except (ValueError, TypeError, KeyError):

        app.logger.exception("Invalid destination dataset")

        return jsonify({
            "error": "Invalid data found in destination CSV."
        }), 500

    except Exception:

        app.logger.exception(
            "Destination performance API failed"
        )

        return jsonify({
            "error": "Unable to load destination performance data."
        }), 500


# ==========================================
# SINGLE HISTORICAL LATENCY PREDICTION API
# ==========================================

@app.route("/api/predict-latency", methods=["POST"])
def predict_latency():

    try:

        if historical_model is None:

            return jsonify({
                "success": False,
                "error": "Historical ML model is not loaded."
            }), 503

        data = request.get_json()

        if not data:

            return jsonify({
                "error": "Input data is required."
            }), 400

        previous_latency = float(
            data.get("previous_latency_ms", 0)
        )

        time_gap = float(
            data.get("time_gap_minutes", 0)
        )

        previous_hour = int(
            data.get("previous_hour", 0)
        )

        if not all(math.isfinite(x) for x in [
            previous_latency,
            time_gap
        ]):

            return jsonify({
                "error": "Inputs must be finite numbers."
            }), 400

        if previous_latency < 0 or time_gap < 0:

            return jsonify({
                "error": "Latency and time gap cannot be negative."
            }), 400

        if previous_hour < 0 or previous_hour > 23:

            return jsonify({
                "error": "Previous hour must be between 0 and 23."
            }), 400

        input_data = pd.DataFrame([{

            "previous_latency_ms": previous_latency,
            "time_gap_minutes": time_gap,
            "previous_hour": previous_hour

        }])

        prediction = historical_model.predict(input_data)[0]

        return jsonify({

            "success": True,

            "predicted_latency_ms": round(
                float(prediction), 3
            ),

            "model": "Extra Trees",

            "data_source": "RIPE Atlas historical measurements"

        }), 200

    except (ValueError, TypeError):

        return jsonify({
            "error": "Please provide valid numeric inputs."
        }), 400

    except Exception:

        app.logger.exception("Historical latency prediction failed")

        return jsonify({
            "error": "Unable to predict latency."
        }), 500


# ==========================================
# HISTORICAL PREDICTIONS API
# ==========================================

@app.route("/api/historical-predictions", methods=["GET"])
def historical_predictions():

    try:

        if historical_model is None:

            return jsonify({
                "success": False,
                "error": "Historical ML model is not loaded."
            }), 503

        if not HISTORICAL_DATA_PATH.exists():

            return jsonify({
                "success": False,
                "error": "Historical dataset not found.",
                "expected_file": str(HISTORICAL_DATA_PATH)
            }), 404

        df = pd.read_csv(HISTORICAL_DATA_PATH)

        required_columns = {
            "probe_id",
            "destination_ip",
            "timestamp",
            "average_latency_ms"
        }

        if not required_columns.issubset(df.columns):

            return jsonify({
                "success": False,
                "error": "Required columns are missing from dataset."
            }), 400

        # Convert timestamps
        numeric_timestamp = pd.to_numeric(
            df["timestamp"],
            errors="coerce"
        )

        if numeric_timestamp.notna().all():

            df["parsed_timestamp"] = pd.to_datetime(
                numeric_timestamp,
                unit="s",
                utc=True,
                errors="coerce"
            )

        else:

            df["parsed_timestamp"] = pd.to_datetime(
                df["timestamp"],
                utc=True,
                errors="coerce"
            )

        df["average_latency_ms"] = pd.to_numeric(
            df["average_latency_ms"],
            errors="coerce"
        )

        df = df.dropna(
            subset=[
                "probe_id",
                "destination_ip",
                "parsed_timestamp",
                "average_latency_ms"
            ]
        )

        df = df.sort_values("parsed_timestamp")

        # Generate previous measurement features
        df["previous_latency_ms"] = (
            df.groupby(
                ["probe_id", "destination_ip"]
            )["average_latency_ms"].shift(1)
        )

        df["previous_timestamp"] = (
            df.groupby(
                ["probe_id", "destination_ip"]
            )["parsed_timestamp"].shift(1)
        )

        df["time_gap_minutes"] = (
            df["parsed_timestamp"] -
            df["previous_timestamp"]
        ).dt.total_seconds() / 60

        df["previous_hour"] = (
            df["previous_timestamp"].dt.hour
        )

        records = df.dropna(
            subset=[
                "previous_latency_ms",
                "time_gap_minutes",
                "previous_hour"
            ]
        ).copy()

        if records.empty:

            return jsonify({
                "success": True,
                "total_predictions": 0,
                "predictions": [],
                "message": "No repeated historical measurements found."
            }), 200

        feature_columns = [
            "previous_latency_ms",
            "time_gap_minutes",
            "previous_hour"
        ]

        X = records[feature_columns]

        predictions = historical_model.predict(X)

        records["predicted_latency_ms"] = predictions

        records["prediction_error_ms"] = (
            records["predicted_latency_ms"] -
            records["average_latency_ms"]
        ).abs()

        records = records.sort_values(
            "parsed_timestamp",
            ascending=False
        )

        output = []

        for _, row in records.head(100).iterrows():

            output.append({

                "probe_id": str(row["probe_id"]),

                "destination_ip": str(
                    row["destination_ip"]
                ),

                "previous_latency_ms": round(
                    float(row["previous_latency_ms"]), 3
                ),

                "predicted_latency_ms": round(
                    float(row["predicted_latency_ms"]), 3
                ),

                "actual_latency_ms": round(
                    float(row["average_latency_ms"]), 3
                ),

                "prediction_error_ms": round(
                    float(row["prediction_error_ms"]), 3
                ),

                "timestamp": row[
                    "parsed_timestamp"
                ].isoformat()
            })

        return jsonify({

            "success": True,

            "total_predictions": len(records),

            "predictions": output,

            "model": "Extra Trees",

            "data_source": "RIPE Atlas historical measurements",

            "note": (
                "These are predictions generated from historical "
                "records and compared with their recorded values. "
                "They are not live forecasts or independent "
                "validation results."
            )

        }), 200

    except Exception:

        app.logger.exception(
            "Historical predictions API failed"
        )

        return jsonify({
            "success": False,
            "error": "Unable to generate historical predictions."
        }), 500


# ==========================================
# RUN FLASK APPLICATION
# IMPORTANT: KEEP THIS AT THE VERY END
# ==========================================

if __name__ == "__main__":

    print("\nDataRoute AI server starting...")
    print("Registered API routes:")

    for rule in app.url_map.iter_rules():
        print(rule)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )