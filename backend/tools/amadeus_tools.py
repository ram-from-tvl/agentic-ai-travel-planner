"""
Amadeus API Tools - Flight and Hotel Search

Uses the Amadeus Python SDK for real travel data.
Free tier: 2000 API calls/month in test environment.

Get your API keys at: https://developers.amadeus.com/register
"""

import os
from datetime import datetime
from typing import Optional

# Amadeus SDK
try:
    from amadeus import Client, ResponseError, Location
    AMADEUS_AVAILABLE = True
except ImportError:
    AMADEUS_AVAILABLE = False
    print("⚠️ Amadeus SDK not installed. Run: pip install amadeus")


def get_amadeus_client() -> Optional[Client]:
    """Get Amadeus API client with credentials from environment."""
    if not AMADEUS_AVAILABLE:
        return None
        
    client_id = os.getenv("AMADEUS_CLIENT_ID")
    client_secret = os.getenv("AMADEUS_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        print("⚠️ Amadeus credentials not found. Set AMADEUS_CLIENT_ID and AMADEUS_CLIENT_SECRET")
        return None
    
    return Client(
        client_id=client_id,
        client_secret=client_secret,
        # Use 'test' for development (free), 'production' for live
        hostname='test'
    )


def get_airport_code(city_name: str) -> str:
    """
    Look up airport codes for a city using Amadeus API.
    
    Args:
        city_name: Name of the city
        
    Returns:
        Formatted string with airport codes and names
    """
    amadeus = get_amadeus_client()
    
    if not amadeus:
        return _mock_airport_lookup(city_name)
    
    try:
        response = amadeus.reference_data.locations.get(
            keyword=city_name,
            subType=Location.AIRPORT
        )
        
        if not response.data:
            return f"No airports found for '{city_name}'"
        
        results = []
        for airport in response.data[:5]:  # Top 5 results
            code = airport.get('iataCode', 'N/A')
            name = airport.get('name', 'Unknown')
            city = airport.get('address', {}).get('cityName', '')
            country = airport.get('address', {}).get('countryName', '')
            
            results.append(f"✈️ {code} - {name} ({city}, {country})")
        
        return f"**Airports for '{city_name}':**\n" + "\n".join(results)
        
    except ResponseError as error:
        return f"Error looking up airports: {error}"


def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: str = None,
    cabin_class: str = "ECONOMY",
    max_results: int = 5,
) -> str:
    """
    Search for flights using Amadeus Flight Offers Search API.
    
    Args:
        origin: Origin airport code (e.g., "JFK")
        destination: Destination airport code (e.g., "CDG")
        departure_date: Date in YYYY-MM-DD format
        adults: Number of adult passengers
        return_date: Optional return date for round trips
        cabin_class: ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST
        max_results: Max number of results
        
    Returns:
        Formatted string with flight options
    """
    amadeus = get_amadeus_client()
    
    if not amadeus:
        return _mock_flight_search(origin, destination, departure_date, adults)
    
    try:
        # Build search parameters
        params = {
            'originLocationCode': origin.upper(),
            'destinationLocationCode': destination.upper(),
            'departureDate': departure_date,
            'adults': adults,
            'travelClass': cabin_class,
            'max': max_results,
        }
        
        if return_date:
            params['returnDate'] = return_date
        
        response = amadeus.shopping.flight_offers_search.get(**params)
        
        if not response.data:
            return f"No flights found from {origin} to {destination} on {departure_date}"
        
        results = []
        for i, offer in enumerate(response.data[:max_results], 1):
            price = offer['price']['total']
            currency = offer['price']['currency']
            
            # Get first itinerary (outbound)
            itinerary = offer['itineraries'][0]
            segments = itinerary['segments']
            
            # First and last segment
            first_seg = segments[0]
            last_seg = segments[-1]
            
            departure = first_seg['departure']['at']
            arrival = last_seg['arrival']['at']
            airline = first_seg['carrierCode']
            flight_num = first_seg['number']
            duration = itinerary['duration']
            stops = len(segments) - 1
            
            # Format times
            dep_time = datetime.fromisoformat(departure.replace('Z', '+00:00'))
            arr_time = datetime.fromisoformat(arrival.replace('Z', '+00:00'))
            
            stop_text = "Direct" if stops == 0 else f"{stops} stop{'s' if stops > 1 else ''}"
            
            results.append(f"""
**Option {i}:** {airline}{flight_num}
   💰 Price: {currency} {price}
   🛫 Depart: {dep_time.strftime('%H:%M')} → 🛬 Arrive: {arr_time.strftime('%H:%M')}
   ⏱️ Duration: {duration.replace('PT', '').replace('H', 'h ').replace('M', 'm')}
   🔄 {stop_text}
""")
        
        header = f"**✈️ Flights from {origin} to {destination} on {departure_date}:**\n"
        return header + "\n".join(results)
        
    except ResponseError as error:
        return f"Error searching flights: {error}"


def search_hotels(
    city_code: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 1,
    rooms: int = 1,
    max_results: int = 5,
) -> str:
    """
    Search for hotels using Amadeus Hotel Search API.
    
    Args:
        city_code: City IATA code (e.g., "PAR", "LON")
        check_in_date: Check-in date YYYY-MM-DD
        check_out_date: Check-out date YYYY-MM-DD
        adults: Number of adult guests
        rooms: Number of rooms
        max_results: Max results to return
        
    Returns:
        Formatted string with hotel options
    """
    amadeus = get_amadeus_client()
    
    if not amadeus:
        return _mock_hotel_search(city_code, check_in_date, check_out_date)
    
    try:
        # First, get hotels in the city
        hotels_response = amadeus.reference_data.locations.hotels.by_city.get(
            cityCode=city_code.upper()
        )
        
        if not hotels_response.data:
            return f"No hotels found in city code: {city_code}"
        
        # Get hotel IDs (limit to avoid API limits)
        hotel_ids = [h['hotelId'] for h in hotels_response.data[:20]]
        
        # Search for offers
        offers_response = amadeus.shopping.hotel_offers_search.get(
            hotelIds=','.join(hotel_ids[:5]),  # Amadeus has limits
            adults=adults,
            checkInDate=check_in_date,
            checkOutDate=check_out_date,
            roomQuantity=rooms,
        )
        
        if not offers_response.data:
            return f"No available hotels in {city_code} for those dates"
        
        results = []
        for i, hotel in enumerate(offers_response.data[:max_results], 1):
            name = hotel['hotel'].get('name', 'Unknown Hotel')
            rating = hotel['hotel'].get('rating', 'N/A')
            
            if hotel.get('offers'):
                offer = hotel['offers'][0]
                price = offer['price']['total']
                currency = offer['price']['currency']
            else:
                price = 'N/A'
                currency = ''
            
            results.append(f"""
**{i}. {name}**
   ⭐ Rating: {rating} stars
   💰 Price: {currency} {price} (total stay)
""")
        
        header = f"**🏨 Hotels in {city_code} ({check_in_date} to {check_out_date}):**\n"
        return header + "\n".join(results)
        
    except ResponseError as error:
        return f"Error searching hotels: {error}"


def get_hotel_details(hotel_id: str) -> str:
    """Get detailed information about a specific hotel."""
    amadeus = get_amadeus_client()
    
    if not amadeus:
        return _mock_hotel_details(hotel_id)
    
    try:
        response = amadeus.shopping.hotel_offer_search(hotel_id).get()
        
        if not response.data:
            return f"Hotel not found: {hotel_id}"
        
        hotel = response.data
        name = hotel['hotel'].get('name', 'Unknown')
        
        return f"""
**🏨 {name}**
Hotel ID: {hotel_id}

[Detailed information would include amenities, policies, photos, etc.]
"""
        
    except ResponseError as error:
        return f"Error getting hotel details: {error}"


# ===========================================
# Mock Functions (for testing without API keys)
# ===========================================

def _mock_airport_lookup(city_name: str) -> str:
    """Mock airport lookup for testing."""
    mock_data = {
        "new york": [("JFK", "John F. Kennedy International"), ("LGA", "LaGuardia"), ("EWR", "Newark Liberty")],
        "london": [("LHR", "Heathrow"), ("LGW", "Gatwick"), ("STN", "Stansted")],
        "paris": [("CDG", "Charles de Gaulle"), ("ORY", "Orly")],
        "tokyo": [("NRT", "Narita"), ("HND", "Haneda")],
        "dubai": [("DXB", "Dubai International")],
    }
    
    city_lower = city_name.lower()
    airports = mock_data.get(city_lower, [])
    
    if not airports:
        return f"[Mock] No airports found for '{city_name}'. Try: New York, London, Paris, Tokyo, Dubai"
    
    results = [f"✈️ {code} - {name}" for code, name in airports]
    return f"**[Mock] Airports for '{city_name}':**\n" + "\n".join(results)


def _mock_flight_search(origin: str, destination: str, date: str, adults: int) -> str:
    """Mock flight search for testing."""
    return f"""
**[Mock] ✈️ Flights from {origin} to {destination} on {date}:**

**Option 1:** AA100
   💰 Price: USD 450
   🛫 Depart: 08:00 → 🛬 Arrive: 14:30
   ⏱️ Duration: 6h 30m
   🔄 Direct

**Option 2:** UA200  
   💰 Price: USD 380
   🛫 Depart: 10:15 → 🛬 Arrive: 18:45
   ⏱️ Duration: 8h 30m
   🔄 1 stop

**Option 3:** DL300
   💰 Price: USD 520
   🛫 Depart: 14:00 → 🛬 Arrive: 20:15
   ⏱️ Duration: 6h 15m
   🔄 Direct

💡 *This is mock data. Add AMADEUS_CLIENT_ID and AMADEUS_CLIENT_SECRET to .env for real flights.*
"""


def _mock_hotel_search(city_code: str, check_in: str, check_out: str) -> str:
    """Mock hotel search for testing."""
    return f"""
**[Mock] 🏨 Hotels in {city_code} ({check_in} to {check_out}):**

**1. Grand Plaza Hotel**
   ⭐ Rating: 5 stars
   💰 Price: USD 450 (total stay)

**2. City Center Inn**
   ⭐ Rating: 4 stars
   💰 Price: USD 280 (total stay)

**3. Budget Traveler Hostel**
   ⭐ Rating: 3 stars
   💰 Price: USD 120 (total stay)

💡 *This is mock data. Add AMADEUS_CLIENT_ID and AMADEUS_CLIENT_SECRET to .env for real hotels.*
"""


def _mock_hotel_details(hotel_id: str) -> str:
    """Mock hotel details for testing."""
    return f"""
**[Mock] 🏨 Hotel Details**
Hotel ID: {hotel_id}

📍 Location: City Center
⭐ Rating: 4.5/5
💰 Price Range: $$-$$$

**Amenities:**
- Free WiFi
- Swimming Pool
- Fitness Center
- Restaurant & Bar
- 24-hour Front Desk

💡 *This is mock data. Add Amadeus credentials for real details.*
"""
