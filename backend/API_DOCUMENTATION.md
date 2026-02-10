# 📚 AI Travel Agent - API Documentation

Complete API reference for integrating with the AI Travel Agent backend.

## 📌 Overview

| Info | Value |
|------|-------|
| **Base URL** | `http://localhost:8000` |
| **API Version** | 1.0.0 |
| **Authentication** | None (configure for production) |
| **Content-Type** | `application/json` |

## 🔗 Quick Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/chat` | POST | Send message to AI |
| `/api/chat/stream` | POST | Streaming chat (SSE) |
| `/api/conversations` | GET | List conversations |
| `/api/conversations/{id}` | GET | Get conversation |
| `/api/conversations/{id}` | DELETE | Delete conversation |
| `/api/flights/search` | POST | Search flights |
| `/api/airports/{city}` | GET | Get airport codes |
| `/api/hotels/search` | POST | Search hotels |
| `/api/weather` | POST | Get weather + forecast |
| `/api/weather/{city}` | GET | Get current weather |
| `/api/activities/search` | POST | Search activities |
| `/api/activities/{dest}` | GET | Get activities |
| `/api/restaurants/{dest}` | GET | Get restaurants |
| `/api/trip/plan` | POST | Plan complete trip |
| `/ws/chat` | WS | WebSocket chat |

---

## 💬 Chat Endpoints

### POST `/api/chat`

Send a message to the AI travel agent.

**Request:**
```json
{
  "message": "Find me flights from New York to Paris for March 15, 2026",
  "conversation_id": null
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | ✅ | User message (1-2000 chars) |
| `conversation_id` | string | ❌ | Existing conversation ID |

**Response:**
```json
{
  "conversation_id": "conv_9d77d576bab0",
  "message": {
    "id": "msg_a0a1741549bc",
    "role": "assistant",
    "content": "I found 5 flights from New York to Paris...",
    "timestamp": "2026-02-10T10:30:00Z",
    "agent": "flight",
    "metadata": null
  },
  "agents_used": ["supervisor", "flight"],
  "processing_time_ms": 1250
}
```

### POST `/api/chat/stream`

Streaming chat with Server-Sent Events (SSE).

**Request:** Same as `/api/chat`

**Response (SSE stream):**
```
data: {"event": "start", "conversation_id": "conv_abc123"}

data: {"event": "token", "data": "I"}

data: {"event": "token", "data": " found"}

data: {"event": "end", "agents_used": ["supervisor", "flight"]}
```

**Events:**
| Event | Description |
|-------|-------------|
| `start` | Stream started, includes `conversation_id` |
| `token` | Token chunk, includes `data` |
| `end` | Stream complete, includes `agents_used` |
| `error` | Error occurred, includes `data` |

---

## 📝 Conversation Endpoints

### GET `/api/conversations`

List all conversations.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | int | 1 | Page number (≥1) |
| `page_size` | int | 20 | Results per page (1-100) |
| `status` | string | - | Filter: `active`, `completed`, `expired` |

**Response:**
```json
{
  "conversations": [
    {
      "id": "conv_9d77d576bab0",
      "status": "active",
      "created_at": "2026-02-09T19:49:34.629677",
      "updated_at": "2026-02-09T19:50:11.832677",
      "message_count": 2,
      "last_message_preview": "I found 5 flights..."
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20
}
```

### GET `/api/conversations/{conversation_id}`

Get full conversation with all messages.

### DELETE `/api/conversations/{conversation_id}`

Delete a conversation.

**Response:**
```json
{
  "status": "deleted",
  "conversation_id": "conv_abc123"
}
```

### POST `/api/conversations/{conversation_id}/complete`

Mark conversation as completed.

---

## ✈️ Flight Endpoints

### POST `/api/flights/search`

Search for flights.

**Request:**
```json
{
  "origin": "JFK",
  "destination": "CDG",
  "departure_date": "2026-04-15",
  "return_date": null,
  "adults": 1,
  "cabin_class": "ECONOMY",
  "max_results": 5
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `origin` | string | ✅ | - | Origin airport code |
| `destination` | string | ✅ | - | Destination airport code |
| `departure_date` | string | ✅ | - | Date (YYYY-MM-DD) |
| `return_date` | string | ❌ | null | Return date for round trip |
| `adults` | int | ❌ | 1 | Number of adults (1-9) |
| `cabin_class` | string | ❌ | ECONOMY | ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST |
| `max_results` | int | ❌ | 5 | Max results (1-20) |

**Response:**
```json
{
  "status": "success",
  "data": "**✈️ Flights from JFK to CDG on 2026-04-15:**\n\n**Option 1:** 6X1563\n   💰 Price: EUR 54.55...",
  "search_params": {
    "origin": "JFK",
    "destination": "CDG",
    ...
  }
}
```

### GET `/api/airports/{city}`

Get airport codes for a city.

**Example:** `GET /api/airports/Paris`

**Response:**
```json
{
  "status": "success",
  "data": "**✈️ Airports for 'Paris':**\n\n**CDG** - Paris Charles De Gaulle..."
}
```

---

## 🏨 Hotel Endpoints

### POST `/api/hotels/search`

Search for hotels.

**Request:**
```json
{
  "city_code": "PAR",
  "check_in_date": "2026-04-15",
  "check_out_date": "2026-04-20",
  "adults": 2,
  "rooms": 1,
  "max_results": 5
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `city_code` | string | ✅ | - | City IATA code (e.g., PAR, LON, NYC) |
| `check_in_date` | string | ✅ | - | Check-in date (YYYY-MM-DD) |
| `check_out_date` | string | ✅ | - | Check-out date (YYYY-MM-DD) |
| `adults` | int | ❌ | 1 | Number of adults (1-9) |
| `rooms` | int | ❌ | 1 | Number of rooms (1-5) |
| `max_results` | int | ❌ | 5 | Max results (1-20) |

---

## 🌤️ Weather Endpoints

### POST `/api/weather`

Get weather with optional forecast.

**Request:**
```json
{
  "city": "Paris",
  "forecast_days": 5
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `city` | string | ✅ | - | City name |
| `forecast_days` | int | ❌ | 5 | Forecast days (1-7) |

**Response:**
```json
{
  "status": "success",
  "current": "**☀️ Current Weather in Paris:**\n\n🌡️ Temperature: 8°C...",
  "forecast": "**📅 5-Day Forecast for Paris:**..."
}
```

### GET `/api/weather/{city}`

Get current weather (simple endpoint).

**Example:** `GET /api/weather/Tokyo`

**Response:**
```json
{
  "status": "success",
  "data": "**☀️ Current Weather in Tokyo:**\n\n🌡️ Temperature: 1.2°C / 34.1°F\n😊 Feels like: 1.2°C...\n☁️ Conditions: Clear Sky\n💧 Humidity: 63%\n💨 Wind: 0.45 m/s\n\n**Packing tip:** Bundle up!..."
}
```

---

## 🎭 Activity Endpoints

### POST `/api/activities/search`

Search for activities and attractions.

**Request:**
```json
{
  "destination": "Paris",
  "category": "attractions",
  "limit": 5
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `destination` | string | ✅ | - | City name |
| `category` | string | ❌ | attractions | See categories below |
| `limit` | int | ❌ | 5 | Max results (1-20) |

**Categories:** `attractions`, `tours`, `museums`, `outdoor`, `nightlife`, `food`

### GET `/api/activities/{destination}`

Get activities (simple endpoint).

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `category` | string | attractions | Category filter |
| `limit` | int | 5 | Max results |

**Example:** `GET /api/activities/Paris?category=museums&limit=10`

### GET `/api/restaurants/{destination}`

Get restaurant recommendations.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cuisine` | string | null | Cuisine type |
| `price_range` | string | moderate | budget, moderate, upscale |
| `limit` | int | 5 | Max results |

**Example:** `GET /api/restaurants/Tokyo?cuisine=sushi&price_range=moderate&limit=5`

---

## 📋 Trip Planning

### POST `/api/trip/plan`

Create a comprehensive trip plan aggregating all services.

**Request:**
```json
{
  "origin": "JFK",
  "destination": "Paris",
  "departure_date": "2026-05-01",
  "return_date": "2026-05-07",
  "travelers": 2,
  "budget": 5000,
  "interests": ["museums", "food", "history"],
  "include_weather": true,
  "include_activities": true
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `origin` | string | ✅ | - | Origin city/airport |
| `destination` | string | ✅ | - | Destination city/airport |
| `departure_date` | string | ✅ | - | Departure date |
| `return_date` | string | ❌ | null | Return date |
| `travelers` | int | ❌ | 1 | Number of travelers (1-9) |
| `budget` | float | ❌ | null | Budget in USD |
| `interests` | array | ❌ | [] | Travel interests |
| `include_weather` | bool | ❌ | true | Include weather forecast |
| `include_activities` | bool | ❌ | true | Include activities |

**Response:**
```json
{
  "status": "success",
  "trip_plan": {
    "id": "trip_20260210021928",
    "origin": "JFK",
    "destination": "Paris",
    "departure_date": "2026-05-01",
    "return_date": "2026-05-07",
    "travelers": 2,
    "flights": "...",
    "hotels": "...",
    "weather": "...",
    "activities": "..."
  }
}
```

---

## 🔌 WebSocket

### WS `/ws/chat`

Real-time bidirectional chat.

**Client Message:**
```json
{
  "message": "What's the weather in Tokyo?",
  "conversation_id": "conv_abc123"
}
```

**Server Messages:**
```json
{"event": "start", "conversation_id": "conv_abc123"}
{"event": "token", "data": "The"}
{"event": "token", "data": " weather"}
{"event": "token", "data": " in"}
{"event": "token", "data": " Tokyo"}
{"event": "end", "agents_used": ["supervisor", "weather"]}
```

**JavaScript Example:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat');
let conversationId = null;

ws.onopen = () => {
  ws.send(JSON.stringify({
    message: "Find hotels in Paris",
    conversation_id: conversationId
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  switch (data.event) {
    case 'start':
      conversationId = data.conversation_id;
      break;
    case 'token':
      process.stdout.write(data.data);
      break;
    case 'end':
      console.log('\n\nAgents used:', data.agents_used);
      break;
    case 'error':
      console.error('Error:', data.data);
      break;
  }
};
```

---

## ❌ Error Handling

All errors follow this format:

```json
{
  "error": "Error description",
  "code": "ERROR_CODE",
  "timestamp": "2026-02-09T10:00:00Z"
}
```

**HTTP Status Codes:**
| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad request / Validation error |
| 404 | Resource not found |
| 410 | Conversation expired |
| 422 | Unprocessable entity |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

**Error Codes:**
| Code | Description |
|------|-------------|
| `HTTP_4xx` | HTTP error |
| `VALIDATION_ERROR` | Request validation failed |
| `INTERNAL_ERROR` | Server error |

---

## 🎨 Frontend Integration Examples

### React + Fetch

```jsx
const [messages, setMessages] = useState([]);
const [conversationId, setConversationId] = useState(null);

const sendMessage = async (text) => {
  const response = await fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: text,
      conversation_id: conversationId
    })
  });
  
  const data = await response.json();
  setConversationId(data.conversation_id);
  setMessages(prev => [...prev, data.message]);
};
```

### React + SSE Streaming

```jsx
const sendMessageStreaming = async (text) => {
  const response = await fetch('http://localhost:8000/api/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text, conversation_id: conversationId })
  });
  
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    const lines = chunk.split('\n');
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6));
        if (data.event === 'token') {
          appendToCurrentMessage(data.data);
        }
      }
    }
  }
};
```

### React + WebSocket

```jsx
const wsRef = useRef(null);

useEffect(() => {
  wsRef.current = new WebSocket('ws://localhost:8000/ws/chat');
  
  wsRef.current.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.event === 'start') {
      setConversationId(data.conversation_id);
    } else if (data.event === 'token') {
      appendToMessage(data.data);
    } else if (data.event === 'end') {
      finalizeMessage(data.agents_used);
    }
  };
  
  return () => wsRef.current?.close();
}, []);

const sendMessage = (text) => {
  wsRef.current.send(JSON.stringify({
    message: text,
    conversation_id: conversationId
  }));
};
```

---

## 🔧 cURL Examples

```bash
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the weather in Paris?"}'

# Weather
curl "http://localhost:8000/api/weather/Tokyo"

# Flight search
curl -X POST http://localhost:8000/api/flights/search \
  -H "Content-Type: application/json" \
  -d '{"origin": "JFK", "destination": "CDG", "departure_date": "2026-04-15"}'

# Activities
curl "http://localhost:8000/api/activities/Paris?category=museums&limit=5"

# Restaurants
curl "http://localhost:8000/api/restaurants/Tokyo?cuisine=sushi"

# Trip plan
curl -X POST http://localhost:8000/api/trip/plan \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "JFK",
    "destination": "Paris",
    "departure_date": "2026-05-01",
    "return_date": "2026-05-07",
    "travelers": 2,
    "include_weather": true,
    "include_activities": true
  }'
```

---

## 📖 Interactive Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json
