/**
 * API Service - Connects frontend to backend AI Travel Agent
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface ChatResponse {
  conversation_id: string;
  message: {
    id: string;
    role: 'assistant' | 'user';
    content: string;
    timestamp: string;
    agent?: string;
    metadata?: {
      tools_used?: string[];
      iterations?: number;
      tools_called?: number;
    };
  };
  agents_used: string[];
  processing_time_ms: number;
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  services: {
    api: string;
    agent: string;
    tools: string;
    llm: string;
    amadeus: string;
    weather: string;
    search: string;
  };
}

export interface WeatherData {
  city: string;
  temperature: number;
  feels_like: number;
  condition: string;
  humidity: number;
  wind_speed: number;
  icon?: string;
}

export interface FlightData {
  flight_number: string;
  airline: string;
  origin: string;
  destination: string;
  departure_time: string;
  arrival_time: string;
  duration: string;
  price: number;
  currency: string;
  stops: number;
}

// ===========================================
// Chat API
// ===========================================

export async function sendChatMessage(
  message: string,
  conversationId?: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Network error' }));
    throw new Error(error.detail || 'Failed to send message');
  }

  return response.json();
}

// ===========================================
// Health Check
// ===========================================

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) {
    throw new Error('Backend is not healthy');
  }
  return response.json();
}

// ===========================================
// Direct Tool APIs (bypass agent)
// ===========================================

export async function getCurrentWeather(city: string): Promise<string> {
  const response = await fetch(
    `${API_BASE_URL}/api/tools/weather/current?city=${encodeURIComponent(city)}`
  );
  if (!response.ok) {
    throw new Error('Failed to get weather');
  }
  const data = await response.json();
  return data.data;
}

export async function getWeatherForecast(city: string, days: number = 5): Promise<string> {
  const response = await fetch(
    `${API_BASE_URL}/api/tools/weather/forecast?city=${encodeURIComponent(city)}&days=${days}`
  );
  if (!response.ok) {
    throw new Error('Failed to get forecast');
  }
  const data = await response.json();
  return data.data;
}

export async function searchFlights(
  origin: string,
  destination: string,
  departureDate: string,
  adults: number = 1,
  returnDate?: string
): Promise<string> {
  const params = new URLSearchParams({
    origin,
    destination,
    departure_date: departureDate,
    adults: adults.toString(),
  });
  if (returnDate) {
    params.append('return_date', returnDate);
  }

  const response = await fetch(`${API_BASE_URL}/api/tools/flights/search?${params}`);
  if (!response.ok) {
    throw new Error('Failed to search flights');
  }
  const data = await response.json();
  return data.data;
}

export async function lookupAirports(city: string): Promise<string> {
  const response = await fetch(
    `${API_BASE_URL}/api/tools/flights/airports?city=${encodeURIComponent(city)}`
  );
  if (!response.ok) {
    throw new Error('Failed to lookup airports');
  }
  const data = await response.json();
  return data.data;
}

export async function searchHotels(
  cityCode: string,
  checkIn: string,
  checkOut: string,
  adults: number = 1
): Promise<string> {
  const params = new URLSearchParams({
    city_code: cityCode,
    check_in: checkIn,
    check_out: checkOut,
    adults: adults.toString(),
  });

  const response = await fetch(`${API_BASE_URL}/api/tools/hotels/search?${params}`);
  if (!response.ok) {
    throw new Error('Failed to search hotels');
  }
  const data = await response.json();
  return data.data;
}

export async function searchActivities(
  destination: string,
  category: string = 'attractions'
): Promise<string> {
  const params = new URLSearchParams({
    destination,
    category,
  });

  const response = await fetch(`${API_BASE_URL}/api/tools/activities?${params}`);
  if (!response.ok) {
    throw new Error('Failed to search activities');
  }
  const data = await response.json();
  return data.data;
}

export async function searchRestaurants(
  destination: string,
  cuisine?: string,
  priceRange: string = 'moderate'
): Promise<string> {
  const params = new URLSearchParams({
    destination,
    price_range: priceRange,
  });
  if (cuisine) {
    params.append('cuisine', cuisine);
  }

  const response = await fetch(`${API_BASE_URL}/api/tools/restaurants?${params}`);
  if (!response.ok) {
    throw new Error('Failed to search restaurants');
  }
  const data = await response.json();
  return data.data;
}

// ===========================================
// Utility
// ===========================================

export function getApiBaseUrl(): string {
  return API_BASE_URL;
}
