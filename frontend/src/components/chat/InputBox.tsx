import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Sparkles, CloudSun, Plane, Hotel, MapPin } from 'lucide-react';
import { useChatStore } from '@/stores/chatStore';
import { sendChatMessage } from '@/lib/api';

const suggestions = [
  { label: 'Plan a trip ✨', icon: Sparkles },
  { label: 'Check weather 🌤️', icon: CloudSun },
  { label: 'Find flights ✈️', icon: Plane },
  { label: 'Search hotels 🏨', icon: Hotel },
  { label: 'Discover places 📍', icon: MapPin },
];

export function InputBox() {
  const [value, setValue] = useState('');
  const [showSuggestions, setShowSuggestions] = useState(true);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const { addMessage, isTyping, setTyping, activeConversationId, setConversationId } = useChatStore();

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = '56px';
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 240) + 'px';
    }
  }, [value]);

  const handleSend = async () => {
    if (!value.trim() || isTyping) return;
    
    const userMessage = value.trim();
    
    // Add user message
    addMessage({
      id: Math.random().toString(36).slice(2),
      role: 'user',
      content: userMessage,
      timestamp: new Date(),
    });
    setValue('');
    setShowSuggestions(false);
    setTyping(true);

    try {
      // Call the real backend API
      const response = await sendChatMessage(userMessage, activeConversationId || undefined);
      
      // Update conversation ID if this is a new conversation
      if (response.conversation_id && !activeConversationId) {
        setConversationId(response.conversation_id);
      }
      
      // Parse tools used from metadata
      const toolsUsed = response.message.metadata?.tools_used || [];
      const tools = toolsUsed.map((toolName: string, idx: number) => ({
        id: `tool-${idx}-${Date.now()}`,
        type: getToolType(toolName),
        name: formatToolName(toolName),
        status: 'complete' as const,
      }));

      // Add assistant message
      addMessage({
        id: response.message.id,
        role: 'assistant',
        content: response.message.content,
        timestamp: new Date(response.message.timestamp),
        tools: tools.length > 0 ? tools : undefined,
      });
    } catch (error) {
      // Add error message
      addMessage({
        id: Math.random().toString(36).slice(2),
        role: 'assistant',
        content: `Sorry, I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}. Please make sure the backend server is running on http://localhost:8000`,
        timestamp: new Date(),
      });
    } finally {
      setTyping(false);
    }
  };

  const handleSuggestion = (label: string) => {
    setValue(label.replace(/[✨🌤️✈️🏨📍]/g, '').trim());
    setShowSuggestions(false);
    textareaRef.current?.focus();
  };

  return (
    <div className="px-4 pb-6 pt-2">
      {/* Suggestions */}
      <AnimatePresence>
        {showSuggestions && !value && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            className="flex flex-wrap gap-2 mb-3 justify-center"
          >
            {suggestions.map((s) => (
              <button
                key={s.label}
                onClick={() => handleSuggestion(s.label)}
                className="px-4 py-2 rounded-full text-sm font-medium bg-card/80 backdrop-blur border border-border/50 text-foreground hover-lift hover:border-primary/30 transition-all"
              >
                {s.label}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Input */}
      <div className="glass-strong rounded-2xl gradient-border p-1">
        <div className="flex items-end gap-2 p-2">
          <textarea
            ref={textareaRef}
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder="Where shall we go today?"
            className="flex-1 bg-transparent resize-none text-foreground placeholder:text-muted-foreground focus:outline-none text-[15px] leading-relaxed px-3 py-2 min-h-[40px] max-h-[240px]"
            rows={1}
          />
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleSend}
            disabled={!value.trim() || isTyping}
            className="flex-shrink-0 w-10 h-10 rounded-xl bg-primary text-primary-foreground flex items-center justify-center disabled:opacity-40 transition-opacity"
          >
            {isTyping ? (
              <Sparkles className="w-4 h-4 animate-pulse" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </motion.button>
        </div>
      </div>
    </div>
  );
}

// Helper functions to map tool names to UI types
function getToolType(toolName: string): 'flight' | 'hotel' | 'weather' | 'activity' | 'restaurant' {
  if (toolName.includes('flight') || toolName.includes('airport')) return 'flight';
  if (toolName.includes('hotel')) return 'hotel';
  if (toolName.includes('weather')) return 'weather';
  if (toolName.includes('restaurant')) return 'restaurant';
  return 'activity';
}

function formatToolName(toolName: string): string {
  const names: Record<string, string> = {
    'flight_search': 'Searching flights ✈️',
    'airport_lookup': 'Looking up airports 🛫',
    'hotel_search': 'Finding hotels 🏨',
    'weather_current': 'Checking weather 🌤️',
    'weather_forecast': 'Getting forecast 📅',
    'activities_search': 'Finding activities 🎭',
    'restaurant_search': 'Finding restaurants 🍽️',
  };
  return names[toolName] || toolName;
}
