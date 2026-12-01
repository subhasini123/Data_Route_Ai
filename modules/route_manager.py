import json
import os


def load_routes():

    # Get the project root directory
    base_dir = os.path.dirname(os.path.dirname(__file__))

    # Create the JSON file path
    file_path = os.path.join(base_dir, "data", "routes.json")

    # Open and read JSON file
    with open(file_path, "r") as file:

        data = json.load(file)

    return data["routes"]


# Test the function
if __name__ == "__main__":

    routes = load_routes()

    print("Available Cloud Routes:")

    for route in routes:
        print(route["name"])