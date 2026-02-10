import { create } from 'zustand';
import type { ChatMessage, Conversation, ToolExecution } from '@/types/chat';

interface ChatStore {
  conversations: Conversation[];
  activeConversationId: string | null;
  isTyping: boolean;
  sidebarOpen: boolean;
  agentPanelOpen: boolean;

  // Actions
  setActiveConversation: (id: string) => void;
  setConversationId: (id: string) => void;
  addMessage: (message: ChatMessage) => void;
  createConversation: (title?: string) => string;
  setTyping: (typing: boolean) => void;
  toggleSidebar: () => void;
  toggleAgentPanel: () => void;
}

const createId = () => Math.random().toString(36).slice(2, 10);

const DEMO_MESSAGES: ChatMessage[] = [
  {
    id: '1',
    role: 'assistant',
    content: "Welcome to Wanderly! ✨ I'm your AI travel companion. I can help you find flights, hotels, check weather, discover activities, and plan entire trips. Where shall we explore today?",
    timestamp: new Date(Date.now() - 60000),
  },
  {
    id: '2',
    role: 'user',
    content: "I'd like to plan a trip to Tokyo from New York, April 10-15",
    timestamp: new Date(Date.now() - 50000),
  },
  {
    id: '3',
    role: 'assistant',
    content: "What an exciting trip! 🗼 Let me search for the best options for your Tokyo adventure. I'll look into flights, hotels, and the weather forecast all at once.",
    timestamp: new Date(Date.now() - 45000),
    tools: [
      { id: 't1', type: 'flight', name: 'Searching flights NYC → TYO', status: 'complete' },
      { id: 't2', type: 'weather', name: 'Weather forecast for Tokyo', status: 'complete' },
      { id: 't3', type: 'hotel', name: 'Finding hotels in Tokyo', status: 'complete' },
    ],
  },
  {
    id: '4',
    role: 'assistant',
    content: "Here's what I found for your Tokyo trip! I've got some great flight options and highly-rated hotels in Shinjuku and Shibuya areas. The weather in April is lovely — cherry blossom season! 🌸",
    timestamp: new Date(Date.now() - 40000),
    tools: [
      {
        id: 't4', type: 'flight', name: 'Flight results', status: 'complete',
        result: [
          { id: 'f1', airline: 'ANA', flightNumber: 'NH 9', origin: 'JFK', originCity: 'New York', destination: 'NRT', destinationCity: 'Tokyo', departureTime: '11:00 AM', arrivalTime: '2:30 PM+1', duration: '14h 30m', price: 1249, class: 'Economy', stops: 0 },
          { id: 'f2', airline: 'JAL', flightNumber: 'JL 5', origin: 'JFK', originCity: 'New York', destination: 'HND', destinationCity: 'Tokyo', departureTime: '1:15 PM', arrivalTime: '4:45 PM+1', duration: '14h 30m', price: 1185, class: 'Economy', stops: 0 },
        ] as any
      },
      {
        id: 't5', type: 'weather', name: 'Tokyo Weather', status: 'complete',
        result: {
          city: 'Tokyo', temperature: 18, condition: 'Partly Cloudy', humidity: 62, windSpeed: 12,
          forecast: [
            { day: 'Apr 10', high: 19, low: 12, condition: 'Sunny' },
            { day: 'Apr 11', high: 21, low: 13, condition: 'Cloudy' },
            { day: 'Apr 12', high: 17, low: 11, condition: 'Rain' },
            { day: 'Apr 13', high: 20, low: 13, condition: 'Sunny' },
            { day: 'Apr 14', high: 22, low: 14, condition: 'Sunny' },
          ]
        } as any
      },
      {
        id: 't6', type: 'hotel', name: 'Hotel results', status: 'complete',
        result: [
          { id: 'h1', name: 'Park Hyatt Tokyo', image: '', rating: 4.8, pricePerNight: 420, location: 'Shinjuku', amenities: ['Spa', 'Pool', 'Restaurant', 'Bar'] },
          { id: 'h2', name: 'Shibuya Stream Hotel', image: '', rating: 4.5, pricePerNight: 185, location: 'Shibuya', amenities: ['WiFi', 'Gym', 'Restaurant'] },
        ] as any
      }
    ],
  },
];

const initialConversation: Conversation = {
  id: 'demo',
  title: 'Tokyo Trip Planning',
  lastMessage: "Here's what I found for your Tokyo trip!",
  timestamp: new Date(),
  messages: DEMO_MESSAGES,
};

export const useChatStore = create<ChatStore>((set, get) => ({
  conversations: [initialConversation],
  activeConversationId: 'demo',
  isTyping: false,
  sidebarOpen: true,
  agentPanelOpen: false,

  setActiveConversation: (id) => set({ activeConversationId: id }),
  
  setConversationId: (id) => set({ activeConversationId: id }),

  addMessage: (message) => {
    const { activeConversationId, conversations } = get();
    if (!activeConversationId) return;
    set({
      conversations: conversations.map((c) =>
        c.id === activeConversationId
          ? { ...c, messages: [...c.messages, message], lastMessage: message.content, timestamp: message.timestamp }
          : c
      ),
    });
  },

  createConversation: (title) => {
    const id = createId();
    const conv: Conversation = {
      id,
      title: title || 'New Conversation',
      lastMessage: '',
      timestamp: new Date(),
      messages: [],
    };
    set((s) => ({ conversations: [conv, ...s.conversations], activeConversationId: id }));
    return id;
  },

  setTyping: (typing) => set({ isTyping: typing }),
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  toggleAgentPanel: () => set((s) => ({ agentPanelOpen: !s.agentPanelOpen })),
}));
