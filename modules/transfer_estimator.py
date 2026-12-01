def estimate_transfer_time(data_size_gb, bandwidth_mbps):

    if data_size_gb <= 0:
        raise ValueError("Data size must be greater than zero")

    if bandwidth_mbps <= 0:
        raise ValueError("Bandwidth must be greater than zero")

    # Convert GB to megabits and calculate seconds
    transfer_time_seconds = (
        data_size_gb * 8000
    ) / bandwidth_mbps

    hours = int(transfer_time_seconds // 3600)
    minutes = int((transfer_time_seconds % 3600) // 60)
    seconds = round(transfer_time_seconds % 60)

    return {
        "seconds": round(transfer_time_seconds, 2),
        "hours": hours,
        "minutes": minutes,
        "remaining_seconds": seconds
    }


if __name__ == "__main__":

    data_size = 100
    bandwidth = 200

    result = estimate_transfer_time(data_size, bandwidth)

    print("Data Size:", data_size, "GB")
    print("Bandwidth:", bandwidth, "Mbps")

    print("Estimated Transfer Time:")
    print(result["hours"], "Hours")
    print(result["minutes"], "Minutes")
    print(result["remaining_seconds"], "Seconds")