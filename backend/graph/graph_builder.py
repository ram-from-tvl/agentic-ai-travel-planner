"""
Graph Builder - Constructs the LangGraph for AI Travel Agent.

This module builds the multi-agent workflow using LangGraph.
"""

import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END

from .state import TravelState
from .supervisor import create_supervisor_agent
from agents import (
    create_flight_agent,
    create_hotel_agent,
    create_activity_agent,
    create_weather_agent,
    create_itinerary_agent,
)


# Load environment variables
load_dotenv()


def build_travel_graph():
    """
    Build the complete travel agent graph.
    
    The graph consists of:
    - Supervisor: Routes tasks to specialized agents
    - Flight Agent: Handles flight searches
    - Hotel Agent: Handles hotel searches
    - Activity Agent: Finds activities and restaurants
    - Weather Agent: Gets weather information
    - Itinerary Agent: Creates travel itineraries
    
    Returns:
        Compiled LangGraph ready for execution
    """
    
    # Create all agents
    supervisor = create_supervisor_agent()
    flight_agent = create_flight_agent()
    hotel_agent = create_hotel_agent()
    activity_agent = create_activity_agent()
    weather_agent = create_weather_agent()
    itinerary_agent = create_itinerary_agent()
    
    # Build the graph
    builder = StateGraph(TravelState)
    
    # Add nodes (agents)
    builder.add_node("supervisor", supervisor)
    builder.add_node("flight_agent", flight_agent)
    builder.add_node("hotel_agent", hotel_agent)
    builder.add_node("activity_agent", activity_agent)
    builder.add_node("weather_agent", weather_agent)
    builder.add_node("itinerary_agent", itinerary_agent)
    
    # Set entry point
    builder.add_edge(START, "supervisor")
    
    # Compile and return
    graph = builder.compile()
    
    return graph


def get_graph():
    """Get or create the travel agent graph (singleton pattern)."""
    if not hasattr(get_graph, "_graph"):
        get_graph._graph = build_travel_graph()
    return get_graph._graph
