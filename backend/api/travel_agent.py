"""
Travel Agent System - Multi-Agent Architecture with Groq LLM

A true agentic system where:
1. The agent analyzes user queries
2. Dynamically calls tools (flights, hotels, weather, activities) 
3. Synthesizes comprehensive travel plans
"""

import os
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage

from .config import settings
from .agent_tools import ALL_TOOLS, TOOL_MAP


SUPERVISOR_PROMPT = """You are an expert AI Travel Planning Assistant.

**Current Date:** {current_date}

**Available Tools:**
- `flight_search(origin, destination, departure_date, adults, return_date, cabin_class, max_results)`: Search flights. Origin/destination must be airport codes (JFK, CDG, etc.)
- `airport_lookup(city_name)`: Get airport codes for a city. Call this FIRST if you only have city names.
- `hotel_search(city_code, check_in_date, check_out_date, adults, rooms, max_results)`: Find hotels. city_code must be IATA code (PAR, LON, NYC)
- `weather_current(city)`: Get current weather for a city
- `weather_forecast(city, days)`: Get multi-day forecast
- `activities_search(destination, category, limit)`: Find attractions/things to do
- `restaurant_search(destination, cuisine, price_range, limit)`: Find restaurants

**CRITICAL INSTRUCTIONS:**
1. Call a tool ONLY ONCE per piece of information needed
2. After receiving tool results, DO NOT call the same tool again
3. Synthesize the results into a helpful response
4. If a tool returns data, use that data in your response - don't call it again

**Workflow:**
1. Understand what the user needs
2. Call the appropriate tool(s) ONE TIME each
3. Wait for results
4. Provide a comprehensive answer using the results

Be helpful, use emojis (✈️ 🏨 🌤️ 🎭 🍽️), and format responses clearly.
"""


class TravelAgent:
    """
    ReAct-style travel agent using Groq LLM with tool calling.
    """
    
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            api_key=settings.GROQ_API_KEY,
        )
        self.tools = ALL_TOOLS
        self.llm_with_tools = self.llm.bind_tools(self.tools)
    
    async def run(
        self,
        user_message: str,
        conversation_history: list[dict] = None,
        max_iterations: int = 5
    ) -> tuple[str, list[str], dict]:
        """
        Process a user query through the agent loop.
        """
        system_prompt = SUPERVISOR_PROMPT.format(
            current_date=datetime.now().strftime("%A, %B %d, %Y")
        )
        
        messages = [SystemMessage(content=system_prompt)]
        
        if conversation_history:
            for msg in conversation_history[-10:]:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
        
        messages.append(HumanMessage(content=user_message))
        
        tools_used = []
        tools_called_this_session = set()  # Track which tools have been called
        iterations = 0
        
        while iterations < max_iterations:
            iterations += 1
            
            response = await self.llm_with_tools.ainvoke(messages)
            messages.append(response)
            
            # No tool calls - return response
            if not hasattr(response, "tool_calls") or not response.tool_calls:
                return response.content or "", tools_used, {
                    "iterations": iterations,
                    "tools_called": len(tools_used)
                }
            
            # Process tool calls
            new_tools_called = False
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                
                # Create a unique key for this tool call
                tool_key = f"{tool_name}:{str(sorted(tool_args.items()))}"
                
                # Skip if we already called this exact tool with same args
                if tool_key in tools_called_this_session:
                    messages.append(ToolMessage(
                        content="[Tool already called with these parameters - using previous result]",
                        tool_call_id=tool_call["id"]
                    ))
                    continue
                
                tools_called_this_session.add(tool_key)
                tools_used.append(tool_name)
                new_tools_called = True
                
                if tool_name in TOOL_MAP:
                    tool_func = TOOL_MAP[tool_name]
                    result = tool_func.invoke(tool_args)
                else:
                    result = f"Unknown tool: {tool_name}"
                
                messages.append(ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                ))
            
            # If no new tools were called, force final response
            if not new_tools_called:
                final_response = await self.llm.ainvoke(messages + [
                    HumanMessage(content="Now provide your final response based on the information gathered. Do not call any more tools.")
                ])
                return final_response.content or "", tools_used, {
                    "iterations": iterations,
                    "tools_called": len(tools_used)
                }
        
        # Max iterations - get final response without tools
        final_response = await self.llm.ainvoke(messages + [
            HumanMessage(content="Provide your final response now based on all the information gathered.")
        ])
        return final_response.content or "", tools_used, {
            "iterations": iterations,
            "tools_called": len(tools_used),
            "max_iterations_reached": True
        }


_agent: Optional[TravelAgent] = None


def get_travel_agent() -> TravelAgent:
    global _agent
    if _agent is None:
        _agent = TravelAgent()
    return _agent


async def process_travel_query(
    query: str,
    history: list[dict] = None
) -> tuple[str, list[str], dict]:
    agent = get_travel_agent()
    return await agent.run(query, history)
