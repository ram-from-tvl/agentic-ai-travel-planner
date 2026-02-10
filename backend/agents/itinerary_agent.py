"""
Itinerary Agent - Creates and optimizes travel itineraries.

Uses LLM to synthesize information from other agents into coherent travel plans.
"""

from typing import Annotated
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command

from graph.state import TravelState


# ===========================================
# Itinerary Agent Tools
# ===========================================

@tool
def create_daily_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    interests: str = "general sightseeing",
    pace: str = "moderate",
) -> str:
    """
    Create a day-by-day travel itinerary.
    
    Args:
        destination: City or region for the trip
        start_date: Trip start date (YYYY-MM-DD)
        end_date: Trip end date (YYYY-MM-DD)
        interests: Traveler interests (e.g., "history, food, art", "adventure, nature")
        pace: Travel pace - "relaxed", "moderate", "packed"
        
    Returns:
        Detailed day-by-day itinerary with activities, meals, and timing.
    """
    # This tool uses the LLM's knowledge to create itineraries
    # In production, this would also incorporate results from other agents
    return f"""
📅 **{destination} Itinerary**
📆 {start_date} to {end_date}
🎯 Interests: {interests}
⏱️ Pace: {pace}

[The itinerary will be generated based on flight times, hotel location, 
selected activities, weather forecast, and traveler preferences.]

Note: This is a template. The full itinerary will incorporate:
- ✈️ Flight arrival/departure times
- 🏨 Hotel check-in/check-out
- 🎭 Selected activities and attractions
- 🌤️ Weather-appropriate scheduling
- 🍽️ Restaurant recommendations
"""


@tool
def optimize_schedule(
    activities: str,
    constraints: str = None,
) -> str:
    """
    Optimize the order of activities for efficiency.
    
    Args:
        activities: Comma-separated list of activities/locations
        constraints: Any timing constraints (e.g., "museum closes at 5pm")
        
    Returns:
        Optimized schedule with suggested order and timing.
    """
    return f"""
🗺️ **Optimized Schedule**

Activities to organize: {activities}
Constraints: {constraints or "None specified"}

[The optimizer will arrange activities by:
- Geographic proximity (minimize travel time)
- Opening hours and peak times
- Logical flow (e.g., breakfast → morning activity → lunch)
- Energy levels (demanding activities earlier)
]
"""


# Handoff back to supervisor
def create_transfer_to_supervisor():
    @tool
    def transfer_to_supervisor(
        state: Annotated[TravelState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """Transfer back to supervisor when itinerary task is complete or need help with other tasks."""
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
# Itinerary Agent
# ===========================================

ITINERARY_AGENT_PROMPT = """You are a specialized travel itinerary planner. Your job is to:

1. Create comprehensive day-by-day travel itineraries
2. Optimize schedules for efficiency and enjoyment
3. Balance activities, rest, and meals
4. Consider practical factors like travel time and opening hours

When creating itineraries:
- Start each day with a clear overview
- Include specific times for activities
- Add travel time between locations
- Schedule meals at appropriate times
- Include backup options for weather-dependent activities
- Leave buffer time for spontaneous exploration

Itinerary format:
📅 Day X - [Date] - [Theme]
🌅 Morning (8am-12pm)
  - Activity 1 with timing
  - Activity 2 with timing
☀️ Afternoon (12pm-6pm)
  - Lunch recommendation
  - Activity 3 with timing
🌙 Evening (6pm onwards)
  - Dinner recommendation
  - Evening activity (optional)

Consider:
- Traveler's pace preference (relaxed vs packed)
- Weather conditions
- Local customs (siesta times, late dinners, etc.)
- Distance between attractions
- Booking requirements for popular sites

When your task is complete or you need more information,
transfer back to the supervisor.

Create memorable, well-organized travel experiences!
"""


def create_itinerary_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the itinerary planning agent."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0.5)  # More creative for itineraries
    
    agent = create_react_agent(
        model=model,
        tools=[
            create_daily_itinerary,
            optimize_schedule,
            create_transfer_to_supervisor(),
        ],
        prompt=ITINERARY_AGENT_PROMPT,
        name="itinerary_agent",
    )
    
    return agent
