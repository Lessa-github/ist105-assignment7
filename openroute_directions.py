import requests
import json

# --- Part 3: API Variables ---
# API URLs
directions_api = "https://api.openrouteservice.org/v2/directions/driving-car"
geocode_api = "https://api.openrouteservice.org/geocode/search?"

# Paste your API key here
key = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjExZmFhMzE0ODI3YzQxMDY4OWFhNDlkYmE1ZDhkZTQ3IiwiaCI6Im11cm11cjY0In0="  # Replace with your actual API token


# --- Part 5: Geocoding Function ---
def geocode_address(address):
    """Converts a text address (e.g., 'Berlin, Germany') into [longitude, latitude] coordinates."""

    # Build the full URL for the geocoding API
    url = f"{geocode_api}api_key={key}&text={address}"

    # Make the GET request
    response = requests.get(url)

    # Check if the request was successful (code 200)
    if response.status_code == 200:
        json_data = response.json()

        # Check if the API found any results ('features')
        if json_data["features"]:
            # Get the coordinates from the first result
            coords = json_data["features"][0]["geometry"]["coordinates"]

            # Debugging: Print the found coordinates
            print(f"Geocoded coordinates for '{address}': {coords}")

            # Simple coordinate validation (Latitude -90 to 90, Longitude -180 to 180)
            if -90 <= coords[1] <= 90 and -180 <= coords[0] <= 180:
                return coords
            else:
                print(f"Error: Invalid coordinates for address '{address}'")
                return None
        else:
            # If 'features' is empty, no results were found
            print(f"Error: No results found for address '{address}'")
            return None
    else:
        # If the response is not 200, print the API error
        print(f"Error: {response.status_code} - {response.text}")
        return None


# --- Part 4: Main Application Loop ---
while True:
    # Ask the user for the starting location
    orig = input("Starting Location: ")
    # Add the "quit" feature
    if orig == "quit" or orig == "q":
        break

    # Ask the user for the destination
    dest = input("Destination: ")
    # Add the "quit" feature
    if dest == "quit" or dest == "q":
        break

    print("\nGeocoding addresses...")

    # --- Part 6: Get Coordinates and Make POST Request ---

    # Geocode the origin and destination addresses
    orig_coords = geocode_address(orig)
    dest_coords = geocode_address(dest)

    # Check if geocoding failed for either address
    if not orig_coords or not dest_coords:
        print("Unable to geocode one or both addresses. Please try again.\n")
        # Go back to the start of the loop
        continue

    # Build the request body in JSON format
    body = {
        "coordinates": [orig_coords, dest_coords]
    }

    # Define the headers for the request
    # ORS API expects the key as 'Authorization'
    headers = {
        "Authorization": key,
        "Content-Type": "application/json"
    }

    print("Getting directions...")
    # Make the POST request to the directions API
    response = requests.post(directions_api, headers=headers, json=body)

    # Debugging: Print the full JSON response
    # print(response.json()) 


    # --- Part 7: Parse and Display Information ---

    # Check if the directions request was successful
    if response.status_code == 200:
        json_data = response.json()

        # Check if the response contains 'routes' and is not empty
        if 'routes' in json_data and json_data['routes']:
            # Get the first route from the list
            route = json_data['routes'][0]

            # Check if the route contains 'segments'
            if 'segments' in route and route['segments']:
                # Get the first segment
                segment = route['segments'][0]

                print("\nAPI Status: Successful route call.\n")
                print("=============================================")
                print(f"Directions from {orig} to {dest}")

                # Extract duration and distance
                duration = segment.get('duration', 'N/A') # .get() avoids errors if the key doesn't exist
                distance = segment.get('distance', 'N/A')

                print(f"Trip Duration: {duration} seconds")
                print(f"Distance: {distance} meters")
                print("=============================================")

                # Extract and print step-by-step directions
                if 'steps' in segment:
                    for step in segment['steps']:
                        instruction = step.get('instruction', 'N/A')
                        step_distance = step.get('distance', 'N/A')
                        print(f"{instruction} ({step_distance} meters)")
                else:
                    print("No step-by-step directions available.")

                print("=============================================\n")

            else:
                print("Error: No segments found in the route.")
        else:
            # This can happen if a route is impossible (e.g., continent to continent)
            print("Error: No routes found in the response.")
    else:
        # If the response is not 200, print the error
        print(f"Error: {response.status_code} - {response.text}")

print("Application closed.")
