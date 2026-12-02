import { motion } from "framer-motion";
import { ChevronRight } from "lucide-react";
import Media from "./Media";
import { tap } from "./theme";

/* data: { badge, title, subtitle, price, image?, emoji?, extraImage?, extra? } */
export default function PromoCard({ data, onClick }) {
  return (
    <motion.section
      {...tap}
      onClick={onClick}
      className="relative mx-5 mt-3 cursor-pointer overflow-hidden rounded-2xl border border-[#FF6B00]/30 bg-gradient-to-br from-[#FFE9D2] via-[#FFF6EC] to-white p-5 shadow-sm"
    >
      <div className="absolute -right-10 top-1/2 h-56 w-56 -translate-y-1/2 rounded-full bg-[#FF6B00]/20 blur-3xl" />

      <div className="relative z-10 max-w-[58%]">
        <span className="inline-block rounded-md bg-[#E65100] px-3 py-1 text-xs font-bold tracking-wide text-white">
          {data.badge}
        </span>
        <h2 className="mt-3 text-2xl font-extrabold leading-tight text-gray-900">{data.title}</h2>
        <p className="mt-1 text-base font-semibold text-gray-800">{data.subtitle}</p>
        <p className="mt-2 text-3xl font-extrabold text-[#E65100]">{data.price}</p>
        <span className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-[#E65100]">
          Ver oferta <ChevronRight size={16} />
        </span>
      </div>

      <div className="absolute right-3 top-1/2 -translate-y-1/2 drop-shadow-[0_8px_16px_rgba(230,81,0,0.35)]">
        <motion.div
          animate={{ y: [0, -6, 0] }}
          transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
        >
          <Media image={data.image} emoji={data.emoji} alt={data.title} imgClassName="h-36 w-36" emojiClassName="text-8xl" />
        </motion.div>
      </div>
      {(data.extraImage || data.extra) && (
        <div className="absolute bottom-3 right-4">
          <Media image={data.extraImage} emoji={data.extra} imgClassName="h-16 w-16" emojiClassName="text-5xl" />
        </div>
      )}
    </motion.section>
  );
}
