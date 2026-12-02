import { motion } from "framer-motion";
import PacMan from "./PacMan";

/** Cabeçalho da marca: Pac-Man grande, nome com "&" laranja e slogan. */
export default function BrandHeader({
  firstName = "PIZZA",
  secondName = "BURGER",
  tagline = "Duas paixões, um só lugar",
}) {
  return (
    <header className="flex flex-col items-center px-6 text-center">
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.7, ease: "easeOut" }}
        className="h-28 w-28 drop-shadow-[0_0_28px_rgba(255,107,0,0.5)] sm:h-32 sm:w-32"
      >
        <motion.div
          className="h-full w-full"
          animate={{ y: [0, -6, 0] }}
          transition={{ duration: 3.5, repeat: Infinity, ease: "easeInOut" }}
        >
          <PacMan className="h-full w-full" />
        </motion.div>
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.7 }}
        className="mt-5 text-4xl font-extrabold tracking-tight text-[#121212] sm:text-5xl"
      >
        {firstName} <span className="text-[#FF6B00]">&amp;</span> {secondName}
      </motion.h1>

      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.6, duration: 0.7 }}
        className="mt-2 text-xs font-medium uppercase tracking-[0.3em] text-gray-600 sm:text-sm"
      >
        {tagline}
      </motion.p>
    </header>
  );
}
