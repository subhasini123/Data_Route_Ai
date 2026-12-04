def check_route_health(route):

    """
    Classifies a cloud route based on its network parameters.
    Uses configured demo metrics, not live network measurements.
    """

    if not route.get("enabled", True):
        return {
            "status": "Unavailable",
            "reasons": ["Route is disabled"],
            "is_healthy": False
        }

    latency = route.get("latency", 0)
    packet_loss = route.get("packet_loss", 0)
    availability = route.get("availability", 100)
    congestion = route.get("congestion", 0)

    reasons = []

    # Critical conditions
    if latency > 250:
        reasons.append("Very high latency")

    if packet_loss > 5:
        reasons.append("Critical packet loss")

    if availability < 95:
        reasons.append("Very low availability")

    if reasons:
        return {
            "status": "Unavailable",
            "reasons": reasons,
            "is_healthy": False
        }

    # Warning conditions
    if latency > 100:
        reasons.append("High latency")

    if packet_loss > 1:
        reasons.append("High packet loss")

    if availability < 99.5:
        reasons.append("Reduced availability")

    if congestion > 60:
        reasons.append("High congestion")

    if reasons:
        return {
            "status": "Degraded",
            "reasons": reasons,
            "is_healthy": False
        }

    return {
        "status": "Healthy",
        "reasons": ["All monitored parameters are within configured limits"],
        "is_healthy": True
    }


def monitor_routes(routes):

    results = []

    for route in routes:

        health = check_route_health(route)

        route_result = route.copy()
        route_result["health_status"] = health["status"]
        route_result["health_reasons"] = health["reasons"]
        route_result["is_healthy"] = health["is_healthy"]

        results.append(route_result)

    return results