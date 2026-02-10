import { motion, AnimatePresence } from 'framer-motion';
import { useChatStore } from '@/stores/chatStore';
import { Plus, MessageCircle, CloudSun, Plane, Hotel, MapPin, PanelLeftClose } from 'lucide-react';

const quickActions = [
  { icon: CloudSun, label: 'Weather', color: 'text-morning-sky' },
  { icon: Plane, label: 'Flights', color: 'text-moonlit-blue' },
  { icon: Hotel, label: 'Hotels', color: 'text-golden-hour' },
  { icon: MapPin, label: 'Activities', color: 'text-accent' },
];

export function TravelSidebar() {
  const { conversations, activeConversationId, setActiveConversation, createConversation, sidebarOpen, toggleSidebar } = useChatStore();

  return (
    <AnimatePresence>
      {sidebarOpen && (
        <motion.aside
          initial={{ x: -320, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: -320, opacity: 0 }}
          transition={{ type: 'spring', damping: 25, stiffness: 200 }}
          className="w-80 h-full bg-card/80 backdrop-blur-xl border-r border-border/50 flex flex-col flex-shrink-0"
        >
          {/* Header */}
          <div className="p-5 flex items-center justify-between">
            <div>
              <h2 className="font-serif text-lg font-semibold text-foreground">Travel Journal</h2>
              <p className="text-xs text-muted-foreground mt-0.5">Your conversations</p>
            </div>
            <button onClick={toggleSidebar} className="p-2 rounded-xl hover:bg-muted/50 transition-colors text-muted-foreground">
              <PanelLeftClose className="w-4 h-4" />
            </button>
          </div>

          {/* New conversation */}
          <div className="px-4 mb-4">
            <button
              onClick={() => createConversation()}
              className="w-full flex items-center gap-2 px-4 py-2.5 rounded-xl bg-primary/10 text-primary hover:bg-primary/15 transition-colors text-sm font-medium"
            >
              <Plus className="w-4 h-4" />
              New Conversation
            </button>
          </div>

          {/* Conversations list */}
          <div className="flex-1 overflow-y-auto px-3 space-y-1">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => setActiveConversation(conv.id)}
                className={`w-full text-left px-3 py-3 rounded-xl transition-all group ${
                  conv.id === activeConversationId
                    ? 'bg-primary/10 border-l-4 border-primary'
                    : 'hover:bg-muted/40 border-l-4 border-transparent'
                }`}
              >
                <div className="flex items-start gap-2.5">
                  <MessageCircle className="w-4 h-4 mt-0.5 text-muted-foreground flex-shrink-0" />
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-foreground truncate">{conv.title}</p>
                    <p className="text-xs text-muted-foreground truncate mt-0.5">{conv.lastMessage || 'No messages yet'}</p>
                    <p className="text-[10px] text-muted-foreground/60 mt-1">
                      {conv.timestamp.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}
                    </p>
                  </div>
                </div>
              </button>
            ))}
          </div>

          {/* Quick actions */}
          <div className="p-4 border-t border-border/50">
            <p className="text-[10px] uppercase tracking-wider text-muted-foreground mb-2 px-1">Quick Actions</p>
            <div className="grid grid-cols-4 gap-2">
              {quickActions.map((a) => (
                <button
                  key={a.label}
                  className="flex flex-col items-center gap-1 p-2 rounded-xl hover:bg-muted/40 transition-colors"
                >
                  <a.icon className={`w-5 h-5 ${a.color}`} />
                  <span className="text-[10px] text-muted-foreground">{a.label}</span>
                </button>
              ))}
            </div>
          </div>
        </motion.aside>
      )}
    </AnimatePresence>
  );
}
