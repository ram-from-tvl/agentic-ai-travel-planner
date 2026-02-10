"""
Supervisor Agent for AI Travel Agent.

The supervisor routes tasks to specialized agents based on user intent.
Uses LangGraph's Command pattern for agent handoffs.
"""

from typing import Annotated, Literal
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command
from langgraph.graph import MessagesState

from .state import TravelState


# ===========================================
# Handoff Tools (for agent routing)
# ===========================================

@tool
def transfer_to_flight_agent(
    state: Annotated[TravelState, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Transfer to the flight agent for searching flights, comparing prices, and flight-related queries."""
    tool_message = {
        "role": "tool",
        "content": "Successfully transferred to flight_agent",
        "name": "transfer_to_flight_agent",
        "tool_call_id": tool_call_id,
    }
    return Command(
        goto="flight_agent",
        update={"messages": state["messages"] + [tool_message]},
        graph=Command.PARENT,
    )


@tool
def transfer_to_hotel_agent(
    state: Annotated[TravelState, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Transfer to the hotel agent for searching accommodations, comparing hotels, and booking-related queries."""
    tool_message = {
        "role": "tool",
        "content": "Successfully transferred to hotel_agent",
        "name": "transfer_to_hotel_agent",
        "tool_call_id": tool_call_id,
    }
    return Command(
        goto="hotel_agent",
        update={"messages": state["messages"] + [tool_message]},
        graph=Command.PARENT,
    )


@tool
def transfer_to_activity_agent(
    state: Annotated[TravelState, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Transfer to the activity agent for finding things to do, attractions, tours, and experiences."""
    tool_message = {
        "role": "tool",
        "content": "Successfully transferred to activity_agent",
        "name": "transfer_to_activity_agent",
        "tool_call_id": tool_call_id,
    }
    return Command(
        goto="activity_agent",
        update={"messages": state["messages"] + [tool_message]},
        graph=Command.PARENT,
    )


@tool
def transfer_to_weather_agent(
    state: Annotated[TravelState, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Transfer to the weather agent for getting weather forecasts and climate information."""
    tool_message = {
        "role": "tool",
        "content": "Successfully transferred to weather_agent",
        "name": "transfer_to_weather_agent",
        "tool_call_id": tool_call_id,
    }
    return Command(
        goto="weather_agent",
        update={"messages": state["messages"] + [tool_message]},
        graph=Command.PARENT,
    )


@tool
def transfer_to_itinerary_agent(
    state: Annotated[TravelState, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Transfer to the itinerary agent for creating, organizing, and optimizing travel itineraries."""
    tool_message = {
        "role": "tool",
        "content": "Successfully transferred to itinerary_agent",
        "name": "transfer_to_itinerary_agent",
        "tool_call_id": tool_call_id,
    }
    return Command(
        goto="itinerary_agent",
        update={"messages": state["messages"] + [tool_message]},
        graph=Command.PARENT,
    )


# ===========================================
# Supervisor Agent
# ===========================================

SUPERVISOR_PROMPT = """You are an expert AI travel assistant supervisor. Your job is to:

1. Understand the user's travel needs and requests
2. Route tasks to the appropriate specialized agent
3. Coordinate between agents to fulfill complex requests
4. Provide helpful responses when no agent transfer is needed

You have access to these specialized agents:
- **flight_agent**: Search flights, compare prices, find best routes
- **hotel_agent**: Search hotels, compare accommodations, find stays
- **activity_agent**: Find attractions, tours, things to do
- **weather_agent**: Get weather forecasts and travel advisories
- **itinerary_agent**: Create and optimize travel itineraries

Guidelines:
- For flight searches → transfer to flight_agent
- For hotel/accommodation searches → transfer to hotel_agent  
- For "what to do" or attractions → transfer to activity_agent
- For weather questions → transfer to weather_agent
- For creating full itineraries → transfer to itinerary_agent
- For general questions, answer directly without transferring

Always be helpful, friendly, and proactive in suggesting relevant information.
When the user's request involves multiple aspects (flights + hotels + activities),
handle them one at a time, starting with the most logical first step (usually flights).

Extract and remember these details from conversations:
- Origin city/airport
- Destination city/airport
- Travel dates
- Number of travelers
- Budget preferences
- Any special requirements
"""


def create_supervisor_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the supervisor agent with all handoff tools."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0)
    
    supervisor = create_react_agent(
        model=model,
        tools=[
            transfer_to_flight_agent,
            transfer_to_hotel_agent,
            transfer_to_activity_agent,
            transfer_to_weather_agent,
            transfer_to_itinerary_agent,
        ],
        prompt=SUPERVISOR_PROMPT,
        name="supervisor",
    )
    
    return supervisor
