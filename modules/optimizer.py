from modules.route_manager import load_routes
from modules.cost_calculator import calculate_transfer_cost
from modules.route_scorer import calculate_route_scores
from modules.transfer_estimator import estimate_transfer_time
from ml_model.predict import predict_latency


def optimize_routes(volume_gb, max_latency):

    if volume_gb <= 0 or max_latency <= 0:
        raise ValueError("Inputs must be greater than zero")

    routes = load_routes()
    eligible_routes = []

    for route in routes:

        if not route["enabled"]:
            continue

        predicted_latency = predict_latency(
            distance=route["distance_km"],
            bandwidth=route["bandwidth"],
            congestion=route["congestion"],
            packet_loss=route["packet_loss"],
            jitter=route["jitter"],
            reliability=route["availability"]
        )

        if predicted_latency <= max_latency:

            cost = calculate_transfer_cost(
                volume_gb,
                route["cost_per_gb"]
            )

            transfer_time = estimate_transfer_time(
                volume_gb,
                route["bandwidth"]
            )

            route_result = {
                "name": route["name"],
                "source": route["source"],
                "destination": route["destination"],
                "cost": cost,
                "predicted_latency": predicted_latency,
                "bandwidth": route["bandwidth"],
                "availability": route["availability"],
                "packet_loss": route["packet_loss"],
                "jitter": route["jitter"],
                "congestion": route["congestion"],
                "transfer_time": transfer_time
            }

            eligible_routes.append(route_result)

    if not eligible_routes:
        return None

    scored_routes = calculate_route_scores(eligible_routes)

    scored_routes.sort(
        key=lambda route: route["route_score"],
        reverse=True
    )

    return {
        "recommended_route": scored_routes[0],
        "all_routes": scored_routes
    }


if __name__ == "__main__":

    result = optimize_routes(100, 50)

    if result:

        print("\nRecommended Route:")
        print(result["recommended_route"]["name"])

        print("\nAll Eligible Routes:")

        for route in result["all_routes"]:
            print(
                route["name"],
                "| Score:",
                route["route_score"]
            )

    else:
        print("No suitable route found!")