import { TravelSidebar } from '@/components/sidebar/TravelSidebar';
import { TopNav } from '@/components/nav/TopNav';
import { ChatContainer } from '@/components/chat/ChatContainer';
import { FloatingParticles } from '@/components/background/FloatingParticles';

const Index = () => {
  return (
    <div className="h-screen w-full flex flex-col bg-background relative overflow-hidden">
      {/* Gradient background */}
      <div className="fixed inset-0 z-0" style={{
        background: 'linear-gradient(135deg, hsl(104 12% 67% / 0.06), hsl(45 33% 93%), hsl(207 50% 81% / 0.05))'
      }} />

      {/* Floating particles */}
      <FloatingParticles />

      {/* Top nav */}
      <div className="relative z-10">
        <TopNav />
      </div>

      {/* Main content */}
      <div className="flex flex-1 min-h-0 relative z-10">
        {/* Sidebar */}
        <TravelSidebar />

        {/* Chat */}
        <main className="flex-1 min-w-0">
          <ChatContainer />
        </main>
      </div>
    </div>
  );
};

export default Index;
