"""
Hotel Agent - Handles hotel search and accommodation queries.

Uses Amadeus API for real hotel data.
"""

from typing import Annotated
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command

from graph.state import TravelState
from tools.amadeus_tools import search_hotels, get_hotel_details


# ===========================================
# Hotel Agent Tools
# ===========================================

@tool
def search_hotel_offers(
    city_code: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 1,
    rooms: int = 1,
    max_results: int = 5,
) -> str:
    """
    Search for hotel offers in a city.
    
    Args:
        city_code: City IATA code (e.g., "PAR" for Paris, "NYC" for New York)
        check_in_date: Check-in date in YYYY-MM-DD format
        check_out_date: Check-out date in YYYY-MM-DD format
        adults: Number of adult guests (default: 1)
        rooms: Number of rooms needed (default: 1)
        max_results: Maximum number of results to return
        
    Returns:
        Formatted string with hotel options including prices, ratings, and amenities.
    """
    return search_hotels(
        city_code=city_code,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        adults=adults,
        rooms=rooms,
        max_results=max_results,
    )


@tool
def get_hotel_info(hotel_id: str) -> str:
    """
    Get detailed information about a specific hotel.
    
    Args:
        hotel_id: The hotel's unique identifier from search results
        
    Returns:
        Detailed hotel information including amenities, policies, and photos.
    """
    return get_hotel_details(hotel_id)


# Handoff back to supervisor
def create_transfer_to_supervisor():
    @tool
    def transfer_to_supervisor(
        state: Annotated[TravelState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """Transfer back to supervisor when hotel task is complete or need help with other tasks."""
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
# Hotel Agent
# ===========================================

HOTEL_AGENT_PROMPT = """You are a specialized hotel search agent. Your job is to:

1. Help users find the best accommodations for their trips
2. Search for hotels using the Amadeus API
3. Present hotel options clearly with prices, ratings, and amenities
4. Answer questions about hotels and accommodations

When searching for hotels:
- Use the city IATA code (PAR for Paris, LON for London, NYC for New York, etc.)
- Consider the user's check-in and check-out dates
- Present results organized by value (rating vs price)

Always include:
- Hotel name
- Star rating
- Price per night
- Key amenities (WiFi, breakfast, pool, etc.)
- Location/area

City Code Reference:
- Paris: PAR
- London: LON  
- New York: NYC
- Tokyo: TYO
- Barcelona: BCN
- Rome: ROM
- Dubai: DXB
- Singapore: SIN

When your task is complete or you need help with flights/activities/weather,
transfer back to the supervisor.

Be helpful and suggest alternatives if budget is a concern.
"""


def create_hotel_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the hotel search agent."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0)
    
    agent = create_react_agent(
        model=model,
        tools=[
            search_hotel_offers,
            get_hotel_info,
            create_transfer_to_supervisor(),
        ],
        prompt=HOTEL_AGENT_PROMPT,
        name="hotel_agent",
    )
    
    return agent
