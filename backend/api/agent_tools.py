"""
Agent Tools - Wrapper functions for all travel APIs as LangChain tools.
These tools can be invoked by agents to fetch real data.
"""

from langchain_core.tools import tool
from typing import Optional
import os
import sys

# Add parent path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.amadeus_tools import search_flights, get_airport_code, search_hotels
from tools.weather_tools import get_current_weather, get_weather_forecast
from tools.search_tools import search_activities, search_restaurants


# ===========================================
# Flight Tools
# ===========================================

@tool
def flight_search(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: Optional[str] = None,
    cabin_class: str = "ECONOMY",
    max_results: int = 5
) -> str:
    """
    Search for available flights between two cities.
    
    Args:
        origin: Origin airport code (e.g., JFK, LAX, LHR). If city name given, use airport_lookup first.
        destination: Destination airport code (e.g., CDG, NRT, SYD). If city name given, use airport_lookup first.
        departure_date: Departure date in YYYY-MM-DD format.
        adults: Number of adult passengers (1-9). Default is 1.
        return_date: Optional return date for round trips in YYYY-MM-DD format.
        cabin_class: Cabin class - ECONOMY, PREMIUM_ECONOMY, BUSINESS, or FIRST. Default is ECONOMY.
        max_results: Maximum number of flight options to return (1-20). Default is 5.
    
    Returns:
        Formatted string with flight options including prices, times, and duration.
    """
    try:
        return search_flights(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            adults=adults,
            return_date=return_date,
            cabin_class=cabin_class,
            max_results=max_results
        )
    except Exception as e:
        return f"Error searching flights: {str(e)}"


@tool
def airport_lookup(city_name: str) -> str:
    """
    Look up airport codes for a city. Use this before flight_search if you only have city names.
    
    Args:
        city_name: Name of the city to find airports for (e.g., "Paris", "New York", "Tokyo").
    
    Returns:
        List of airports in that city with their IATA codes.
    """
    try:
        return get_airport_code(city_name)
    except Exception as e:
        return f"Error looking up airports: {str(e)}"


# ===========================================
# Hotel Tools
# ===========================================

@tool
def hotel_search(
    city_code: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 1,
    rooms: int = 1,
    max_results: int = 5
) -> str:
    """
    Search for hotels in a city.
    
    Args:
        city_code: City IATA code (e.g., PAR for Paris, LON for London, NYC for New York).
        check_in_date: Check-in date in YYYY-MM-DD format.
        check_out_date: Check-out date in YYYY-MM-DD format.
        adults: Number of adult guests per room (1-9). Default is 1.
        rooms: Number of rooms needed (1-5). Default is 1.
        max_results: Maximum number of hotels to return (1-20). Default is 5.
    
    Returns:
        Formatted string with hotel options including names, ratings, and prices.
    """
    try:
        return search_hotels(
            city_code=city_code,
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            adults=adults,
            rooms=rooms,
            max_results=max_results
        )
    except Exception as e:
        return f"Error searching hotels: {str(e)}"


# ===========================================
# Weather Tools
# ===========================================

@tool
def weather_current(city: str) -> str:
    """
    Get the current weather conditions for a city.
    
    Args:
        city: Name of the city (e.g., "Paris", "Tokyo", "New York").
    
    Returns:
        Current weather including temperature, conditions, humidity, and packing tips.
    """
    try:
        return get_current_weather(city)
    except Exception as e:
        return f"Error getting weather: {str(e)}"


@tool
def weather_forecast(city: str, days: int = 5) -> str:
    """
    Get weather forecast for a city for upcoming days.
    
    Args:
        city: Name of the city (e.g., "Paris", "Tokyo", "New York").
        days: Number of days to forecast (1-7). Default is 5.
    
    Returns:
        Multi-day weather forecast with temperatures and conditions.
    """
    try:
        return get_weather_forecast(city, days)
    except Exception as e:
        return f"Error getting forecast: {str(e)}"


# ===========================================
# Activity & Restaurant Tools
# ===========================================

@tool
def activities_search(
    destination: str,
    category: str = "attractions",
    limit: int = 5
) -> str:
    """
    Search for activities, attractions, and things to do in a destination.
    
    Args:
        destination: City or destination name (e.g., "Paris", "Tokyo", "Rome").
        category: Type of activities - attractions, tours, museums, outdoor, nightlife, food. Default is attractions.
        limit: Maximum number of results (1-20). Default is 5.
    
    Returns:
        List of activities with descriptions and links.
    """
    try:
        return search_activities(destination, category, limit)
    except Exception as e:
        return f"Error searching activities: {str(e)}"


@tool
def restaurant_search(
    destination: str,
    cuisine: Optional[str] = None,
    price_range: str = "moderate",
    limit: int = 5
) -> str:
    """
    Search for restaurants in a destination.
    
    Args:
        destination: City or destination name (e.g., "Paris", "Tokyo", "Rome").
        cuisine: Optional cuisine type (e.g., "italian", "sushi", "french", "local"). None for all types.
        price_range: Price category - budget, moderate, or upscale. Default is moderate.
        limit: Maximum number of results (1-20). Default is 5.
    
    Returns:
        List of restaurant recommendations with details.
    """
    try:
        return search_restaurants(destination, cuisine, price_range, limit)
    except Exception as e:
        return f"Error searching restaurants: {str(e)}"


# ===========================================
# Tool Collections
# ===========================================

# All tools for the supervisor
ALL_TOOLS = [
    flight_search,
    airport_lookup,
    hotel_search,
    weather_current,
    weather_forecast,
    activities_search,
    restaurant_search,
]

# Tools by category
FLIGHT_TOOLS = [flight_search, airport_lookup]
HOTEL_TOOLS = [hotel_search]
WEATHER_TOOLS = [weather_current, weather_forecast]
ACTIVITY_TOOLS = [activities_search, restaurant_search]

# Tool name mapping
TOOL_MAP = {
    "flight_search": flight_search,
    "airport_lookup": airport_lookup,
    "hotel_search": hotel_search,
    "weather_current": weather_current,
    "weather_forecast": weather_forecast,
    "activities_search": activities_search,
    "restaurant_search": restaurant_search,
}
