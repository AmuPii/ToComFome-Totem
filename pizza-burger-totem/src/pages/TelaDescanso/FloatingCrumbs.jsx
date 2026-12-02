import { motion } from "framer-motion";

const DEFAULT_CRUMBS = [
  { top: "6%", left: "8%", size: 18, delay: 0 },
  { top: "12%", left: "86%", size: 14, delay: 1.2 },
  { top: "24%", left: "74%", size: 10, delay: 0.6 },
  { top: "28%", left: "58%", size: 8, delay: 2 },
  { top: "34%", left: "46%", size: 10, delay: 1.6 },
  { top: "40%", left: "92%", size: 16, delay: 0.3 },
  { top: "62%", left: "6%", size: 12, delay: 2.4 },
  { top: "72%", left: "88%", size: 14, delay: 1 },
];

/**
 * Migalhas flutuantes decorativas.
 * Deve ser usado dentro de um container com `position: relative`.
 */
export default function FloatingCrumbs({ crumbs = DEFAULT_CRUMBS }) {
  return (
    <>
      {crumbs.map((c, i) => (
        <motion.span
          key={i}
          aria-hidden="true"
          className="absolute rounded-full bg-[#8a4a1c]/70 blur-[1px]"
          style={{ top: c.top, left: c.left, width: c.size, height: c.size }}
          animate={{ y: [0, -14, 0], rotate: [0, 40, 0], opacity: [0.5, 0.9, 0.5] }}
          transition={{
            duration: 5 + (i % 3),
            repeat: Infinity,
            ease: "easeInOut",
            delay: c.delay,
          }}
        />
      ))}
    </>
  );
}
