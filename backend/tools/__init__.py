"""Tools for the AI Travel Agent."""

from .amadeus_tools import search_flights, search_hotels, get_airport_code, get_hotel_details
from .weather_tools import get_current_weather, get_weather_forecast
from .search_tools import search_activities, search_restaurants

__all__ = [
    "search_flights",
    "search_hotels", 
    "get_airport_code",
    "get_hotel_details",
    "get_current_weather",
    "get_weather_forecast",
    "search_activities",
    "search_restaurants",
]
