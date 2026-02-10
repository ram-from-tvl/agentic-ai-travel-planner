import { motion } from 'framer-motion';
import type { ChatMessage as ChatMessageType } from '@/types/chat';
import { ToolExecutionCard } from './ToolExecutionCard';
import { FlightCard } from '../results/FlightCard';
import { WeatherWidget } from '../results/WeatherWidget';
import { HotelCard } from '../results/HotelCard';
import type { FlightResult, WeatherResult, HotelResult } from '@/types/chat';

interface MessageBubbleProps {
  message: ChatMessageType;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: 'easeOut' }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-2`}>
        {/* Message bubble */}
        <div
          className={`px-5 py-3.5 rounded-2xl leading-relaxed text-[15px] ${
            isUser
              ? 'bg-secondary/20 text-foreground rounded-br-md'
              : 'bg-morning-sky/15 text-foreground rounded-bl-md'
          }`}
        >
          {message.content}
        </div>

        {/* Tool executions */}
        {message.tools && message.tools.length > 0 && (
          <div className="flex flex-col gap-2 w-full">
            {message.tools.map((tool) => (
              <div key={tool.id}>
                {/* Tool status card */}
                {!tool.result && <ToolExecutionCard tool={tool} />}

                {/* Rich results */}
                {tool.result && tool.type === 'flight' && Array.isArray(tool.result) && (
                  <div className="flex flex-col gap-2">
                    {(tool.result as FlightResult[]).map((flight) => (
                      <FlightCard key={flight.id} flight={flight} />
                    ))}
                  </div>
                )}
                {tool.result && tool.type === 'weather' && !Array.isArray(tool.result) && (
                  <WeatherWidget weather={tool.result as WeatherResult} />
                )}
                {tool.result && tool.type === 'hotel' && Array.isArray(tool.result) && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {(tool.result as HotelResult[]).map((hotel) => (
                      <HotelCard key={hotel.id} hotel={hotel} />
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Timestamp */}
        <span className="text-[11px] text-muted-foreground px-2">
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </motion.div>
  );
}
