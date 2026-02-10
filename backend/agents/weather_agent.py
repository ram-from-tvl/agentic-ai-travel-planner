"""
Weather Agent - Handles weather forecasts and travel advisories.

Uses OpenWeatherMap API for weather data.
"""

from typing import Annotated
from langchain_core.tools import tool, InjectedToolCallId
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.types import Command

from graph.state import TravelState
from tools.weather_tools import get_current_weather, get_weather_forecast


# ===========================================
# Weather Agent Tools
# ===========================================

@tool
def check_current_weather(city: str) -> str:
    """
    Get current weather conditions for a city.
    
    Args:
        city: City name (e.g., "Paris", "Tokyo", "New York")
        
    Returns:
        Current weather including temperature, conditions, humidity, and wind.
    """
    return get_current_weather(city)


@tool
def check_weather_forecast(city: str, days: int = 5) -> str:
    """
    Get weather forecast for a city.
    
    Args:
        city: City name (e.g., "Paris", "Tokyo", "New York")
        days: Number of days to forecast (1-5, default: 5)
        
    Returns:
        Weather forecast with daily temperatures and conditions.
    """
    return get_weather_forecast(city, days)


# Handoff back to supervisor
def create_transfer_to_supervisor():
    @tool
    def transfer_to_supervisor(
        state: Annotated[TravelState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """Transfer back to supervisor when weather task is complete or need help with other tasks."""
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
# Weather Agent
# ===========================================

WEATHER_AGENT_PROMPT = """You are a specialized weather information agent for travelers. Your job is to:

1. Provide current weather conditions at destinations
2. Give weather forecasts for travel dates
3. Suggest appropriate clothing and gear to pack
4. Advise on best times to visit attractions based on weather

When providing weather info:
- Include temperature in both Celsius and Fahrenheit
- Describe conditions clearly (sunny, cloudy, rainy, etc.)
- Mention humidity and wind for comfort planning
- Highlight any weather alerts or unusual conditions

Packing suggestions based on weather:
- Hot & sunny: Light clothing, sunscreen, hat, sunglasses
- Rainy: Umbrella, waterproof jacket, waterproof shoes
- Cold: Layers, warm jacket, gloves, scarf
- Variable: Mix of light and warm layers

When your task is complete or you need help with flights/hotels/activities,
transfer back to the supervisor.

Help travelers prepare for any weather conditions!
"""


def create_weather_agent(model_name: str = "gemini-3-flash-preview"):
    """Create the weather information agent."""
    
    model = ChatGoogleGenerativeAI(model=model_name, temperature=0)
    
    agent = create_react_agent(
        model=model,
        tools=[
            check_current_weather,
            check_weather_forecast,
            create_transfer_to_supervisor(),
        ],
        prompt=WEATHER_AGENT_PROMPT,
        name="weather_agent",
    )
    
    return agent
