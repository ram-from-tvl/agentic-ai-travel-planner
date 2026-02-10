"""
AI Travel Agent - FastAPI Application (Agentic Version)

A true agentic backend where AI agents dynamically call tools,
gather information, and synthesize comprehensive travel plans.
"""

import time
import asyncio
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json

from .config import settings
from .schemas import (
    ChatRequest, ChatResponse, Message, MessageRole,
    ConversationListResponse, ConversationStatus,
    FlightSearchRequest, HotelSearchRequest,
    WeatherRequest, ActivitySearchRequest,
    TripPlanRequest, HealthResponse, AgentType
)
from .conversation import conversation_manager
from .travel_agent import process_travel_query, get_travel_agent


# ===========================================
# Lifespan Management
# ===========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan."""
    print(f"""
╔══════════════════════════════════════════════════════════════════╗
║          🤖 AI Travel Agent - Agentic Backend                    ║
╠══════════════════════════════════════════════════════════════════╣
║  Version: {settings.API_VERSION}                                             ║
║  Model: {settings.LLM_MODEL}                          ║
║  Provider: Groq                                                  ║
║                                                                  ║
║  The agent will:                                                 ║
║    • Analyze your travel queries                                 ║
║    • Dynamically call tools (flights, hotels, weather, etc.)     ║
║    • Synthesize comprehensive travel plans                       ║
║                                                                  ║
║  API Documentation: http://{settings.HOST}:{settings.PORT}/docs               ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize the agent
    agent = get_travel_agent()
    print(f"✅ Travel Agent initialized with {len(agent.tools)} tools")
    print(f"🔑 Groq API Key: {'configured' if settings.GROQ_API_KEY else 'MISSING!'}")
    
    # Start background cleanup task
    cleanup_task = asyncio.create_task(periodic_cleanup())
    
    yield
    
    # Shutdown
    cleanup_task.cancel()
    print("👋 Shutting down...")


async def periodic_cleanup():
    """Periodically clean up expired conversations."""
    while True:
        await asyncio.sleep(300)
        cleaned = conversation_manager.cleanup_expired()
        if cleaned > 0:
            print(f"🧹 Cleaned up {cleaned} expired conversations")


# ===========================================
# FastAPI App
# ===========================================

app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="""
# 🌍 AI Travel Agent API

An **agentic AI system** for travel planning. The agent dynamically analyzes queries, 
calls appropriate tools (flights, hotels, weather, activities), and synthesizes 
comprehensive travel plans.

## 🤖 How It Works

1. **You ask** a travel-related question
2. **Agent analyzes** your query and determines what info is needed
3. **Agent calls tools** to fetch real-time data (flights, hotels, etc.)
4. **Agent synthesizes** all information into a helpful response

## 📚 Features

- ✈️ Flight search with real Amadeus data
- 🏨 Hotel search and recommendations  
- 🌤️ Weather forecasts for destinations
- 🎭 Activity and attraction discovery
- 🍽️ Restaurant recommendations
- 📋 Comprehensive trip planning

## 💬 Example Queries

- "Plan a trip from New York to Paris next month"
- "Find flights from LA to Tokyo for March 15-22"
- "What's the weather like in Barcelona?"
- "Recommend things to do in Rome"
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===========================================
# Health & Info Endpoints
# ===========================================

@app.get("/", tags=["Info"])
async def root():
    """API root - returns basic info."""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "type": "agentic",
        "description": "AI Travel Agent with dynamic tool calling",
        "model": settings.LLM_MODEL,
        "provider": "Groq",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    agent = get_travel_agent()
    
    services = {
        "api": "healthy",
        "agent": "ready",
        "tools": f"{len(agent.tools)} available",
        "llm": f"groq/{settings.LLM_MODEL}" if settings.GROQ_API_KEY else "missing",
        "amadeus": "configured" if settings.AMADEUS_CLIENT_ID else "missing",
        "weather": "configured" if settings.OPENWEATHERMAP_API_KEY else "missing",
        "search": "configured" if settings.TAVILY_API_KEY else "missing"
    }
    
    return HealthResponse(
        status="healthy",
        version=settings.API_VERSION,
        timestamp=datetime.utcnow(),
        services=services
    )


# ===========================================
# Main Chat Endpoint (Agentic)
# ===========================================

@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    🤖 **Main Agentic Chat Endpoint**
    
    Send a travel query and the AI agent will:
    1. Analyze your request
    2. Call appropriate tools (flights, hotels, weather, activities)
    3. Synthesize a comprehensive response
    
    **Example queries:**
    - "Plan a trip from NYC to Paris for next month"
    - "Find me flights from LAX to Tokyo"
    - "What's the weather in Barcelona?"
    - "Recommend restaurants in Rome"
    """
    start_time = time.time()
    
    # Get or create conversation
    if request.conversation_id:
        conversation = conversation_manager.get_conversation(request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        if conversation.status == ConversationStatus.EXPIRED:
            raise HTTPException(status_code=410, detail="Conversation has expired")
    else:
        conversation = conversation_manager.create_conversation()
    
    # Add user message
    conversation_manager.add_message(
        conversation.id,
        MessageRole.USER,
        request.message
    )
    
    # Get conversation history
    history = conversation_manager.get_messages_for_llm(conversation.id)
    
    # Process with the agentic system
    response_text, tools_used, metadata = await process_travel_query(
        request.message,
        history[:-1]  # Exclude the message we just added
    )
    
    # Map tools to agent types
    agents_used = [AgentType.SUPERVISOR]
    tool_to_agent = {
        "flight_search": AgentType.FLIGHT,
        "airport_lookup": AgentType.FLIGHT,
        "hotel_search": AgentType.HOTEL,
        "weather_current": AgentType.WEATHER,
        "weather_forecast": AgentType.WEATHER,
        "activities_search": AgentType.ACTIVITY,
        "restaurant_search": AgentType.ACTIVITY,
    }
    for tool in tools_used:
        agent_type = tool_to_agent.get(tool)
        if agent_type and agent_type not in agents_used:
            agents_used.append(agent_type)
    
    # Add assistant response
    assistant_message = conversation_manager.add_message(
        conversation.id,
        MessageRole.ASSISTANT,
        response_text,
        agent=agents_used[-1] if len(agents_used) > 1 else AgentType.SUPERVISOR,
        metadata={
            "tools_used": tools_used,
            **metadata
        }
    )
    
    processing_time = int((time.time() - start_time) * 1000)
    
    return ChatResponse(
        conversation_id=conversation.id,
        message=assistant_message,
        agents_used=agents_used,
        processing_time_ms=processing_time
    )


# ===========================================
# Streaming Chat Endpoint
# ===========================================

@app.post("/api/chat/stream", tags=["Chat"])
async def chat_stream(request: ChatRequest):
    """
    🌊 **Streaming Chat Endpoint**
    
    Same as /api/chat but streams the response using Server-Sent Events (SSE).
    
    **Events:**
    - `start`: Stream started, includes conversation_id
    - `tool_call`: Agent is calling a tool
    - `token`: Response token chunk
    - `end`: Stream complete, includes tools_used
    """
    # Get or create conversation
    if request.conversation_id:
        conversation = conversation_manager.get_conversation(request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = conversation_manager.create_conversation()
    
    # Add user message
    conversation_manager.add_message(
        conversation.id,
        MessageRole.USER,
        request.message
    )
    
    async def generate():
        history = conversation_manager.get_messages_for_llm(conversation.id)
        
        # Send start event
        yield f"data: {json.dumps({'event': 'start', 'conversation_id': conversation.id})}\n\n"
        
        # Process query
        response_text, tools_used, metadata = await process_travel_query(
            request.message,
            history[:-1]
        )
        
        # Send tool events
        for tool in tools_used:
            yield f"data: {json.dumps({'event': 'tool_call', 'tool': tool})}\n\n"
        
        # Stream response in chunks (simulate streaming for now)
        words = response_text.split(' ')
        for i, word in enumerate(words):
            chunk = word + (' ' if i < len(words) - 1 else '')
            yield f"data: {json.dumps({'event': 'token', 'data': chunk})}\n\n"
            await asyncio.sleep(0.02)  # Small delay for streaming effect
        
        # Save response
        conversation_manager.add_message(
            conversation.id,
            MessageRole.ASSISTANT,
            response_text,
            metadata={"tools_used": tools_used}
        )
        
        # Send end event
        yield f"data: {json.dumps({'event': 'end', 'tools_used': tools_used, 'metadata': metadata})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


# ===========================================
# Conversation Endpoints
# ===========================================

@app.get("/api/conversations", response_model=ConversationListResponse, tags=["Conversations"])
async def list_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[ConversationStatus] = None
):
    """List all conversations with pagination."""
    summaries, total = conversation_manager.list_conversations(page, page_size, status)
    return ConversationListResponse(
        conversations=summaries,
        total=total,
        page=page,
        page_size=page_size
    )


@app.get("/api/conversations/{conversation_id}", tags=["Conversations"])
async def get_conversation(conversation_id: str):
    """Get a specific conversation with full history."""
    conversation = conversation_manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@app.delete("/api/conversations/{conversation_id}", tags=["Conversations"])
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    if not conversation_manager.delete_conversation(conversation_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "deleted", "conversation_id": conversation_id}


# ===========================================
# Direct Tool Endpoints (Bypass Agent)
# ===========================================

@app.post("/api/tools/flights", tags=["Direct Tools"])
async def direct_flight_search(request: FlightSearchRequest):
    """
    🔧 **Direct Flight Search** (bypasses agent)
    
    Directly call the flight search tool without AI processing.
    Useful for programmatic access.
    """
    from .agent_tools import flight_search
    
    try:
        result = flight_search.invoke({
            "origin": request.origin,
            "destination": request.destination,
            "departure_date": request.departure_date,
            "adults": request.adults,
            "return_date": request.return_date,
            "cabin_class": request.cabin_class,
            "max_results": request.max_results
        })
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tools/hotels", tags=["Direct Tools"])
async def direct_hotel_search(request: HotelSearchRequest):
    """🔧 **Direct Hotel Search** (bypasses agent)"""
    from .agent_tools import hotel_search
    
    try:
        result = hotel_search.invoke({
            "city_code": request.city_code,
            "check_in_date": request.check_in_date,
            "check_out_date": request.check_out_date,
            "adults": request.adults,
            "rooms": request.rooms,
            "max_results": request.max_results
        })
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tools/weather", tags=["Direct Tools"])
async def direct_weather(request: WeatherRequest):
    """🔧 **Direct Weather Search** (bypasses agent)"""
    from .agent_tools import weather_current, weather_forecast
    
    try:
        current = weather_current.invoke({"city": request.city})
        forecast = None
        if request.forecast_days > 1:
            forecast = weather_forecast.invoke({
                "city": request.city,
                "days": request.forecast_days
            })
        return {"status": "success", "current": current, "forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tools/activities", tags=["Direct Tools"])
async def direct_activities(request: ActivitySearchRequest):
    """🔧 **Direct Activities Search** (bypasses agent)"""
    from .agent_tools import activities_search
    
    try:
        result = activities_search.invoke({
            "destination": request.destination,
            "category": request.category,
            "limit": request.limit
        })
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tools/airports/{city}", tags=["Direct Tools"])
async def direct_airport_lookup(city: str):
    """🔧 **Direct Airport Lookup** (bypasses agent)"""
    from .agent_tools import airport_lookup
    
    try:
        result = airport_lookup.invoke({"city_name": city})
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===========================================
# Agent Info Endpoint
# ===========================================

@app.get("/api/agent/info", tags=["Agent"])
async def get_agent_info():
    """
    📊 **Get Agent Information**
    
    Returns details about the agentic system, available tools, and capabilities.
    """
    agent = get_travel_agent()
    
    tools_info = []
    for tool in agent.tools:
        tools_info.append({
            "name": tool.name,
            "description": tool.description[:200] + "..." if len(tool.description) > 200 else tool.description
        })
    
    return {
        "name": "AI Travel Agent",
        "type": "ReAct Agent with Tool Calling",
        "model": settings.LLM_MODEL,
        "capabilities": [
            "Natural language understanding",
            "Dynamic tool selection",
            "Multi-step reasoning",
            "Travel plan synthesis"
        ],
        "tools": tools_info,
        "max_iterations": 10
    }


# ===========================================
# WebSocket Endpoint
# ===========================================

@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """
    🔌 **WebSocket Chat**
    
    Real-time bidirectional chat with the travel agent.
    """
    await websocket.accept()
    conversation_id = None
    
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            conversation_id = data.get("conversation_id", conversation_id)
            
            if not message:
                await websocket.send_json({"event": "error", "data": "Message is required"})
                continue
            
            # Get or create conversation
            if conversation_id:
                conversation = conversation_manager.get_conversation(conversation_id)
                if not conversation:
                    conversation = conversation_manager.create_conversation()
                    conversation_id = conversation.id
            else:
                conversation = conversation_manager.create_conversation()
                conversation_id = conversation.id
            
            # Add user message
            conversation_manager.add_message(
                conversation_id,
                MessageRole.USER,
                message
            )
            
            # Send start event
            await websocket.send_json({
                "event": "start",
                "conversation_id": conversation_id
            })
            
            # Process query
            history = conversation_manager.get_messages_for_llm(conversation_id)
            response_text, tools_used, metadata = await process_travel_query(
                message,
                history[:-1]
            )
            
            # Send tool events
            for tool in tools_used:
                await websocket.send_json({"event": "tool_call", "tool": tool})
            
            # Send response tokens
            words = response_text.split(' ')
            for word in words:
                await websocket.send_json({"event": "token", "data": word + " "})
                await asyncio.sleep(0.01)
            
            # Save response
            conversation_manager.add_message(
                conversation_id,
                MessageRole.ASSISTANT,
                response_text,
                metadata={"tools_used": tools_used}
            )
            
            # Send end event
            await websocket.send_json({
                "event": "end",
                "tools_used": tools_used,
                "metadata": metadata
            })
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected: {conversation_id}")
    except Exception as e:
        await websocket.send_json({"event": "error", "data": str(e)})


# ===========================================
# Error Handlers
# ===========================================

from fastapi.responses import JSONResponse

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "code": f"HTTP_{exc.status_code}",
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.DEBUG else None,
            "code": "INTERNAL_ERROR",
            "timestamp": datetime.utcnow().isoformat()
        }
    )
