export type ToolType = 'flight' | 'hotel' | 'weather' | 'activity' | 'restaurant';

export interface ToolExecution {
  id: string;
  type: ToolType;
  name: string;
  status: 'pending' | 'running' | 'complete' | 'error';
  result?: FlightResult[] | HotelResult[] | WeatherResult | ActivityResult[];
}

export interface FlightResult {
  id: string;
  airline: string;
  flightNumber: string;
  origin: string;
  originCity: string;
  destination: string;
  destinationCity: string;
  departureTime: string;
  arrivalTime: string;
  duration: string;
  price: number;
  class: string;
  stops: number;
}

export interface HotelResult {
  id: string;
  name: string;
  image: string;
  rating: number;
  pricePerNight: number;
  location: string;
  amenities: string[];
}

export interface WeatherResult {
  city: string;
  temperature: number;
  condition: string;
  humidity: number;
  windSpeed: number;
  forecast: { day: string; high: number; low: number; condition: string }[];
}

export interface ActivityResult {
  id: string;
  name: string;
  image: string;
  duration: string;
  price: number;
  rating: number;
  category: string;
  description: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  tools?: ToolExecution[];
}

export interface Conversation {
  id: string;
  title: string;
  lastMessage: string;
  timestamp: Date;
  messages: ChatMessage[];
}
