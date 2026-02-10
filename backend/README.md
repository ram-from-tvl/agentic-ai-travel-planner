# 🌍 AI Travel Agent

A **true agentic AI travel assistant** powered by **Groq LLM** with **LangChain tool calling**. The AI agent dynamically selects and calls appropriate tools (APIs) based on your queries to provide real-time travel information.

## ✨ Features

- 🤖 **True Agentic System** - AI dynamically decides which tools to call based on your query
- 🛫 **Flight Search** - Real-time flight search via Amadeus API
- 🏨 **Hotel Search** - Find accommodations with pricing
- 🎭 **Activity Discovery** - Find attractions, tours, and restaurants via SerpAPI
- 🌤️ **Weather Forecasts** - Current weather and forecasts via OpenWeatherMap
- � **7 Intelligent Tools** - Agent has access to specialized tools it calls as needed
- ⚡ **FastAPI Backend** - Production-ready REST API

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                          │
│                 http://localhost:8000                       │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   Travel Agent (Groq LLM)                   │
│            llama-3.3-70b-versatile + Tool Calling           │
└─────────────────────┬───────────────────────────────────────┘
                      │
    ┌────────┬────────┼────────┬────────┬────────┐
    │        │        │        │        │        │
    ▼        ▼        ▼        ▼        ▼        ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│Flight│ │Airport│ │Hotel │ │Weather│ │Activ-│ │Rest- │
│Search│ │Lookup │ │Search│ │ Tools │ │ities │ │aurant│
└──────┘ └──────┘ └──────┘ └──────┘ └──────┘ └──────┘
    │        │        │        │        │        │
    ▼        ▼        ▼        ▼        ▼        ▼
┌──────────────────────────────────────────────────────────────┐
│           External APIs (Amadeus, OpenWeather, SerpAPI)      │
└──────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd ai-travel-agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file with your API keys:

```env
# Required: Groq (for AI - free tier available)
GROQ_API_KEY=your_groq_api_key

# Required: Amadeus (for flights/hotels)
AMADEUS_CLIENT_ID=your_client_id
AMADEUS_CLIENT_SECRET=your_client_secret

# Required: OpenWeatherMap (for weather)
OPENWEATHERMAP_API_KEY=your_openweather_key

# Required: SerpAPI (for activities/restaurants)
SERPAPI_API_KEY=your_serpapi_key

# Optional: Tavily (for web search fallback)
TAVILY_API_KEY=your_tavily_key
```

### 3. Run the Backend Server

```bash
cd api
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test the API

```bash
# Health check
curl http://localhost:8000/health

# Agentic chat - the AI decides which tools to use
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the weather in Tokyo?"}'

# Direct tool calls (bypass agent)
curl http://localhost:8000/api/tools/weather/current?city=Paris
```

## 🔑 Getting API Keys

### Groq (Required) - FREE TIER
1. Go to [Groq Console](https://console.groq.com/)
2. Sign up for free account
3. Create an API key
4. Free tier: Very generous rate limits

### Amadeus API (Required) - FREE TIER
1. Register at [Amadeus for Developers](https://developers.amadeus.com/register)
2. Create a new application
3. Copy your API Key and API Secret
4. Test environment: 2000 calls/month free

### OpenWeatherMap (Required) - FREE TIER
1. Sign up at [OpenWeatherMap](https://openweathermap.org/api)
2. Go to "API Keys" in your account
3. Generate a new key
4. Free tier: 1000 calls/day

### SerpAPI (Required for activities) - FREE TIER
1. Sign up at [SerpAPI](https://serpapi.com/)
2. Get your API key from dashboard
3. Free tier: 100 searches/month

## 📁 Project Structure

```
ai-travel-agent/
├── requirements.txt        # Dependencies
├── .env                    # Your API keys
├── api/
│   ├── app.py             # FastAPI application
│   ├── config.py          # Settings & configuration
│   ├── travel_agent.py    # Agentic AI system (Groq + LangChain)
│   └── agent_tools.py     # LangChain tool definitions
├── tools/
│   ├── amadeus_tools.py   # Amadeus API (flights/hotels)
│   ├── weather_tools.py   # OpenWeatherMap API
│   └── search_tools.py    # SerpAPI (activities/restaurants)
└── agents/                # Legacy agent modules
```

## 🔧 Available Tools

The agent has access to these tools and decides which to use:

| Tool | Description | Example Use |
|------|-------------|-------------|
| `flight_search` | Search flights between airports | "Find flights from JFK to CDG" |
| `airport_lookup` | Get airport codes for cities | "What airports are in Paris?" |
| `hotel_search` | Search hotels in a city | "Find hotels in Tokyo" |
| `weather_current` | Get current weather | "What's the weather in London?" |
| `weather_forecast` | Get multi-day forecast | "5-day forecast for Rome" |
| `activities_search` | Find attractions/tours | "Things to do in Barcelona" |
| `restaurant_search` | Find restaurants | "Best sushi in Tokyo" |

## 📡 API Endpoints

### Agentic Chat (Main Endpoint)
```
POST /api/chat
```
The AI agent analyzes your query and automatically calls relevant tools.

**Request:**
```json
{
  "message": "Plan a trip to Paris from NYC for March 15-20",
  "conversation_id": "optional-for-context"
}
```

**Response:**
```json
{
  "conversation_id": "conv_abc123",
  "message": {
    "role": "assistant",
    "content": "✈️ I found several flight options...",
    "metadata": {
      "tools_used": ["airport_lookup", "flight_search", "hotel_search"],
      "iterations": 3
    }
  },
  "agents_used": ["supervisor", "flight", "hotel"],
  "processing_time_ms": 5234
}
```

### Direct Tool Endpoints
Skip the agent and call tools directly:

```
GET /api/tools/weather/current?city=Tokyo
GET /api/tools/weather/forecast?city=Paris&days=5
GET /api/tools/flights/airports?city=London
GET /api/tools/flights/search?origin=JFK&destination=CDG&departure_date=2025-04-01
GET /api/tools/hotels/search?city_code=PAR&check_in=2025-04-01&check_out=2025-04-05
GET /api/tools/activities?destination=Rome&category=attractions
GET /api/tools/restaurants?destination=Tokyo&cuisine=sushi
```

## 💬 Example Queries

The agent handles natural language and figures out what to do:

```bash
# Weather queries
"What's the weather like in Tokyo?"
"Will it rain in Paris next week?"

# Flight queries
"Find flights from New York to London for April 10"
"Search for business class flights from LAX to Tokyo"

# Hotel queries
"Find hotels in Paris for March 15-20"

# Activity queries
"What can I do in Barcelona?"
"Find museums in Rome"
"Best restaurants in Tokyo"

# Complex multi-tool queries
"Plan a 5-day trip to Tokyo from NYC in April. I need flights, hotels, and activity suggestions."
```

## 🧪 Test Results

All endpoints tested and working:

| Test | Status | Response Time |
|------|--------|---------------|
| Weather (current) | ✅ Pass | ~2s |
| Weather (forecast) | ✅ Pass | ~2s |
| Flight search | ✅ Pass | ~20-30s |
| Airport lookup | ✅ Pass | ~3s |
| Restaurant search | ✅ Pass | ~9s |
| Complex trip planning | ✅ Pass | ~25s |

## 🛠️ Tech Stack

- **LLM**: Groq (llama-3.3-70b-versatile)
- **Framework**: LangChain with tool calling
- **Backend**: FastAPI + Uvicorn
- **APIs**: Amadeus, OpenWeatherMap, SerpAPI

## 📝 License

MIT License - feel free to use this for your own projects!

---

Built with ❤️ using Groq AI and LangChain

