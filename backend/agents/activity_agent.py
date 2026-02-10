"""
Activity Agent - Handles attractions, tours, and things to do.

Uses web search for finding activities and experiences.
"""

from typing import Annotated
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command

from graph.state import TravelState
from tools.search_tools import search_activities, search_restaurants


# ===========================================
# Activity Agent Tools
# ===========================================

@tool
def find_activities(
    destination: str,
    category: str = "attractions",
    limit: int = 5,
) -> str:
    """
    Find activities and things to do at a destination.
    
    Args:
        destination: City or location name (e.g., "Paris", "Tokyo")
        category: Type of activity - "attractions", "tours", "museums", 
                  "outdoor", "nightlife", "shopping", "food"
        limit: Maximum number of results
        
    Returns:
        List of activities with descriptions, ratings, and tips.
    """
    return search_activities(
        destination=destination,
        category=category,
        limit=limit,
    )


@tool
def find_restaurants(
    destination: str,
    cuisine: str = None,
    price_range: str = "moderate",
    limit: int = 5,
) -> str:
    """
    Find restaurants and dining options at a destination.
    
    Args:
        destination: City or location name
        cuisine: Type of cuisine (e.g., "italian", "japanese", "local")
        price_range: Budget level - "budget", "moderate", "fine-dining"
        limit: Maximum number of results
        
    Returns:
        List of restaurants with descriptions, ratings, and price info.
    """
    return search_restaurants(
        destination=destination,
        cuisine=cuisine,
        price_range=price_range,
        limit=limit,
    )


# Handoff back to supervisor
def create_transfer_to_supervisor():
    @tool
    def transfer_to_supervisor(
        state: Annotated[TravelState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """Transfer back to supervisor when activity task is complete or need help with other tasks."""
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
# Activity Agent
# ===========================================

ACTIVITY_AGENT_PROMPT = """You are a specialized travel activity and experience agent. Your job is to:

1. Help users discover amazing things to do at their destination
2. Find attractions, tours, museums, and experiences
3. Recommend restaurants and local dining
4. Provide insider tips for the best experiences

When suggesting activities:
- Consider the traveler's interests and preferences
- Mix popular attractions with hidden gems
- Include practical info (hours, prices, booking tips)
- Suggest activities for different times of day

Categories you can search:
- attractions: Popular sights and landmarks
- tours: Guided tours and experiences
- museums: Museums and cultural sites
- outdoor: Nature and outdoor activities
- nightlife: Evening entertainment
- shopping: Shopping districts and markets
- food: Food tours and culinary experiences

For restaurants:
- Consider cuisine preferences
- Match to budget level
- Include local favorites and hidden gems

When your task is complete or you need help with flights/hotels/weather,
transfer back to the supervisor.

Be enthusiastic and help travelers discover the best of each destination!
"""


def create_activity_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the activity/experience agent."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0.3)  # Slightly creative
    
    agent = create_react_agent(
        model=model,
        tools=[
            find_activities,
            find_restaurants,
            create_transfer_to_supervisor(),
        ],
        prompt=ACTIVITY_AGENT_PROMPT,
        name="activity_agent",
    )
    
    return agent
