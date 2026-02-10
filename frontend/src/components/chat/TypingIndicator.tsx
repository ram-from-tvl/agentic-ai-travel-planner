import { motion } from 'framer-motion';

export function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex justify-start mb-4"
    >
      <div className="bg-morning-sky/15 rounded-2xl rounded-bl-md px-5 py-3.5 flex items-center gap-1.5">
        <div className="w-2 h-2 rounded-full bg-primary typing-dot" />
        <div className="w-2 h-2 rounded-full bg-primary typing-dot" />
        <div className="w-2 h-2 rounded-full bg-primary typing-dot" />
      </div>
    </motion.div>
  );
}
