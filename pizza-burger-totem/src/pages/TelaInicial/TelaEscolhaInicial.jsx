import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import useCatalogStore from "../../store/useCatalogStore";

const DEFAULT_OPCOES = [
  {
    id: "pizzas",
    label: "PIZZAS",
    emoji: "🍕",
    gradient: "linear-gradient(135deg, #FFF1DC 0%, #FFFFFF 70%)",
  },
  {
    id: "hamburgueres",
    label: "HAMBÚRGUERES",
    emoji: "🍔",
    gradient: "linear-gradient(135deg, #FFE4E4 0%, #FFFFFF 70%)",
  },
  {
    id: "extras",
    label: "EXTRAS",
    emoji: "🍟",
    gradient: "linear-gradient(135deg, #FFF6D6 0%, #FFFFFF 70%)",
  },
  {
    id: "nao-sei",
    label: "NÃO SEI O QUE PEDIR",
    emoji: "🎰",
    gradient: "linear-gradient(135deg, #EDE4FF 0%, #FFFFFF 70%)",
  },
];

function SetaIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      className="h-8 w-8"
      fill="none"
      stroke="#1E1E22"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M5 12h14" />
      <path d="M13 6l6 6-6 6" />
    </svg>
  );
}

function BotaoCategoria({ label, emoji, gradiente, onClick, delay }) {
  return (
    <motion.button
      type="button"
      onClick={onClick}
      initial={{ y: 30, scale: 0.97 }}
      animate={{ y: 0, scale: 1 }}
      transition={{ duration: 0.4, delay, ease: "easeOut" }}
      whileTap={{ scale: 0.97 }}
      style={{
        background: gradiente,
        border: "1px solid #E5E7EB",
        color: "#0F0F14",
      }}
      className="
        flex w-full items-center justify-between gap-4
        min-h-[150px] rounded-3xl px-8
        text-left shadow-[0_4px_16px_rgba(0,0,0,0.06)]
        select-none touch-manipulation
        active:border-[#FF6B00]
        focus:outline-none focus-visible:ring-4 focus-visible:ring-[#FFB800]
      "
    >
      <span className="flex-1 text-3xl font-bold leading-tight tracking-tight">
        {label}
      </span>

      <span className="text-7xl leading-none" aria-hidden="true">
        {emoji}
      </span>

      <SetaIcon />
    </motion.button>
  );
}

export default function TelaEscolhaInicial({ onSelect }) {
  const navigate = useNavigate();
  const { settings, menu } = useCatalogStore();

  const title = settings["start.title"] || "LANCHES";
  const opcoes = Array.isArray(settings["start.options"]) && settings["start.options"].length > 0
    ? settings["start.options"]
    : DEFAULT_OPCOES;

  function selecionarCategoria(id) {
    onSelect?.(id);

    if (id === "nao-sei") {
      navigate("/roleta");
      return;
    }

    const slugs = (menu?.categories ?? []).map((c) => c.slug);
    if (slugs.includes(id)) {
      navigate(`/principal?categoria=${id}`);
      return;
    }

    if (id === "extras") {
      const drinkCat =
        (menu?.categories ?? []).find((c) => c.kind === "drink" || c.kind === "other")?.slug ||
        "bebidas";
      navigate(`/principal?categoria=${drinkCat}`);
      return;
    }

    navigate(`/principal?categoria=${id}`);
  }

  return (
    <main
      style={{ backgroundColor: "#FFFFFF", color: "#1E1E22" }}
      className="flex min-h-screen w-full flex-col items-center px-6 py-16 font-sans"
    >
      <motion.h1
        initial={{ y: -30 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.45, ease: "easeOut" }}
        className="text-center text-6xl font-bold tracking-tight"
      >
        {title}
      </motion.h1>

      <section className="mt-12 flex w-full max-w-xl flex-col gap-4">
        {opcoes.map((opcao, i) => (
          <BotaoCategoria
            key={opcao.id || i}
            label={opcao.label}
            emoji={opcao.emoji}
            gradiente={opcao.gradient || opcao.gradiente || "linear-gradient(135deg, #FFF1DC 0%, #FFFFFF 70%)"}
            delay={0.1 + i * 0.1}
            onClick={() => selecionarCategoria(opcao.id)}
          />
        ))}
      </section>
    </main>
  );
}
