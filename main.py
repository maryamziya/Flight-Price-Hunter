"""
PROJECT: Flight Price Drop Hunter
GOAL:
1. Get an OAuth2 Token from Amadeus.
2. Search for the cheapest flight for a specific route/date.
3. Compare the price to your budget.
4. If it"s a "deal," send an SMS via Twilio.
"""
import requests
from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_SECRET = os.getenv("AMADEUS_SECRET")
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

# --- STEP 1: CONFIGURATION ---
# TODO: Get your API Keys from Amadeus (https://developers.amadeus.com/)
# and Twilio (https://www.twilio.com/)




# Flight Parameters
ORIGIN = "SFO"
DESTINATION = "FLL"
DEPART_DATE = "2026-03-27"  # Hint: Ensure this is a future date
BUDGET_THRESHOLD = 1000


def get_new_access_token():
    URL = "https://test.api.amadeus.com/v1/security/oauth2/token"
    """
    HINT: Unlike the Stock project, Amadeus uses OAuth2.
    You must make a POST request to:
    https://test.api.amadeus.com/v1/security/oauth2/token

    The body of the request (data) must include:
    "grant_type": "client_credentials"
    "client_id": your_api_key
    "client_secret": your_secret
    """
    data = {
        "grant_type": "client_credentials",
        "client_id": AMADEUS_API_KEY,
        "client_secret": AMADEUS_SECRET,
    }
    header = {
        "Content-Type": "application/x-www-form-urlencoded"
        }
    response = requests.post(url=URL,headers=header,data=data)
    access_token = response.json()["access_token"]
    return access_token
    # TODO: Implement the POST request and return the "access_token" from the JSON response.



def find_cheap_flights(token):
    """
    HINT: Use the "token" in the Header for a GET request.
    Endpoint: https://test.api.amadeus.com/v2/shopping/flight-offers

    Header format: {"Authorization": f"Bearer {token}"}
    Params needed: originLocationCode, destinationLocationCode, departureDate, adults, currencyCode
    """
    # TODO: Make the GET request and return the JSON data.
    header = {"Authorization": f"Bearer {token}"}
    params = {
        "originLocationCode":ORIGIN,
        "destinationLocationCode":DESTINATION,
        "departureDate":DEPART_DATE,
        "adults":1,
        "currencyCode":"USD",
        "max": 1,
        "maxPrice" : 500
    }
    response = requests.get(url="https://test.api.amadeus.com/v2/shopping/flight-offers",headers=header,params=params)
    print(response.json())
    price = response.json()["data"][0]["price"]["total"]
    print(price)
    return float(price)

# --- STEP 2: MAIN EXECUTION ---

# TODO: 1. Call get_new_access_token() and save it to a variable.

access_token = get_new_access_token()

# TODO: 2. Call find_cheap_flights() using that token.

price = find_cheap_flights(token=access_token)

# TODO: 3. Parse the price.
# Hint: The price is usually found deep in the dictionary:
# flight_data["data"][0]["price"]["total"]
# Don"t forget to convert it to a float()!

client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)
# TODO: 4. Logical Comparison.
if price <= BUDGET_THRESHOLD:
    message = client.messages.create(
        messaging_service_sid=os.getenv("messaging_service_sid"),
        body=f"✈️ FLIGHT DEAL ALERT!\n"
                f"Route: {ORIGIN} -> {DESTINATION}\n"
                f"Price:ONLY ${price} !!!\n"
                f"Date: {DEPART_DATE}\n"
                f"Hurry and book now!",
        from_=os.getenv("from_"),
        to=os.getenv("to"),
                                     )


else:
    message = client.messages.create(
        messaging_service_sid=os.getenv("messaging_service_sid"),
        body=f"No flights under the the budget of {BUDGET_THRESHOLD}!SORRY!!!✈️",
        from_=os.getenv("from_"),
        to=os.getenv("to"),
    )

# If the price is less than or equal to BUDGET_THRESHOLD:
#    - Initialize the Twilio Client.
#    - Create and send a message with the Route, Date, and Price.
# Else:
#    - Print a message saying "No deals today."