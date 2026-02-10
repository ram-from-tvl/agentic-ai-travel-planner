"""
Agent Orchestrator - Manages multi-agent workflow using LangGraph.
Implements supervisor pattern for routing to specialized agents.
"""

import os
import time
from typing import Annotated, AsyncGenerator, Optional
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from .config import settings
from .schemas import AgentType

# Import tools
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.amadeus_tools import search_flights, get_airport_code, search_hotels
from tools.weather_tools import get_current_weather, get_weather_forecast
from tools.search_tools import search_activities, search_restaurants


# ===========================================
# State Definition
# ===========================================

class AgentState(TypedDict):
    """State shared across all agents."""
    messages: Annotated[list, add_messages]
    current_agent: str
    agents_used: list[str]
    trip_context: dict


# ===========================================
# Agent Prompts
# ===========================================

SUPERVISOR_PROMPT = """You are an expert AI travel assistant supervisor. Your role is to:

1. Understand the user's travel needs
2. Decide which specialized task to perform
3. Provide helpful, comprehensive responses

Based on the user's request, you should:
- For flight searches: Use the flight search tools
- For hotel searches: Use the hotel search tools  
- For weather queries: Use the weather tools
- For activity/attraction queries: Use the activity search tools
- For restaurant recommendations: Use the restaurant search tools
- For general travel advice: Respond directly with your knowledge

Always be helpful, friendly, and proactive. If you need more information to help the user, ask clarifying questions.

When presenting results:
- Format information clearly with bullet points or numbered lists
- Highlight important details like prices, times, and ratings
- Offer follow-up suggestions

Current date: {current_date}
"""


# ===========================================
# Tool Functions for Agent
# ===========================================

def search_flights_tool(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: str = None,
    cabin_class: str = "ECONOMY",
    max_results: int = 5
) -> str:
    """Search for flights between two cities."""
    return search_flights(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        adults=adults,
        return_date=return_date,
        cabin_class=cabin_class,
        max_results=max_results
    )


def lookup_airport_tool(city_name: str) -> str:
    """Look up airport codes for a city."""
    return get_airport_code(city_name)


def search_hotels_tool(
    city_code: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 1,
    rooms: int = 1,
    max_results: int = 5
) -> str:
    """Search for hotels in a city."""
    return search_hotels(
        city_code=city_code,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        adults=adults,
        rooms=rooms,
        max_results=max_results
    )


def get_weather_tool(city: str) -> str:
    """Get current weather for a city."""
    return get_current_weather(city)


def get_forecast_tool(city: str, days: int = 5) -> str:
    """Get weather forecast for a city."""
    return get_weather_forecast(city, days)


def search_activities_tool(
    destination: str,
    category: str = "attractions",
    limit: int = 5
) -> str:
    """Search for activities and things to do."""
    return search_activities(destination, category, limit)


def search_restaurants_tool(
    destination: str,
    cuisine: str = None,
    price_range: str = "moderate",
    limit: int = 5
) -> str:
    """Search for restaurants."""
    return search_restaurants(destination, cuisine, price_range, limit)


# ===========================================
# Orchestrator Class
# ===========================================

class TravelAgentOrchestrator:
    """
    Orchestrates the multi-agent travel assistant.
    Uses a simplified approach that works well with Gemini.
    """
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.LLM_MODEL
        self.llm = self._create_llm()
        self.tools = self._create_tools()
    
    def _create_llm(self) -> ChatGoogleGenerativeAI:
        """Create the LLM instance."""
        return ChatGoogleGenerativeAI(
            model=self.model_name,
            temperature=settings.LLM_TEMPERATURE,
            google_api_key=settings.GOOGLE_API_KEY
        )
    
    def _create_tools(self) -> dict:
        """Create tool mappings."""
        return {
            "search_flights": search_flights_tool,
            "lookup_airport": lookup_airport_tool,
            "search_hotels": search_hotels_tool,
            "get_weather": get_weather_tool,
            "get_forecast": get_forecast_tool,
            "search_activities": search_activities_tool,
            "search_restaurants": search_restaurants_tool,
        }
    
    def _detect_intent(self, message: str) -> list[str]:
        """Detect which tools/agents are needed based on the message."""
        message_lower = message.lower()
        intents = []
        
        # Flight related
        if any(word in message_lower for word in ["flight", "fly", "airline", "airport", "plane"]):
            intents.append("flight")
        
        # Hotel related
        if any(word in message_lower for word in ["hotel", "stay", "accommodation", "room", "lodging", "hostel"]):
            intents.append("hotel")
        
        # Weather related
        if any(word in message_lower for word in ["weather", "temperature", "forecast", "rain", "sunny", "climate"]):
            intents.append("weather")
        
        # Activity related
        if any(word in message_lower for word in ["things to do", "activities", "attractions", "visit", "tour", "museum", "sightseeing", "explore"]):
            intents.append("activity")
        
        # Restaurant related
        if any(word in message_lower for word in ["restaurant", "food", "eat", "dining", "cuisine", "meal"]):
            intents.append("restaurant")
        
        # Trip planning
        if any(word in message_lower for word in ["plan", "trip", "itinerary", "travel to", "vacation"]):
            if not intents:  # If no specific intent, it's general planning
                intents.append("planning")
        
        return intents if intents else ["general"]
    
    def _extract_entities(self, message: str) -> dict:
        """Extract key entities from the message."""
        # This is a simple extraction - in production, use NER
        entities = {}
        
        # Common date patterns would be extracted here
        # For now, we'll let the LLM handle extraction
        
        return entities
    
    async def process_message(
        self,
        message: str,
        conversation_history: list[dict] = None
    ) -> tuple[str, list[AgentType]]:
        """
        Process a user message and return a response.
        
        Args:
            message: The user's message
            conversation_history: Previous messages for context
            
        Returns:
            Tuple of (response_text, list_of_agents_used)
        """
        agents_used = [AgentType.SUPERVISOR]
        
        # Detect intents
        intents = self._detect_intent(message)
        
        # Build context from conversation history
        messages = []
        
        # Add system prompt
        system_prompt = SUPERVISOR_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d")
        )
        messages.append(SystemMessage(content=system_prompt))
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
        
        # Gather tool results based on intents
        tool_results = []
        
        for intent in intents:
            if intent == "flight":
                agents_used.append(AgentType.FLIGHT)
                # Try to extract flight parameters from message
                # For now, let the LLM guide the conversation
                
            elif intent == "hotel":
                agents_used.append(AgentType.HOTEL)
                
            elif intent == "weather":
                agents_used.append(AgentType.WEATHER)
                # Try to extract city and get weather
                # Simple extraction: look for "in [City]" pattern
                import re
                city_match = re.search(r'(?:in|for|at)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', message)
                if city_match:
                    city = city_match.group(1)
                    try:
                        weather_result = get_weather_tool(city)
                        tool_results.append(f"Weather information:\n{weather_result}")
                    except Exception as e:
                        tool_results.append(f"Could not fetch weather: {str(e)}")
                        
            elif intent == "activity":
                agents_used.append(AgentType.ACTIVITY)
                # Try to extract destination
                import re
                dest_match = re.search(r'(?:in|to|at|for)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', message)
                if dest_match:
                    destination = dest_match.group(1)
                    try:
                        activities_result = search_activities_tool(destination, "attractions", 5)
                        tool_results.append(f"Activities found:\n{activities_result}")
                    except Exception as e:
                        tool_results.append(f"Could not search activities: {str(e)}")
                        
            elif intent == "restaurant":
                agents_used.append(AgentType.ACTIVITY)
                import re
                dest_match = re.search(r'(?:in|to|at|for)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', message)
                if dest_match:
                    destination = dest_match.group(1)
                    try:
                        restaurant_result = search_restaurants_tool(destination, None, "moderate", 5)
                        tool_results.append(f"Restaurants found:\n{restaurant_result}")
                    except Exception as e:
                        tool_results.append(f"Could not search restaurants: {str(e)}")
        
        # Add user message with any tool results
        if tool_results:
            enhanced_message = f"{message}\n\n---\nI found the following information that might help:\n\n" + "\n\n".join(tool_results)
        else:
            enhanced_message = message
            
        messages.append(HumanMessage(content=enhanced_message))
        
        # Get LLM response
        try:
            response = await self.llm.ainvoke(messages)
            
            # Extract text from response
            if hasattr(response, 'content'):
                if isinstance(response.content, list):
                    # Handle structured content
                    response_text = ""
                    for item in response.content:
                        if isinstance(item, dict) and 'text' in item:
                            response_text += item['text']
                        elif isinstance(item, str):
                            response_text += item
                else:
                    response_text = response.content
            else:
                response_text = str(response)
                
            return response_text, agents_used
            
        except Exception as e:
            return f"I apologize, but I encountered an error processing your request: {str(e)}", agents_used
    
    async def process_message_stream(
        self,
        message: str,
        conversation_history: list[dict] = None
    ) -> AsyncGenerator[tuple[str, Optional[list[AgentType]]], None]:
        """
        Process a message with streaming response.
        
        Yields:
            Tuples of (token, agents_used_or_none)
            agents_used is only yielded with the final token
        """
        agents_used = [AgentType.SUPERVISOR]
        intents = self._detect_intent(message)
        
        # Map intents to agent types
        for intent in intents:
            if intent == "flight":
                agents_used.append(AgentType.FLIGHT)
            elif intent == "hotel":
                agents_used.append(AgentType.HOTEL)
            elif intent == "weather":
                agents_used.append(AgentType.WEATHER)
            elif intent in ["activity", "restaurant"]:
                agents_used.append(AgentType.ACTIVITY)
            elif intent == "planning":
                agents_used.append(AgentType.ITINERARY)
        
        # Build messages
        messages = []
        system_prompt = SUPERVISOR_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d")
        )
        messages.append(SystemMessage(content=system_prompt))
        
        if conversation_history:
            for msg in conversation_history[-10:]:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
        
        messages.append(HumanMessage(content=message))
        
        # Stream response
        try:
            full_response = ""
            async for chunk in self.llm.astream(messages):
                if hasattr(chunk, 'content'):
                    content = chunk.content
                    if isinstance(content, list):
                        for item in content:
                            if isinstance(item, dict) and 'text' in item:
                                full_response += item['text']
                                yield item['text'], None
                    elif content:
                        full_response += content
                        yield content, None
            
            # Yield final with agents used
            yield "", agents_used
            
        except Exception as e:
            yield f"Error: {str(e)}", agents_used


# Global orchestrator instance
_orchestrator: Optional[TravelAgentOrchestrator] = None


def get_orchestrator() -> TravelAgentOrchestrator:
    """Get or create the orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = TravelAgentOrchestrator()
    return _orchestrator
