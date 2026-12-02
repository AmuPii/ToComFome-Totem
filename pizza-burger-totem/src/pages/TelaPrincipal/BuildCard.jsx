import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import Media from "./Media";
import { tap } from "./theme";

/* data: { title, description, image?, emoji? } */
export default function BuildCard({ data, onClick }) {
  return (
    <motion.section
      {...tap}
      onClick={onClick}
      className="mx-5 mt-4 flex cursor-pointer items-center justify-between rounded-2xl border border-gray-200 bg-white p-5 shadow-sm"
    >
      <div className="max-w-[50%]">
        <h3 className="text-xl font-extrabold tracking-wide text-gray-900">{data.title}</h3>
        <p className="mt-1 text-sm text-gray-500">{data.description}</p>
      </div>

      <div className="flex items-center gap-3">
        <motion.div
          className="drop-shadow-[0_6px_12px_rgba(230,81,0,0.3)]"
          animate={{ rotate: 360 }}
          transition={{ duration: 18, repeat: Infinity, ease: "linear" }}
        >
          <Media image={data.image} emoji={data.emoji} alt={data.title} imgClassName="h-24 w-24" emojiClassName="text-7xl" />
        </motion.div>
        <ArrowRight className="text-[#E65100]" size={26} />
      </div>
    </motion.section>
  );
}
