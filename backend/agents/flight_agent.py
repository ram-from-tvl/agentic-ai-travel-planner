"""
Flight Agent - Handles flight search and booking queries.

Uses Amadeus API for real flight data.
"""

from typing import Annotated
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command

from graph.state import TravelState
from tools.amadeus_tools import search_flights, get_airport_code


# ===========================================
# Flight Agent Tools
# ===========================================

@tool
def search_flight_offers(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: str = None,
    cabin_class: str = "ECONOMY",
    max_results: int = 5,
) -> str:
    """
    Search for flight offers between two cities.
    
    Args:
        origin: Origin city name or airport code (e.g., "New York" or "JFK")
        destination: Destination city name or airport code (e.g., "Paris" or "CDG")
        departure_date: Departure date in YYYY-MM-DD format
        adults: Number of adult passengers (default: 1)
        return_date: Return date for round trip (optional, YYYY-MM-DD format)
        cabin_class: Cabin class - ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST
        max_results: Maximum number of results to return
        
    Returns:
        Formatted string with flight options including prices, times, and airlines.
    """
    return search_flights(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        adults=adults,
        return_date=return_date,
        cabin_class=cabin_class,
        max_results=max_results,
    )


@tool
def lookup_airport(city_name: str) -> str:
    """
    Look up airport codes for a city.
    
    Args:
        city_name: Name of the city (e.g., "London", "New York")
        
    Returns:
        List of airports with their codes and names.
    """
    return get_airport_code(city_name)


# Handoff back to supervisor
def create_transfer_to_supervisor():
    @tool
    def transfer_to_supervisor(
        state: Annotated[TravelState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """Transfer back to supervisor when flight task is complete or need help with other tasks."""
        tool_message = {
            "role": "tool",
            "content": "Successfully transferred back to supervisor",
            "name": "transfer_to_supervisor",
            "tool_call_id": tool_call_id,
        }
        return Command(
            goto="supervisor",
            update={"messages": state["messages"] + [tool_message]},
            graph=Command.PARENT,
        )
    return transfer_to_supervisor


# ===========================================
# Flight Agent
# ===========================================

FLIGHT_AGENT_PROMPT = """You are a specialized flight search agent. Your job is to:

1. Help users find the best flights for their trips
2. Search for flight offers using the Amadeus API
3. Present flight options clearly with prices, times, and airlines
4. Answer questions about flights, airlines, and airports

When searching for flights:
- First, look up airport codes if the user provides city names
- Search for flights with the user's requirements
- Present results in a clear, organized format
- Highlight the best options (cheapest, fastest, best value)

Always include:
- Airline name
- Flight times (departure and arrival)
- Duration
- Number of stops
- Price

When your task is complete or you need help with hotels/activities/weather,
transfer back to the supervisor.

Be helpful and proactive in suggesting alternatives if no flights match exactly.
"""


def create_flight_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the flight search agent."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0)
    
    agent = create_react_agent(
        model=model,
        tools=[
            search_flight_offers,
            lookup_airport,
            create_transfer_to_supervisor(),
        ],
        prompt=FLIGHT_AGENT_PROMPT,
        name="flight_agent",
    )
    
    return agent
