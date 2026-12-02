import { motion } from "framer-motion";

/** Lista horizontal de categorias separadas por bolinha laranja. */
export default function CategoryList({
  items = [],
  className = "",
  ...motionProps
}) {
  return (
    <motion.ul
      className={`flex items-center gap-3 text-xs font-medium uppercase tracking-widest text-gray-500 ${className}`}
      {...motionProps}
    >
      {items.map((item, i) => (
        <li key={item} className="flex items-center gap-3">
          {i > 0 && <span className="text-[#FF6B00]">•</span>}
          {item}
        </li>
      ))}
    </motion.ul>
  );
}
