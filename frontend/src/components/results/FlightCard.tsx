import { motion } from 'framer-motion';
import type { FlightResult } from '@/types/chat';
import { Plane } from 'lucide-react';

interface FlightCardProps {
  flight: FlightResult;
}

export function FlightCard({ flight }: FlightCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-2xl p-5 hover-lift cursor-pointer group"
    >
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold text-moonlit-blue bg-moonlit-blue/10 px-2.5 py-1 rounded-full">
          {flight.airline} · {flight.flightNumber}
        </span>
        <span className="text-xs text-muted-foreground">
          {flight.stops === 0 ? 'Direct' : `${flight.stops} stop${flight.stops > 1 ? 's' : ''}`}
        </span>
      </div>

      {/* Route timeline */}
      <div className="flex items-center gap-3 mb-4">
        <div className="text-center">
          <p className="text-lg font-semibold text-foreground">{flight.departureTime}</p>
          <p className="text-sm font-medium text-primary">{flight.origin}</p>
          <p className="text-[11px] text-muted-foreground">{flight.originCity}</p>
        </div>

        <div className="flex-1 flex items-center gap-1 px-2">
          <div className="h-[2px] flex-1 bg-gradient-to-r from-primary/40 to-moonlit-blue/40 rounded-full" />
          <Plane className="w-4 h-4 text-moonlit-blue -rotate-0 group-hover:translate-x-1 transition-transform" />
          <div className="h-[2px] flex-1 bg-gradient-to-r from-moonlit-blue/40 to-primary/40 rounded-full" />
        </div>

        <div className="text-center">
          <p className="text-lg font-semibold text-foreground">{flight.arrivalTime}</p>
          <p className="text-sm font-medium text-primary">{flight.destination}</p>
          <p className="text-[11px] text-muted-foreground">{flight.destinationCity}</p>
        </div>
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-xs text-muted-foreground">{flight.duration}</span>
          <span className="text-xs px-2 py-0.5 bg-card rounded-full text-muted-foreground">{flight.class}</span>
        </div>
        <p className="text-xl font-bold text-foreground">
          ${flight.price.toLocaleString()}
        </p>
      </div>
    </motion.div>
  );
}
