from modules.route_manager import load_routes
from modules.cost_calculator import calculate_transfer_cost
from modules.route_scorer import calculate_route_scores
from ml_model.predict import predict_latency


def optimize_routes(volume_gb, max_latency):

    # Load available cloud routes
    routes = load_routes()

    eligible_routes = []

    # Check each route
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
                "availability": route["availability"],
                "packet_loss": route["packet_loss"],
                "jitter": route["jitter"],
                "congestion": route["congestion"]
            }

            eligible_routes.append(route_result)

    # Check if any eligible route exists
    if not eligible_routes:
        return None

    # Calculate multi-criteria scores
    scored_routes = calculate_route_scores(eligible_routes)

    # Highest score means best-ranked route
    scored_routes.sort(
        key=lambda route: route["route_score"],
        reverse=True
    )

    return scored_routes[0]


if __name__ == "__main__":

    result = optimize_routes(100, 50)

    if result:

        print("\n===== DataRoute AI Recommendation =====")

        print("Recommended Route:", result["name"])
        print("Source:", result["source"])
        print("Destination:", result["destination"])
        print("Estimated Cost: $", result["cost"])
        print("Predicted Latency:", result["predicted_latency"], "ms")
        print("Bandwidth:", result["bandwidth"], "Mbps")
        print("Final Route Score:", result["route_score"], "/ 100")

    else:
        print("No suitable route found!")