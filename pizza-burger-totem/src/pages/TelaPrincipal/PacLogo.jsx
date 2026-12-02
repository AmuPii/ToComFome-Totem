import { motion } from "framer-motion";

const MOUTH_OPEN = "M50 50 L95 22 A50 50 0 1 0 95 78 Z";
const MOUTH_CLOSED = "M50 50 L99 47 A50 50 0 1 0 99 53 Z";

export default function PacLogo({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden>
      <defs>
        <linearGradient id="pac" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FF6B00" />
          <stop offset="100%" stopColor="#E65100" />
        </linearGradient>
      </defs>
      <motion.path
        fill="url(#pac)"
        initial={{ d: MOUTH_OPEN }}
        animate={{ d: [MOUTH_OPEN, MOUTH_CLOSED, MOUTH_OPEN] }}
        transition={{ duration: 0.8, repeat: Infinity, ease: "easeInOut" }}
      />
      <circle cx="55" cy="28" r="6" fill="#121212" />
    </svg>
  );
}
