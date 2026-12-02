import { motion } from "framer-motion";
import { ORANGE, WHITE, TEXT_DARK, BORDER } from "./theme";

/* tabs: array de strings | active: string | onChange: (tab) => void */
export default function Tabs({ tabs, active, onChange }) {
  return (
    <nav className="flex gap-3 overflow-x-auto px-5 py-3 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
      {tabs.map((tab) => {
        const isActive = tab === active;
        return (
          <motion.button
            key={tab}
            onClick={() => onChange(tab)}
            aria-pressed={isActive}
            initial={false}
            animate={{
              backgroundColor: isActive ? ORANGE : WHITE,
              color: isActive ? WHITE : TEXT_DARK,
              borderColor: isActive ? ORANGE : BORDER,
            }}
            whileTap={{ scale: 0.96 }}
            transition={{ duration: 0.2 }}
            className="shrink-0 rounded-full border px-6 py-3 text-base font-medium shadow-sm"
          >
            {tab}
          </motion.button>
        );
      })}
    </nav>
  );
}
