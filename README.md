# Agentic AI Travel Planner

A production-ready, full-stack travel assistant application built with an agentic AI architecture. The system leverages Large Language Models (LLMs) with autonomous tool-calling capabilities to provide real-time travel planning services including flight search, hotel booking, weather forecasts, and activity recommendations.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![LangChain](https://img.shields.io/badge/LangChain-Enabled-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Backend Implementation](#backend-implementation)
- [API Reference](#api-reference)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Technology Stack](#technology-stack)
- [License](#license)

## Overview

This application implements an agentic AI system where the LLM autonomously determines which tools to invoke based on user queries. Unlike traditional chatbots with predefined response flows, the agent dynamically orchestrates API calls to external services, synthesizes the results, and provides contextually relevant responses.

### Key Capabilities

- **Autonomous Tool Selection**: The AI agent evaluates user intent and selects appropriate tools without explicit routing logic
- **Flight Search Integration**: Real-time flight availability and pricing via Amadeus GDS API
- **Hotel Search**: Accommodation search with detailed property information
- **Weather Services**: Current conditions and multi-day forecasts via OpenWeatherMap
- **Activity Discovery**: Local attractions, tours, and restaurant recommendations via SerpAPI
- **Conversational Interface**: Natural language processing for complex travel queries

## Architecture

The system follows a three-tier architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Presentation Layer                              │
│                  React SPA (Port 8080)                              │
│         TypeScript | Tailwind CSS | Zustand State Management        │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │ REST API (JSON)
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     Application Layer                               │
│                  FastAPI Server (Port 8000)                         │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    Travel Agent Core                         │   │
│  │           LangChain Agent + Groq LLM Integration            │   │
│  │              (llama-3.3-70b-versatile model)                │   │
│  └─────────────────────────────┬───────────────────────────────┘   │
│                                │                                    │
│  ┌─────────────────────────────┴───────────────────────────────┐   │
│  │                     Tool Registry                            │   │
│  │  flight_search | hotel_search | weather_current | etc.      │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
          ┌───────────────────────┼───────────────────────┐
          ▼                       ▼                       ▼
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│   Amadeus API    │   │  OpenWeatherMap  │   │     SerpAPI      │
│  (GDS Services)  │   │    (Weather)     │   │ (Search/Places)  │
└──────────────────┘   └──────────────────┘   └──────────────────┘
```

## Backend Implementation

### Agent Architecture

The backend implements a ReAct (Reasoning and Acting) agent pattern using LangChain. The agent operates in a loop of:

1. **Reasoning**: Analyzing the user query and current context
2. **Tool Selection**: Determining which tool(s) to invoke
3. **Execution**: Calling the selected tool with appropriate parameters
4. **Synthesis**: Combining results into a coherent response

### Core Components

**Travel Agent (`api/travel_agent.py`)**
- Initializes the LangChain agent with Groq LLM backend
- Manages conversation context and tool orchestration
- Handles streaming responses for real-time UI updates

**Tool Definitions (`api/agent_tools.py`)**
- LangChain `@tool` decorated functions
- Input validation using Pydantic schemas
- Error handling and graceful degradation

**API Integrations (`tools/`)**
- `amadeus_tools.py`: Flight and hotel search via Amadeus Self-Service APIs
- `weather_tools.py`: Weather data retrieval and formatting
- `search_tools.py`: SerpAPI integration for activities and restaurants

### Tool Registry

| Tool Name | Function | External API |
|-----------|----------|--------------|
| `flight_search` | Search available flights between airports | Amadeus Flight Offers |
| `airport_lookup` | Resolve city names to IATA airport codes | Amadeus Airport Search |
| `hotel_search` | Find hotels with availability and rates | Amadeus Hotel Search |
| `weather_current` | Retrieve current weather conditions | OpenWeatherMap Current |
| `weather_forecast` | Get multi-day weather forecast | OpenWeatherMap Forecast |
| `activities_search` | Find local attractions and tours | SerpAPI Google Search |
| `restaurant_search` | Search for restaurants and dining | SerpAPI Google Maps |

## API Reference

### Endpoints

#### POST `/api/chat`
Process a user message and return the agent's response.

**Request Body:**
```json
{
  "message": "Find flights from New York to London for March 15",
  "conversation_id": "optional-uuid"
}
```

**Response:**
```json
{
  "response": "I found several flight options...",
  "tool_calls": [
    {
      "tool": "airport_lookup",
      "input": {"city": "New York"},
      "output": {"code": "JFK", "name": "John F. Kennedy International"}
    },
    {
      "tool": "flight_search",
      "input": {"origin": "JFK", "destination": "LHR", "date": "2024-03-15"},
      "output": {...}
    }
  ],
  "conversation_id": "uuid"
}
```

#### GET `/api/health`
Health check endpoint for monitoring.

#### GET `/docs`
Interactive API documentation (Swagger UI).

## Installation

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- npm, yarn, or bun package manager

### Quick Start

**Linux/macOS:**
```bash
git clone https://github.com/ram-from-tvl/agentic-ai-travel-planner.git
cd agentic-ai-travel-planner
chmod +x start.sh
./start.sh
```

**Windows:**
```bash
git clone https://github.com/ram-from-tvl/agentic-ai-travel-planner.git
cd agentic-ai-travel-planner
start.bat
```

### Manual Installation

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Configuration

Create a `.env` file in the `backend/` directory:

```env
# LLM Provider (Groq)
GROQ_API_KEY=your_groq_api_key

# Travel APIs (Amadeus)
AMADEUS_CLIENT_ID=your_amadeus_client_id
AMADEUS_CLIENT_SECRET=your_amadeus_client_secret

# Weather API (OpenWeatherMap)
OPENWEATHERMAP_API_KEY=your_openweathermap_key

# Search API (SerpAPI)
SERPAPI_API_KEY=your_serpapi_key
```

### Obtaining API Keys

| Service | Registration URL | Tier |
|---------|------------------|------|
| Groq | [console.groq.com](https://console.groq.com/) | Free |
| Amadeus | [developers.amadeus.com](https://developers.amadeus.com/register) | Free (Test) |
| OpenWeatherMap | [openweathermap.org/api](https://openweathermap.org/api) | Free |
| SerpAPI | [serpapi.com](https://serpapi.com/) | Free (100 searches/month) |

## Usage

Once running, access the application at:

- **Web Interface**: http://localhost:8080
- **API Server**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Example Queries

```
"What's the weather forecast for Tokyo next week?"
"Find flights from San Francisco to Paris departing March 15"
"Search for 4-star hotels in Rome near the Colosseum"
"What are the top attractions in Barcelona?"
"Plan a 5-day itinerary for Tokyo including restaurants"
```

## Project Structure

```
agentic-ai-travel-planner/
├── backend/
│   ├── api/
│   │   ├── app.py              # FastAPI application entry point
│   │   ├── config.py           # Environment configuration
│   │   ├── travel_agent.py     # LangChain agent implementation
│   │   ├── agent_tools.py      # Tool definitions and schemas
│   │   ├── orchestrator.py     # Request orchestration
│   │   └── schemas.py          # Pydantic request/response models
│   ├── tools/
│   │   ├── amadeus_tools.py    # Amadeus API integration
│   │   ├── weather_tools.py    # OpenWeatherMap integration
│   │   └── search_tools.py     # SerpAPI integration
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── chat/           # Chat interface components
│   │   │   └── ui/             # Reusable UI components
│   │   ├── stores/             # Zustand state management
│   │   ├── lib/                # API client and utilities
│   │   └── pages/              # Route components
│   ├── package.json
│   └── vite.config.ts
│
├── start.sh                    # Unix launch script
├── start.bat                   # Windows launch script
└── README.md
```

## Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| Python 3.10+ | Runtime environment |
| FastAPI | Async web framework |
| LangChain | Agent orchestration framework |
| Groq | LLM inference (llama-3.3-70b-versatile) |
| Pydantic | Data validation and serialization |
| httpx | Async HTTP client |

### Frontend
| Technology | Purpose |
|------------|---------|
| React 18 | UI framework |
| TypeScript | Type-safe JavaScript |
| Vite | Build tool and dev server |
| Tailwind CSS | Utility-first styling |
| shadcn/ui | Component library |
| Zustand | State management |
| Framer Motion | Animations |

### External APIs
| API | Provider | Purpose |
|-----|----------|---------|
| Flight Offers Search | Amadeus | Flight availability and pricing |
| Hotel Search | Amadeus | Accommodation search |
| Current Weather | OpenWeatherMap | Real-time weather data |
| Forecast | OpenWeatherMap | Multi-day predictions |
| Google Search | SerpAPI | Activities and attractions |
| Google Maps | SerpAPI | Restaurant search |

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

Developed by [Ramkumar R](https://github.com/ram-from-tvl)
