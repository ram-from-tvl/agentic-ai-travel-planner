import { motion } from 'framer-motion';
import type { ToolExecution } from '@/types/chat';
import { Plane, Hotel, CloudSun, MapPin, UtensilsCrossed, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';

const toolConfig: Record<string, { icon: typeof Plane; color: string; bg: string }> = {
  flight: { icon: Plane, color: 'text-moonlit-blue', bg: 'bg-moonlit-blue/10' },
  hotel: { icon: Hotel, color: 'text-golden-hour', bg: 'bg-golden-hour/10' },
  weather: { icon: CloudSun, color: 'text-morning-sky', bg: 'bg-morning-sky/15' },
  activity: { icon: MapPin, color: 'text-accent', bg: 'bg-accent/10' },
  restaurant: { icon: UtensilsCrossed, color: 'text-accent', bg: 'bg-accent/10' },
};

interface ToolExecutionCardProps {
  tool: ToolExecution;
}

export function ToolExecutionCard({ tool }: ToolExecutionCardProps) {
  const config = toolConfig[tool.type] || toolConfig.activity;
  const Icon = config.icon;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className={`flex items-center gap-3 px-4 py-2.5 rounded-xl ${config.bg} border border-white/30`}
    >
      <div className={`${config.color}`}>
        <Icon className="w-4 h-4" />
      </div>
      <span className="text-sm font-medium text-foreground flex-1">{tool.name}</span>
      {tool.status === 'running' && (
        <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />
      )}
      {tool.status === 'pending' && (
        <div className="w-4 h-4 rounded-full border-2 border-muted-foreground/30" />
      )}
      {tool.status === 'complete' && (
        <CheckCircle2 className="w-4 h-4 text-success-moss" />
      )}
      {tool.status === 'error' && (
        <AlertCircle className="w-4 h-4 text-destructive" />
      )}
    </motion.div>
  );
}
