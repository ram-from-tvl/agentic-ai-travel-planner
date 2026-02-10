# 🌍 AI Travel Agent

A full-stack **agentic AI travel assistant** powered by **Groq LLM** with a beautiful React frontend. The AI agent dynamically selects and calls appropriate tools (APIs) based on your queries to provide real-time travel information.

![AI Travel Agent](https://img.shields.io/badge/AI-Powered-blue) ![React](https://img.shields.io/badge/React-18-61dafb) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green) ![Groq](https://img.shields.io/badge/LLM-Groq-purple)

## ✨ Features

- 🤖 **True Agentic System** - AI dynamically decides which tools to call based on your query
- 🛫 **Flight Search** - Real-time flight search via Amadeus API
- 🏨 **Hotel Search** - Find accommodations with pricing
- 🎭 **Activity Discovery** - Find attractions, tours, and restaurants via SerpAPI
- 🌤️ **Weather Forecasts** - Current weather and forecasts via OpenWeatherMap
- 🔧 **7 Intelligent Tools** - Agent has access to specialized tools it calls as needed
- ⚡ **FastAPI Backend** - Production-ready REST API
- 🎨 **Beautiful React UI** - Modern, responsive chat interface

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    React Frontend (Port 8080)                   │
│                    Beautiful Chat Interface                      │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTP/REST
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FastAPI Backend (Port 8000)                    │
│                      /api/chat endpoint                          │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Travel Agent (Groq LLM)                       │
│              llama-3.3-70b-versatile + Tool Calling             │
└─────────────────────────────┬───────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
    ┌──────────┐       ┌──────────┐        ┌──────────┐
    │ Amadeus  │       │OpenWeather│       │ SerpAPI  │
    │(Flights) │       │ (Weather) │       │(Activities│
    └──────────┘       └──────────┘        └──────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or bun

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Gen-ai-project
```

### 2. Configure API Keys

Create a `.env` file in the `backend/` folder:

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
```

### 3. Start the Application

**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```bash
start.bat
```

**Or manually:**

```bash
# Terminal 1 - Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev
```

### 4. Open the Application

- **Frontend:** http://localhost:8080
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 🔑 Getting API Keys

### Groq (Required) - FREE TIER
1. Go to [Groq Console](https://console.groq.com/)
2. Sign up for free account
3. Create an API key

### Amadeus API (Required) - FREE TIER
1. Register at [Amadeus for Developers](https://developers.amadeus.com/register)
2. Create a new application
3. Copy your API Key and API Secret

### OpenWeatherMap (Required) - FREE TIER
1. Sign up at [OpenWeatherMap](https://openweathermap.org/api)
2. Generate a new key

### SerpAPI (Required for activities) - FREE TIER
1. Sign up at [SerpAPI](https://serpapi.com/)
2. Get your API key from dashboard

## 📁 Project Structure

```
Gen-ai-project/
├── start.sh                # Launch script (Linux/Mac)
├── start.bat               # Launch script (Windows)
├── README.md               # This file
│
├── backend/                # FastAPI Backend
│   ├── api/
│   │   ├── app.py         # Main FastAPI application
│   │   ├── config.py      # Settings & configuration
│   │   ├── travel_agent.py # Agentic AI system
│   │   └── agent_tools.py # LangChain tool definitions
│   ├── tools/             # API integrations
│   │   ├── amadeus_tools.py
│   │   ├── weather_tools.py
│   │   └── search_tools.py
│   ├── requirements.txt
│   └── .env               # API keys (create this)
│
└── frontend/              # React Frontend
    ├── src/
    │   ├── components/    # React components
    │   │   ├── chat/      # Chat UI components
    │   │   └── ui/        # shadcn/ui components
    │   ├── stores/        # Zustand state management
    │   ├── lib/           # API client & utilities
    │   └── pages/         # Page components
    ├── package.json
    └── .env               # Frontend config
```

## 💬 Example Queries

The agent handles natural language and figures out what to do:

```
"What's the weather like in Tokyo?"
"Find flights from New York to Paris for March 15"
"Search for hotels in Rome"
"What can I do in Barcelona?"
"Plan a 5-day trip to Tokyo from NYC"
"Find romantic restaurants in Paris"
```

## 🔧 Available Tools

| Tool | Description |
|------|-------------|
| `flight_search` | Search flights between airports |
| `airport_lookup` | Get airport codes for cities |
| `hotel_search` | Search hotels in a city |
| `weather_current` | Get current weather |
| `weather_forecast` | Get multi-day forecast |
| `activities_search` | Find attractions/tours |
| `restaurant_search` | Find restaurants |

## 🛠️ Tech Stack

**Backend:**
- Python 3.10+
- FastAPI
- LangChain + Groq
- Amadeus API
- OpenWeatherMap API
- SerpAPI

**Frontend:**
- React 18
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- Zustand (state management)
- Framer Motion (animations)

## 📝 License

MIT License - feel free to use this for your own projects!

---

Built with ❤️ using Groq AI, LangChain, React, and FastAPI
