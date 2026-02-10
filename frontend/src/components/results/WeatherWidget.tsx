import { motion } from 'framer-motion';
import type { WeatherResult } from '@/types/chat';
import { CloudSun, Droplets, Wind, Sun, Cloud, CloudRain } from 'lucide-react';

const weatherIcons: Record<string, typeof Sun> = {
  Sunny: Sun,
  Cloudy: Cloud,
  'Partly Cloudy': CloudSun,
  Rain: CloudRain,
};

interface WeatherWidgetProps {
  weather: WeatherResult;
}

export function WeatherWidget({ weather }: WeatherWidgetProps) {
  const CurrentIcon = weatherIcons[weather.condition] || CloudSun;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-2xl p-5 hover-lift"
    >
      {/* Current weather */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h4 className="text-sm font-semibold text-foreground mb-0.5">{weather.city}</h4>
          <p className="text-3xl font-bold text-foreground">{weather.temperature}°C</p>
          <p className="text-sm text-muted-foreground">{weather.condition}</p>
        </div>
        <CurrentIcon className="w-14 h-14 text-golden-hour" />
      </div>

      {/* Stats */}
      <div className="flex gap-4 mb-4">
        <div className="flex items-center gap-1.5 text-sm text-muted-foreground">
          <Droplets className="w-3.5 h-3.5 text-morning-sky" />
          {weather.humidity}%
        </div>
        <div className="flex items-center gap-1.5 text-sm text-muted-foreground">
          <Wind className="w-3.5 h-3.5 text-primary" />
          {weather.windSpeed} km/h
        </div>
      </div>

      {/* 5-day forecast */}
      <div className="flex gap-2">
        {weather.forecast.map((day) => {
          const DayIcon = weatherIcons[day.condition] || CloudSun;
          return (
            <div key={day.day} className="flex-1 bg-card/60 rounded-xl p-2.5 text-center">
              <p className="text-[10px] font-medium text-muted-foreground mb-1">{day.day.split(' ')[1]}</p>
              <DayIcon className="w-5 h-5 mx-auto mb-1 text-golden-hour" />
              <p className="text-xs font-semibold text-foreground">{day.high}°</p>
              <p className="text-[10px] text-muted-foreground">{day.low}°</p>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
}
