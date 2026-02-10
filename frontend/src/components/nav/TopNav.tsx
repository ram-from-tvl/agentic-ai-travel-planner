import { useChatStore } from '@/stores/chatStore';
import { PanelLeft, Settings, Compass } from 'lucide-react';

export function TopNav() {
  const { sidebarOpen, toggleSidebar, toggleAgentPanel } = useChatStore();

  return (
    <div className="mx-4 mt-4 mb-2">
      <div className="glass-strong rounded-2xl px-5 py-3 flex items-center gap-4">
        {/* Sidebar toggle */}
        {!sidebarOpen && (
          <button onClick={toggleSidebar} className="p-2 rounded-xl hover:bg-muted/50 transition-colors text-muted-foreground">
            <PanelLeft className="w-4 h-4" />
          </button>
        )}

        {/* Logo */}
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-full bg-primary/15 flex items-center justify-center">
            <Compass className="w-4 h-4 text-primary" />
          </div>
          <span className="font-serif text-lg font-semibold text-foreground hidden sm:block">Wanderly AI</span>
        </div>

        {/* Search */}
        <div className="flex-1 max-w-md mx-auto">
          <div className="bg-muted/40 rounded-full px-4 py-2 text-sm text-muted-foreground text-center">
            Where shall we go today?
          </div>
        </div>

        {/* Actions */}
        <button
          onClick={toggleAgentPanel}
          className="p-2 rounded-xl hover:bg-muted/50 transition-colors text-muted-foreground"
        >
          <Settings className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
