from modules.route_manager import load_routes
from modules.cost_calculator import calculate_transfer_cost
from ml_model.predict import predict_latency


def optimize_routes(volume_gb, max_latency):

    # Load all available cloud routes
    routes = load_routes()

    eligible_routes = []

    # Check every route
    for route in routes:

        if not route["enabled"]:
            continue

        # Predict latency using trained ML model
        predicted_latency = predict_latency(
            distance=route["distance_km"],
            bandwidth=route["bandwidth"],
            congestion=route["congestion"],
            packet_loss=route["packet_loss"],
            jitter=route["jitter"],
            reliability=route["availability"]
        )

        # Apply latency constraint
        if predicted_latency <= max_latency:

            # Calculate transfer cost
            cost = calculate_transfer_cost(
                volume_gb,
                route["cost_per_gb"]
            )

            route_result = {
                "name": route["name"],
                "source": route["source"],
                "destination": route["destination"],
                "cost": cost,
                "predicted_latency": predicted_latency,
                "original_latency": route["latency"],
                "bandwidth": route["bandwidth"],
                "availability": route["availability"]
            }

            eligible_routes.append(route_result)

    # No suitable route found
    if not eligible_routes:
        return None

    # Sort routes by cost
    eligible_routes.sort(key=lambda route: route["cost"])

    # Select cheapest eligible route
    best_route = eligible_routes[0]

    return best_route


if __name__ == "__main__":

    result = optimize_routes(100, 50)

    if result:

        print("\n===== DataRoute AI Recommendation =====")

        print("Recommended Route:", result["name"])
        print("Source:", result["source"])
        print("Destination:", result["destination"])
        print("Estimated Cost: $", result["cost"])
        print("Predicted Latency:", result["predicted_latency"], "ms")
        print("Original Latency:", result["original_latency"], "ms")
        print("Bandwidth:", result["bandwidth"], "Mbps")

    else:
        print("No suitable route found!")