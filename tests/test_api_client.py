import requests
import json


# The URL of our running service
url = "http://127.0.0.1:8000/v1/parse/datasheet"


# The data payload we want to send
payload = {
    "source_type": "url",
    "source_value": "https://www.ti.com/lit/ds/symlink/tps54331.pdf"
}


# The headers to specify that we are sending JSON
headers = {
    "Content-Type": "application/json"
}


print(f"Sending POST request to {url}...")


# Make the POST request
try:
    response = requests.post(url, headers=headers, data=json.dumps(payload))


    # Raise an exception if the request returned an error status code
    response.raise_for_status()


    # Print the successful response from the server
    print("\n--- Server Response (Success) ---")
    print(response.json())


except requests.exceptions.RequestException as e:
    print(f"\n--- Request Failed ---: {e}")


