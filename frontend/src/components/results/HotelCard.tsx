import { motion } from 'framer-motion';
import type { HotelResult } from '@/types/chat';
import { Star, MapPin } from 'lucide-react';

interface HotelCardProps {
  hotel: HotelResult;
}

export function HotelCard({ hotel }: HotelCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-2xl overflow-hidden hover-lift cursor-pointer group"
    >
      {/* Image placeholder */}
      <div className="h-28 bg-gradient-to-br from-primary/20 via-morning-sky/20 to-secondary/20 relative">
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-3xl">🏨</span>
        </div>
      </div>

      <div className="p-4">
        <h4 className="font-semibold text-sm text-foreground mb-1 group-hover:text-primary transition-colors">{hotel.name}</h4>

        <div className="flex items-center gap-1.5 text-xs text-muted-foreground mb-2">
          <MapPin className="w-3 h-3" />
          {hotel.location}
        </div>

        <div className="flex items-center gap-1 mb-3">
          <Star className="w-3.5 h-3.5 text-golden-hour fill-golden-hour" />
          <span className="text-xs font-semibold text-foreground">{hotel.rating}</span>
        </div>

        {/* Amenities */}
        <div className="flex flex-wrap gap-1 mb-3">
          {hotel.amenities.slice(0, 3).map((a) => (
            <span key={a} className="text-[10px] px-2 py-0.5 rounded-full bg-card text-muted-foreground">
              {a}
            </span>
          ))}
        </div>

        <div className="flex items-baseline gap-1">
          <span className="text-lg font-bold text-foreground">${hotel.pricePerNight}</span>
          <span className="text-[11px] text-muted-foreground">/ night</span>
        </div>
      </div>
    </motion.div>
  );
}
