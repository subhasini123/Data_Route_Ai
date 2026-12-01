def calculate_transfer_cost(volume_gb, cost_per_gb):

    # Check for negative values
    if volume_gb < 0 or cost_per_gb < 0:
        raise ValueError("Values cannot be negative")

    # Calculate total transfer cost
    total_cost = volume_gb * cost_per_gb

    return round(total_cost, 4)


# Test the function
if __name__ == "__main__":

    data_volume = 100
    price_per_gb = 0.09

    cost = calculate_transfer_cost(data_volume, price_per_gb)

    print("Data Volume:", data_volume, "GB")
    print("Cost Per GB: $", price_per_gb)
    print("Total Transfer Cost: $", cost)