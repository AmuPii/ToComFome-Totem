import { motion } from "framer-motion";
import { ShoppingCart } from "lucide-react";
import PacLogo from "./PacLogo";
import { ORANGE, WHITE, TEXT_DARK, BORDER } from "./theme";

export default function Header({ cartCount = 0, onCartClick }) {
  return (
    <header className="flex items-center justify-between px-5 pt-6 pb-3">
      <div className="flex items-center gap-3">
        <PacLogo />
        <h1 className="text-xl font-bold tracking-wide text-gray-900">
          PIZZA <span className="text-[#FF6B00]">&amp;</span> BURGER
        </h1>
      </div>

      <motion.button
        aria-label="Abrir carrinho"
        onClick={onCartClick}
        initial={false}
        animate={{ backgroundColor: WHITE, color: TEXT_DARK, borderColor: BORDER }}
        whileTap={{ scale: 0.96, backgroundColor: ORANGE, color: WHITE, borderColor: ORANGE }}
        transition={{ type: "spring", stiffness: 400, damping: 22 }}
        className="relative flex h-12 w-12 items-center justify-center rounded-xl border shadow-sm"
      >
        <ShoppingCart size={24} color="currentColor" />
        {cartCount > 0 && (
          <motion.span
            key={cartCount}
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="absolute -right-1 -top-1 flex h-6 min-w-6 items-center justify-center rounded-full bg-[#E65100] px-1 text-xs font-bold text-white"
          >
            {cartCount}
          </motion.span>
        )}
      </motion.button>
    </header>
  );
}
