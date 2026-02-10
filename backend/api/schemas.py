"""
Pydantic models/schemas for API requests and responses.
"""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


# ===========================================
# Enums
# ===========================================

class MessageRole(str, Enum):
    """Message role in conversation."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class AgentType(str, Enum):
    """Types of specialized agents."""
    SUPERVISOR = "supervisor"
    FLIGHT = "flight"
    HOTEL = "hotel"
    ACTIVITY = "activity"
    WEATHER = "weather"
    ITINERARY = "itinerary"


class ConversationStatus(str, Enum):
    """Status of a conversation."""
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"


# ===========================================
# Request Models
# ===========================================

class ChatRequest(BaseModel):
    """Request body for chat endpoint."""
    message: str = Field(..., min_length=1, max_length=2000, description="User's message")
    conversation_id: Optional[str] = Field(None, description="Existing conversation ID for context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Find me flights from New York to Paris for March 15, 2026",
                "conversation_id": None
            }
        }


class TripPlanRequest(BaseModel):
    """Request body for comprehensive trip planning."""
    origin: str = Field(..., description="Origin city or airport code")
    destination: str = Field(..., description="Destination city or airport code")
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    return_date: Optional[str] = Field(None, description="Return date for round trips")
    travelers: int = Field(1, ge=1, le=9, description="Number of travelers")
    budget: Optional[float] = Field(None, description="Budget in USD")
    interests: Optional[list[str]] = Field(default=[], description="Travel interests")
    include_weather: bool = Field(True, description="Include weather forecast")
    include_activities: bool = Field(True, description="Include activity recommendations")
    
    class Config:
        json_schema_extra = {
            "example": {
                "origin": "JFK",
                "destination": "Paris",
                "departure_date": "2026-03-15",
                "return_date": "2026-03-22",
                "travelers": 2,
                "budget": 5000,
                "interests": ["museums", "food", "history"],
                "include_weather": True,
                "include_activities": True
            }
        }


class FlightSearchRequest(BaseModel):
    """Request body for flight search."""
    origin: str = Field(..., description="Origin airport code (e.g., JFK)")
    destination: str = Field(..., description="Destination airport code (e.g., CDG)")
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    return_date: Optional[str] = Field(None, description="Return date for round trips")
    adults: int = Field(1, ge=1, le=9)
    cabin_class: str = Field("ECONOMY", description="ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST")
    max_results: int = Field(5, ge=1, le=20)


class HotelSearchRequest(BaseModel):
    """Request body for hotel search."""
    city_code: str = Field(..., description="City IATA code (e.g., PAR)")
    check_in_date: str = Field(..., description="Check-in date (YYYY-MM-DD)")
    check_out_date: str = Field(..., description="Check-out date (YYYY-MM-DD)")
    adults: int = Field(1, ge=1, le=9)
    rooms: int = Field(1, ge=1, le=5)
    max_results: int = Field(5, ge=1, le=20)


class WeatherRequest(BaseModel):
    """Request body for weather information."""
    city: str = Field(..., description="City name")
    forecast_days: int = Field(5, ge=1, le=7, description="Number of days for forecast")


class ActivitySearchRequest(BaseModel):
    """Request body for activity search."""
    destination: str = Field(..., description="Destination city")
    category: str = Field("attractions", description="Category: attractions, tours, museums, outdoor, nightlife, food")
    limit: int = Field(5, ge=1, le=20)


# ===========================================
# Response Models
# ===========================================

class Message(BaseModel):
    """A single message in a conversation."""
    id: str
    role: MessageRole
    content: str
    timestamp: datetime
    agent: Optional[AgentType] = None
    metadata: Optional[dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    conversation_id: str
    message: Message
    agents_used: list[AgentType] = []
    processing_time_ms: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "conv_abc123",
                "message": {
                    "id": "msg_xyz789",
                    "role": "assistant",
                    "content": "I found 5 flights from New York to Paris...",
                    "timestamp": "2026-02-10T10:30:00Z",
                    "agent": "flight"
                },
                "agents_used": ["supervisor", "flight"],
                "processing_time_ms": 1250
            }
        }


class Conversation(BaseModel):
    """A full conversation with history."""
    id: str
    status: ConversationStatus
    created_at: datetime
    updated_at: datetime
    messages: list[Message]
    metadata: Optional[dict[str, Any]] = None


class ConversationSummary(BaseModel):
    """Summary of a conversation for listing."""
    id: str
    status: ConversationStatus
    created_at: datetime
    updated_at: datetime
    message_count: int
    last_message_preview: Optional[str] = None


class ConversationListResponse(BaseModel):
    """Response for listing conversations."""
    conversations: list[ConversationSummary]
    total: int
    page: int
    page_size: int


class FlightOption(BaseModel):
    """A flight search result."""
    id: str
    airline: str
    flight_number: str
    departure_airport: str
    arrival_airport: str
    departure_time: str
    arrival_time: str
    duration: str
    stops: int
    price: float
    currency: str
    cabin_class: str


class FlightSearchResponse(BaseModel):
    """Response from flight search."""
    flights: list[FlightOption]
    search_params: dict[str, Any]
    total_results: int


class HotelOption(BaseModel):
    """A hotel search result."""
    id: str
    name: str
    address: str
    rating: Optional[float]
    price_per_night: float
    currency: str
    amenities: list[str]


class HotelSearchResponse(BaseModel):
    """Response from hotel search."""
    hotels: list[HotelOption]
    search_params: dict[str, Any]
    total_results: int


class WeatherInfo(BaseModel):
    """Weather information."""
    city: str
    date: str
    temperature_celsius: float
    temperature_fahrenheit: float
    feels_like_celsius: float
    feels_like_fahrenheit: float
    humidity: int
    description: str
    wind_speed: float
    packing_tip: Optional[str] = None


class WeatherResponse(BaseModel):
    """Response from weather endpoint."""
    current: WeatherInfo
    forecast: Optional[list[WeatherInfo]] = None


class Activity(BaseModel):
    """An activity/attraction."""
    id: str
    name: str
    category: str
    description: str
    url: Optional[str] = None
    rating: Optional[float] = None


class ActivitySearchResponse(BaseModel):
    """Response from activity search."""
    activities: list[Activity]
    destination: str
    category: str
    total_results: int


class TripPlan(BaseModel):
    """A comprehensive trip plan."""
    id: str
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str]
    travelers: int
    flights: Optional[FlightSearchResponse] = None
    hotels: Optional[HotelSearchResponse] = None
    weather: Optional[WeatherResponse] = None
    activities: Optional[ActivitySearchResponse] = None
    itinerary: Optional[str] = None
    estimated_budget: Optional[float] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime
    services: dict[str, str]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    code: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ===========================================
# Streaming Models
# ===========================================

class StreamEvent(BaseModel):
    """A streaming event."""
    event: str  # "start", "token", "agent_switch", "tool_call", "end", "error"
    data: Any
    timestamp: datetime = Field(default_factory=datetime.utcnow)
