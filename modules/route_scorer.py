def normalize_metric(routes, key, higher_is_better=True):
    """
    Convert metric values into scores between 0 and 100.
    """

    values = [route[key] for route in routes]

    minimum = min(values)
    maximum = max(values)

    scores = {}

    for route in routes:
        value = route[key]

        if maximum == minimum:
            score = 100

        elif higher_is_better:
            score = ((value - minimum) / (maximum - minimum)) * 100

        else:
            score = ((maximum - value) / (maximum - minimum)) * 100

        scores[route["name"]] = score

    return scores


def calculate_route_scores(routes):

    # Normalize all seven parameters
    cost_scores = normalize_metric(
        routes, "cost", False
    )

    latency_scores = normalize_metric(
        routes, "predicted_latency", False
    )

    bandwidth_scores = normalize_metric(
        routes, "bandwidth", True
    )

    packet_loss_scores = normalize_metric(
        routes, "packet_loss", False
    )

    jitter_scores = normalize_metric(
        routes, "jitter", False
    )

    reliability_scores = normalize_metric(
        routes, "availability", True
    )

    congestion_scores = normalize_metric(
        routes, "congestion", False
    )

    # Calculate weighted final score
    for route in routes:

        name = route["name"]

        final_score = (
            0.30 * cost_scores[name]
            + 0.20 * latency_scores[name]
            + 0.15 * bandwidth_scores[name]
            + 0.10 * packet_loss_scores[name]
            + 0.10 * jitter_scores[name]
            + 0.10 * reliability_scores[name]
            + 0.05 * congestion_scores[name]
        )

        route["route_score"] = round(final_score, 2)

    return routes