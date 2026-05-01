# test_api.py
# A dedicated script to reliably test the running FastAPI service endpoint.


import httpx
import json
import sys


def test_endpoint():
    """Sends a POST request to the /v1/parse/datasheet endpoint."""
    url = "http://127.0.0.1:8000/v1/parse/datasheet"
    headers = {"Content-Type": "application/json"}
    data = {
        "source_type": "url",
        "source_value": "https://www.ti.com/lit/ds/symlink/tps54331.pdf",
        "mpn": "TPS54331DDA"
    }


    try:
        print(f"--- Sending POST request to {url} ---")
        response = httpx.post(url, headers=headers, json=data, timeout=5.0)
        response.raise_for_status() # Raise an exception for 4xx/5xx responses
       
        print("--- Server Response --- ")
        print(response.json())
        print("\n--- Test PASSED: The API endpoint is working correctly. ---")
       
    except httpx.ConnectError as e:
        print(f"--- Test FAILED: Connection Error. Is the server running? ---", file=sys.stderr)
        print(e, file=sys.stderr)
        sys.exit(1)
    except httpx.HTTPStatusError as e:
        print(f"--- Test FAILED: HTTP Status Error --- ", file=sys.stderr)
        print(f"Status code: {e.response.status_code}", file=sys.stderr)
        print(f"Response body: {e.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"--- Test FAILED: An unexpected error occurred --- ", file=sys.stderr)
        print(e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    test_endpoint()
