import { motion } from "framer-motion";
import { ArrowRight, ClipboardList } from "lucide-react";
import { tap } from "./theme";

/* items: número de itens | total: número (R$) | onOpen: () => void */
export default function BottomBar({ items, total, onOpen, ctaLabel = "VER SACOLA" }) {
  const price = total.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  return (
    <motion.footer
      initial={{ y: 100 }}
      animate={{ y: 0 }}
      transition={{ type: "spring", stiffness: 200, damping: 24 }}
      className="fixed inset-x-0 bottom-0 z-50 mx-auto flex max-w-md items-center justify-between border-t border-gray-200 bg-white/95 px-5 py-4 shadow-[0_-4px_20px_rgba(0,0,0,0.06)] backdrop-blur"
    >
      <div className="flex items-center gap-3">
        <ClipboardList className="text-gray-600" size={26} />
        <p className="text-sm text-gray-600">
          <span className="font-bold text-gray-900">Meu Pedido:</span> {items} itens · {price}
        </p>
      </div>

      <motion.button
        {...tap}
        onClick={onOpen}
        className="flex items-center gap-2 rounded-full bg-gradient-to-r from-[#E65100] to-[#FF6B00] px-6 py-3 text-sm font-bold text-white shadow-[0_6px_18px_rgba(255,107,0,0.35)]"
      >
        {ctaLabel} <ArrowRight size={18} />
      </motion.button>
    </motion.footer>
  );
}
