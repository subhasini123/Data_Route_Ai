from modules.route_manager import load_routes
from modules.cost_calculator import calculate_transfer_cost


def optimize_routes(volume_gb, max_latency):

    # Load all available routes
    routes = load_routes()

    eligible_routes = []

    # Check each route
    for route in routes:

        if route["enabled"] and route["latency"] <= max_latency:

            cost = calculate_transfer_cost(
                volume_gb,
                route["cost_per_gb"]
            )

            route_result = {
                "name": route["name"],
                "cost": cost,
                "latency": route["latency"],
                "bandwidth": route["bandwidth"]
            }

            eligible_routes.append(route_result)

    # Check if any route is available
    if not eligible_routes:
        return None

    # Sort routes according to cost
    eligible_routes.sort(key=lambda route: route["cost"])

    # Select the cheapest route
    best_route = eligible_routes[0]

    return best_route


# Test the optimizer
if __name__ == "__main__":

    result = optimize_routes(100, 50)

    if result:

        print("Recommended Route:", result["name"])
        print("Estimated Cost: $", result["cost"])
        print("Latency:", result["latency"], "ms")

    else:
        print("No suitable route found!")