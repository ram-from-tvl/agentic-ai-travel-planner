"""
State schema for AI Travel Agent.

This defines the shared state that flows through all agents in the graph.
Uses TypedDict with Annotated reducers for proper state management.
"""

from typing import Annotated, TypedDict, Optional
from datetime import date
from langgraph.graph import add_messages


def merge_dict(existing: dict, new: dict) -> dict:
    """Reducer that merges new dict into existing."""
    if existing is None:
        return new or {}
    if new is None:
        return existing
    return {**existing, **new}


def append_list(existing: list, new: list) -> list:
    """Reducer that appends new items to existing list."""
    if existing is None:
        return new or []
    if new is None:
        return existing
    return existing + new


class TripRequest(TypedDict, total=False):
    """User's trip request details."""
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str]
    adults: int
    children: int
    budget: Optional[float]
    currency: str
    trip_type: str  # one-way, round-trip
    preferences: dict  # cabin class, direct flights, etc.


class FlightOption(TypedDict, total=False):
    """A flight option from search results."""
    id: str
    airline: str
    flight_number: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    currency: str
    stops: int
    cabin_class: str
    raw_data: dict  # Full API response


class HotelOption(TypedDict, total=False):
    """A hotel option from search results."""
    id: str
    name: str
    address: str
    rating: float
    price_per_night: float
    currency: str
    amenities: list[str]
    check_in: str
    check_out: str
    raw_data: dict


class Activity(TypedDict, total=False):
    """An activity or point of interest."""
    id: str
    name: str
    category: str
    description: str
    location: str
    price: Optional[float]
    duration: Optional[str]
    rating: Optional[float]
    url: Optional[str]


class WeatherInfo(TypedDict, total=False):
    """Weather information for a location."""
    location: str
    date: str
    temperature: float
    feels_like: float
    humidity: int
    description: str
    icon: str
    wind_speed: float


class ItineraryItem(TypedDict, total=False):
    """A single item in the itinerary."""
    day: int
    time: str
    type: str  # flight, hotel, activity, meal, transport
    title: str
    description: str
    location: str
    duration: Optional[str]
    booking_ref: Optional[str]


class TravelState(TypedDict, total=False):
    """
    Main state schema for the Travel Agent graph.
    
    This state flows through all agents and accumulates information
    as each agent processes the user's request.
    """
    # Conversation messages (uses LangGraph's add_messages reducer)
    messages: Annotated[list, add_messages]
    
    # User's trip request
    trip_request: Annotated[dict, merge_dict]
    
    # Search results from various agents
    flights: Annotated[list[FlightOption], append_list]
    hotels: Annotated[list[HotelOption], append_list]
    activities: Annotated[list[Activity], append_list]
    weather: Annotated[list[WeatherInfo], append_list]
    
    # Selected options (user choices)
    selected_flight: Optional[FlightOption]
    selected_hotel: Optional[HotelOption]
    selected_activities: list[Activity]
    
    # Generated itinerary
    itinerary: list[ItineraryItem]
    
    # Agent routing
    next_agent: Optional[str]
    
    # Tool call traces for debugging
    tool_traces: Annotated[list[dict], append_list]
    
    # Error handling
    errors: Annotated[list[str], append_list]
    
    # Session metadata
    session_id: str
    user_id: Optional[str]


# Initial state factory
def create_initial_state(session_id: str, user_id: Optional[str] = None) -> TravelState:
    """Create a fresh initial state for a new conversation."""
    return TravelState(
        messages=[],
        trip_request={},
        flights=[],
        hotels=[],
        activities=[],
        weather=[],
        selected_flight=None,
        selected_hotel=None,
        selected_activities=[],
        itinerary=[],
        next_agent=None,
        tool_traces=[],
        errors=[],
        session_id=session_id,
        user_id=user_id,
    )
