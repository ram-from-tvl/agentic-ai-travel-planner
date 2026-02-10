import { useMemo } from 'react';

const PARTICLES = [
  { emoji: '✈️', size: 16, delay: 0 },
  { emoji: '☁️', size: 20, delay: 2 },
  { emoji: '📍', size: 14, delay: 4 },
  { emoji: '☁️', size: 24, delay: 1 },
  { emoji: '✈️', size: 12, delay: 3 },
  { emoji: '🌤️', size: 16, delay: 5 },
  { emoji: '☁️', size: 18, delay: 2.5 },
  { emoji: '📍', size: 12, delay: 6 },
];

export function FloatingParticles() {
  const particles = useMemo(() =>
    PARTICLES.map((p, i) => ({
      ...p,
      id: i,
      left: `${10 + (i * 12) % 85}%`,
      top: `${5 + (i * 17) % 80}%`,
    })),
    []
  );

  return (
    <div className="fixed inset-0 pointer-events-none overflow-hidden z-0">
      {particles.map((p) => (
        <div
          key={p.id}
          className="absolute animate-float-slow"
          style={{
            left: p.left,
            top: p.top,
            fontSize: p.size,
            animationDelay: `${p.delay}s`,
            opacity: 0.25,
          }}
        >
          {p.emoji}
        </div>
      ))}
    </div>
  );
}
