import { motion } from "framer-motion";
import Media from "./Media";
import { tap } from "./theme";

/* item: { id, title, subtitle, price, glow, image?, emoji? } | index: usado no atraso da entrada */
export default function ProductCard({ item, index = 0, onClick }) {
  return (
    <motion.button
      {...tap}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0, transition: { delay: 0.08 * index, duration: 0.35 } }}
      onClick={() => onClick?.(item.id)}
      className="overflow-hidden rounded-2xl border border-gray-200 bg-white text-left shadow-sm"
    >
      <div className={`flex h-28 items-center justify-center bg-gradient-to-b ${item.glow} to-transparent`}>
        <Media image={item.image} emoji={item.emoji} alt={item.title} imgClassName="h-24 w-24" emojiClassName="text-6xl" />
      </div>
      <div className="p-3">
        <h4 className="text-base font-bold text-gray-900">{item.title}</h4>
        <p className="text-xs text-gray-500">{item.subtitle}</p>
        <p className="mt-1 text-base font-extrabold text-[#E65100]">{item.price}</p>
      </div>
    </motion.button>
  );
}
