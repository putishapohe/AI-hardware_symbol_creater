
import httpx
import json

CLIENT_ID = "1OiqEqG1RGn0Ky6Z8bBA9eMruquBsqccGahfKB9AiXJmLZiy"
CLIENT_SECRET = "vBAzZjypetXNDfbaGTaSnGDFkbdRsR1D37fdDKP1Ru6a3SInvExVeHxtVb5OM1r1"
TOKEN_URL = "https://api.digikey.com/v1/oauth/token"

def verify_token_acquisition():
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    
    print("--- Attempting to get Access Token from Digi-Key ---")
    try:
        with httpx.Client() as client:
            response = client.post(TOKEN_URL, data=data, headers=headers)
            
            print(f"Status Code: {response.status_code}")
            print("--- Response Body ---")
            try:
                # Try to pretty-print if it's JSON
                print(json.dumps(response.json(), indent=2))
            except json.JSONDecodeError:
                # Print as text if not JSON
                print(response.text)
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    verify_token_acquisition()
