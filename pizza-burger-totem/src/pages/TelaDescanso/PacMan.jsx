import { useId } from "react";
import { motion } from "framer-motion";

const mouthPath = (deg) => {
  const rad = (deg * Math.PI) / 180;
  const x = (50 + 50 * Math.cos(rad)).toFixed(2);
  const yTop = (50 - 50 * Math.sin(rad)).toFixed(2);
  const yBottom = (50 + 50 * Math.sin(rad)).toFixed(2);
  return `M50 50 L${x} ${yTop} A50 50 0 1 0 ${x} ${yBottom} Z`;
};

const MOUTH_OPEN = mouthPath(40);
const MOUTH_CLOSED = mouthPath(6);

/**
 * Pac-Man laranja com boca animada (virada para a direita).
 * O tamanho é definido pelo className (ex.: "h-24 w-24").
 */
export default function PacMan({ className = "", animated = true }) {
  const gradientId = useId();

  return (
    <svg
      viewBox="-10 -10 120 120"
      className={`overflow-visible ${className}`}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FF6B00" />
          <stop offset="100%" stopColor="#E65100" />
        </linearGradient>
      </defs>
      <motion.path
        fill={`url(#${gradientId})`}
        initial={{ d: MOUTH_OPEN }}
        animate={
          animated
            ? { d: [MOUTH_OPEN, MOUTH_CLOSED, MOUTH_OPEN] }
            : { d: MOUTH_OPEN }
        }
        transition={{ duration: 1.2, repeat: Infinity, ease: "easeInOut" }}
      />
      <circle cx="55" cy="25" r="5" fill="#000000" />
    </svg>
  );
}
