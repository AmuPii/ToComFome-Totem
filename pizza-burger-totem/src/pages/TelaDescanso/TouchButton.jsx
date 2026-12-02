import { motion } from "framer-motion";

/**
 * Botão grande touch-friendly (fundo grafite, borda e texto laranja).
 * - `icon`: elemento opcional exibido antes do texto (com leve movimento).
 * - Demais props (initial, animate, transition...) são repassadas ao motion.button.
 * - Não propaga o clique para o container pai.
 */
export default function TouchButton({
  children,
  icon,
  onClick = () => {},
  className = "",
  ...motionProps
}) {
  return (
    <motion.button
      type="button"
      onClick={(e) => {
        e.stopPropagation();
        onClick(e);
      }}
      whileTap={{ scale: 0.96 }}
      className={`relative w-full max-w-md rounded-3xl border-2 border-[#FF6B00] bg-[#1E1E22] px-8 py-7 text-xl font-extrabold uppercase tracking-wide text-[#FF6B00] shadow-[0_0_28px_rgba(255,107,0,0.35)] outline-none focus-visible:ring-4 focus-visible:ring-[#FFB800] sm:text-2xl ${className}`}
      {...motionProps}
    >
      <span className="relative z-10 flex items-center justify-center gap-4 text-[#FF6B00]">
        {icon && (
          <motion.span
            animate={{ y: [0, -6, 0] }}
            transition={{ duration: 1.4, repeat: Infinity, ease: "easeInOut" }}
            className="inline-flex"
          >
            {icon}
          </motion.span>
        )}
        {children}
      </span>
    </motion.button>
  );
}
