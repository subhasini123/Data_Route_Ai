import math
import csv
from pathlib import Path

from flask import Flask, request, jsonify, render_template

from modules.optimizer import optimize_routes


# Initialize Flask application
app = Flask(__name__)

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Actual processed dataset location
DESTINATION_CSV = (
    BASE_DIR
    / "data"
    / "network_dataset"
    / "processed"
    / "destination_comparison.csv"
)


# Home route - Display dashboard
@app.route("/")
def home():
    return render_template("index.html")


# API route - Optimize cloud routes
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

        if not math.isfinite(volume_gb) or not math.isfinite(max_latency):
            return jsonify({
                "error": "Inputs must be finite numbers"
            }), 400

        if volume_gb <= 0 or max_latency <= 0:
            return jsonify({
                "error": "Values must be greater than zero"
            }), 400

        result = optimize_routes(volume_gb, max_latency)

        if result is None:
            return jsonify({
                "message": "No suitable route found!"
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

    except (ValueError, TypeError):
        return jsonify({
            "error": "Please enter valid numeric values"
        }), 400

    except Exception:
        app.logger.exception("Route optimization failed")

        return jsonify({
            "error": "An internal server error occurred"
        }), 500


# API route - Real collected destination performance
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

        # Sort by average latency (lowest first)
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


# Run Flask application
if __name__ == "__main__":
    app.run(debug=True)