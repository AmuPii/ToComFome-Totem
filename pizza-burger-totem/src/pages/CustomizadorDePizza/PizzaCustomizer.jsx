import { useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useNavigate } from "react-router-dom";

import useCatalogStore from "../../store/useCatalogStore";
import useCartStore from "../../store/useCartStore";
import { formatCents } from "../../utils/api";

/* ------------------------------ Dados Visuais ------------------------------ */

const STEPS = ["Sabores"];

const FALLBACK_CRUSTS = [
  { slug: "sem", label: "Sem Borda", price_cents: 0, meta: { ring: "#E9B872", ringDark: "#D49A4F", default: true } },
  { slug: "catupiry", label: "Catupiry", price_cents: 0, meta: { ring: "#FFF1CC", ringDark: "#F0D58F" } },
  { slug: "chocolate", label: "Chocolate", price_cents: 0, meta: { ring: "#7A4A2A", ringDark: "#4E2B14" } },
];

const FALLBACK_SIZES = [
  { slug: "p", label: "Pequena", price_cents: 3290, meta: { scale: 0.8, slices: 4 } },
  { slug: "m", label: "Média", price_cents: 4490, meta: { scale: 0.87, slices: 6, default: true } },
  { slug: "g", label: "Grande", price_cents: 5490, meta: { scale: 0.94, slices: 8 } },
  { slug: "gg", label: "Gigante", price_cents: 6490, meta: { scale: 1, slices: 10 } },
];

const FALLBACK_FLAVORS = [
  { slug: "calabresa", label: "Calabresa", price_cents: 0, meta: { color: "#E8742A", home: 0 } },
  { slug: "mussarela", label: "Mussarela", price_cents: 0, meta: { color: "#F7D774", home: 90 } },
  { slug: "frango", label: "Frango", price_cents: 0, meta: { color: "#EFA851", home: 270 } },
  { slug: "portuguesa", label: "Portuguesa", price_cents: 0, meta: { color: "#E3562F", home: 180 } },
];

/* Cada quadrante: ângulo de rotação (em relação ao topo-esquerdo), recorte e rótulo */
const QUADRANTS = {
  tl: { rot: 0, path: "M150,150 L150,26 A124,124 0 0 0 26,150 Z", name: "superior esquerdo", pos: "left-4 top-4 sm:left-6 sm:top-6" },
  tr: { rot: 90, path: "M150,150 L274,150 A124,124 0 0 0 150,26 Z", name: "superior direito", pos: "right-4 top-4 sm:right-6 sm:top-6" },
  bl: { rot: 270, path: "M150,150 L26,150 A124,124 0 0 0 150,274 Z", name: "inferior esquerdo", pos: "bottom-4 left-4 sm:bottom-6 sm:left-6" },
  br: { rot: 180, path: "M150,150 L150,274 A124,124 0 0 0 274,150 Z", name: "inferior direito", pos: "bottom-4 right-4 sm:bottom-6 sm:right-6" },
};

/* ------------------------- Arte dos sabores ------------------------- */

function CalabresaArt() {
  return (
    <>
      <rect x={20} y={20} width={130} height={130} fill="#E8742A" />
      {[
        [88, 92, 15],
        [128, 68, 13],
        [66, 128, 13],
        [112, 112, 12],
        [48, 90, 10],
      ].map(([x, y, r], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r={r} fill="#B3261E" />
          <circle cx={x - 3} cy={y - 3} r={r * 0.3} fill="#D9534F" />
        </g>
      ))}
    </>
  );
}

function MussarelaArt() {
  return (
    <>
      <rect x={150} y={20} width={130} height={130} fill="#F7D774" />
      {[
        [190, 66],
        [228, 92],
        [200, 112],
        [244, 130],
        [172, 96],
      ].map(([x, y], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r={9} fill="#FFF4C2" />
          <circle cx={x + 2} cy={y + 2} r={3} fill="#E5533D" />
        </g>
      ))}
      {[
        [210, 60],
        [248, 108],
        [178, 124],
      ].map(([x, y], i) => (
        <ellipse key={i} cx={x} cy={y} rx={6} ry={3} fill="#2E7D32" transform={`rotate(${i * 40} ${x} ${y})`} />
      ))}
    </>
  );
}

function FrangoArt() {
  return (
    <>
      <rect x={20} y={150} width={130} height={130} fill="#EFA851" />
      {[
        [66, 180],
        [104, 196],
        [78, 222],
        [124, 170],
        [112, 238],
        [48, 212],
      ].map(([x, y], i) => (
        <ellipse
          key={i}
          cx={x}
          cy={y}
          rx={15}
          ry={9}
          fill={i % 2 ? "#FBD38D" : "#F3BE72"}
          stroke="#D98E3A"
          strokeWidth={1.5}
          transform={`rotate(${i * 35} ${x} ${y})`}
        />
      ))}
    </>
  );
}

function PortuguesaArt() {
  return (
    <>
      <rect x={150} y={150} width={130} height={130} fill="#E3562F" />
      {[
        [196, 184],
        [236, 204],
        [186, 228],
        [222, 242],
      ].map(([x, y], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r={11} fill="#FFFFFF" />
          <circle cx={x} cy={y} r={5} fill="#FFC21A" />
        </g>
      ))}
      {[
        [214, 176],
        [172, 204],
        [246, 232],
        [160, 246],
      ].map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r={5.5} fill="#2B2B2B" stroke="#555" strokeWidth={1.5} />
      ))}
      {[
        [250, 176],
        [200, 212],
      ].map(([x, y], i) => (
        <path
          key={i}
          d={`M${x - 10},${y} A10,10 0 0 1 ${x + 10},${y}`}
          fill="none"
          stroke="#3E8E41"
          strokeWidth={5}
          strokeLinecap="round"
        />
      ))}
    </>
  );
}

/* Arte genérica para novos sabores cadastrados pelo painel Gerenciador */
function GenericFlavorArt({ color = "#E8742A" }) {
  return (
    <>
      <rect x={20} y={20} width={130} height={130} fill={color} />
      {[
        [86, 88, 12],
        [124, 66, 10],
        [68, 126, 11],
        [110, 114, 9],
        [52, 92, 8],
      ].map(([x, y, r], i) => (
        <circle key={i} cx={x} cy={y} r={r} fill="rgba(255,255,255,0.35)" />
      ))}
    </>
  );
}

const BUILTIN_FLAVORS = {
  calabresa: { home: 0, Art: CalabresaArt },
  mussarela: { home: 90, Art: MussarelaArt },
  frango: { home: 270, Art: FrangoArt },
  portuguesa: { home: 180, Art: PortuguesaArt },
};

/* ------------------------- Pac-Man (animado) ------------------------ */

const R = 20;
const pacPath = (deg) => {
  const a = (deg * Math.PI) / 180;
  const x = (R * Math.cos(a)).toFixed(2);
  const y = (R * Math.sin(a)).toFixed(2);
  return `M0,0 L${x},${-y} A${R},${R} 0 1 0 ${x},${y} Z`;
};

function PacMan() {
  return (
    <g transform="translate(150 150)">
      <motion.circle
        r={36}
        fill="#FFFFFF"
        stroke="#FF6B00"
        strokeWidth={4}
        animate={{ strokeOpacity: [1, 0.55, 1] }}
        transition={{ duration: 1.6, repeat: Infinity, ease: "easeInOut" }}
      />
      <motion.path
        fill="#FFB800"
        initial={{ d: pacPath(38) }}
        animate={{ d: [pacPath(38), pacPath(2), pacPath(38)] }}
        transition={{ duration: 0.7, repeat: Infinity, ease: "easeInOut" }}
      />
      <circle cx={2} cy={-11} r={2.4} fill="#1A1A1A" />
    </g>
  );
}

/* --------------------------- Pizza (SVG) ---------------------------- */

function SliceLines({ slices }) {
  return (
    <motion.g
      key={slices}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      {Array.from({ length: slices }).map((_, i) => {
        const a = (i * 2 * Math.PI) / slices - Math.PI / 2;
        return (
          <line
            key={i}
            x1={150}
            y1={150}
            x2={150 + 126 * Math.cos(a)}
            y2={150 + 126 * Math.sin(a)}
            stroke="#FFFFFF"
            strokeWidth={3.5}
            strokeLinecap="round"
          />
        );
      })}
    </motion.g>
  );
}

function PizzaSvg({ crust, slices, flavors, flavorMap }) {
  const aligned = slices % 4 === 0;
  const crossProps = aligned
    ? { strokeWidth: 3.5, strokeLinecap: "round" }
    : { strokeWidth: 2, strokeDasharray: "2 7", strokeLinecap: "round", opacity: 0.9 };

  const ring = crust?.meta?.ring || "#E9B872";
  const ringDark = crust?.meta?.ringDark || "#D49A4F";

  return (
    <svg viewBox="0 0 300 300" className="h-full w-full drop-shadow-xl">
      <defs>
        {Object.entries(QUADRANTS).map(([q, { path }]) => (
          <clipPath id={`clip-${q}`} key={q}>
            <path d={path} />
          </clipPath>
        ))}
      </defs>

      {/* Borda */}
      <circle cx={150} cy={150} r={142} fill={ringDark} />
      <circle cx={150} cy={150} r={136} fill={ring} />
      <circle cx={150} cy={150} r={126} fill="#F6A83B" />

      {/* Sabores por quadrante */}
      {Object.entries(QUADRANTS).map(([q, { rot }]) => {
        const slug = flavors[q];
        const info = flavorMap[slug];
        const builtin = BUILTIN_FLAVORS[slug];
        const home = builtin ? builtin.home : 0;
        const delta = (rot - home + 360) % 360;

        return (
          <motion.g
            key={`${q}-${slug}`}
            clipPath={`url(#clip-${q})`}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.25 }}
          >
            <g transform={`rotate(${delta} 150 150)`}>
              {builtin ? (
                <builtin.Art />
              ) : (
                <GenericFlavorArt color={info?.color || "#E8742A"} />
              )}
            </g>
          </motion.g>
        );
      })}

      {/* Fatias */}
      <SliceLines slices={slices} />

      {/* Divisórias dos sabores */}
      <line x1={150} y1={24} x2={150} y2={276} stroke="#FFFFFF" {...crossProps} />
      <line x1={24} y1={150} x2={276} y2={150} stroke="#FFFFFF" {...crossProps} />

      <PacMan />
    </svg>
  );
}

/* --------------------------- UI reutilizável --------------------------- */

function StepTabs({ current, onChange }) {
  return (
    <div className="flex items-center justify-center border-b border-neutral-200 px-6 sm:px-10 lg:px-14">
      {STEPS.map((label, i) => {
        const n = i + 1;
        const active = n === current;
        return (
          <button
            key={label}
            onClick={() => onChange(n)}
            className="relative flex min-h-[52px] items-center gap-2 px-2 active:scale-95 transition-transform"
          >
            <span
              className={`flex h-7 w-7 items-center justify-center rounded-full text-sm font-bold ${
                active ? "bg-[#FF6B00] text-white" : "border border-neutral-300 text-neutral-500"
              }`}
            >
              {n}
            </span>
            <span className={`text-[15px] ${active ? "font-bold text-neutral-900" : "font-medium text-neutral-500"}`}>
              {label}
            </span>
            {active && (
              <motion.span
                layoutId="step-underline"
                className="absolute inset-x-0 -bottom-px h-[3px] rounded-full bg-[#FF6B00]"
              />
            )}
          </button>
        );
      })}
    </div>
  );
}

function OptionPill({ selected, onClick, children }) {
  return (
    <motion.button
      whileTap={{ scale: 0.96 }}
      onClick={onClick}
      className={`min-h-[56px] flex-1 rounded-full border-2 px-4 py-1.5 text-[15px] transition-colors ${
        selected
          ? "border-[#FF6B00] bg-orange-50 font-bold text-[#E65100]"
          : "border-neutral-200 bg-white font-medium text-neutral-700"
      }`}
    >
      {children}
    </motion.button>
  );
}

function SizeCard({ selected, onClick, label, priceCents, slices }) {
  return (
    <motion.button
      whileTap={{ scale: 0.96 }}
      onClick={onClick}
      className={`flex min-h-[88px] flex-col items-center justify-center rounded-2xl border-2 px-2 py-3 transition-colors ${
        selected
          ? "border-[#FF6B00] bg-orange-50 shadow-[0_0_0_3px_rgba(255,107,0,0.15)]"
          : "border-neutral-200 bg-white"
      }`}
    >
      <span className={`text-sm sm:text-base ${selected ? "font-bold text-neutral-900" : "font-medium text-neutral-700"}`}>
        {label}
      </span>
      <span className="text-xs text-neutral-500">{slices} fatias</span>
      <span className={`mt-0.5 text-sm sm:text-base ${selected ? "font-bold text-[#E65100]" : "text-neutral-500"}`}>
        {formatCents(priceCents)}
      </span>
    </motion.button>
  );
}

/* Botão de canto (modo "Mais de um sabor") */
function CornerButton({ className, flavor, onClick }) {
  if (!flavor) return null;
  return (
    <motion.button
      whileTap={{ scale: 0.94 }}
      onClick={onClick}
      className={`absolute z-10 flex min-h-[48px] items-center gap-2 rounded-full border-2 border-[#FF6B00] bg-white px-4 text-[15px] font-bold text-neutral-900 shadow-md ${className}`}
    >
      <span className="h-3.5 w-3.5 rounded-full border border-black/10" style={{ background: flavor.color }} />
      {flavor.label}
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#E65100" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
        <path d="M6 9l6 6 6-6" />
      </svg>
    </motion.button>
  );
}

/* Lista de sabores (modal centralizado em telas grandes / bottom sheet no mobile) */
function FlavorSheet({ open, title, flavors, selectedId, onSelect, onClose }) {
  return (
    <AnimatePresence>
      {open && (
        <div className="fixed inset-0 z-50 flex items-end justify-center sm:items-center sm:p-6">
          <motion.div
            className="absolute inset-0 bg-black/40"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
          />
          <motion.div
            className="relative max-h-[82vh] w-full max-w-xl overflow-y-auto rounded-t-3xl bg-white px-6 pb-8 pt-4 shadow-2xl sm:rounded-3xl"
            initial={{ y: 60, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 60, opacity: 0 }}
            transition={{ type: "spring", stiffness: 320, damping: 30 }}
          >
            <div className="mx-auto mb-3 h-1.5 w-12 rounded-full bg-neutral-300 sm:hidden" />
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-xl font-bold text-neutral-900">{title}</h3>
              <button
                onClick={onClose}
                aria-label="Fechar"
                className="flex h-12 w-12 items-center justify-center rounded-full active:bg-neutral-100"
              >
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round">
                  <path d="M6 6l12 12M18 6L6 18" />
                </svg>
              </button>
            </div>

            <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {flavors.map((f) => {
                const selected = f.slug === selectedId;
                return (
                  <li key={f.slug}>
                    <motion.button
                      whileTap={{ scale: 0.97 }}
                      onClick={() => onSelect(f.slug)}
                      className={`flex min-h-[64px] w-full items-center gap-3.5 rounded-2xl border-2 px-4 text-left transition-colors ${
                        selected ? "border-[#FF6B00] bg-orange-50" : "border-neutral-200 bg-white"
                      }`}
                    >
                      <span
                        className="h-8 w-8 shrink-0 rounded-full border border-black/10"
                        style={{ background: f.color }}
                      />
                      <div className="flex flex-1 flex-col">
                        <span className={`text-[16px] ${selected ? "font-bold text-[#E65100]" : "font-medium text-neutral-800"}`}>
                          {f.label}
                        </span>
                        {f.price_cents > 0 && (
                          <span className="text-xs font-semibold text-neutral-500">
                            + {formatCents(f.price_cents)}
                          </span>
                        )}
                      </div>
                      {selected && (
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#E65100" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                          <path d="M5 12l5 5 9-10" />
                        </svg>
                      )}
                    </motion.button>
                  </li>
                );
              })}
            </ul>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}

/* ----------------------------- Tela principal ----------------------------- */

export default function PizzaCustomizer({ onBack, onInfo, onContinue }) {
  const navigate = useNavigate();
  const menu = useCatalogStore((s) => s.menu);
  const addPizza = useCartStore((s) => s.addPizza);

  const sizes = menu?.pizza?.sizes?.length ? menu.pizza.sizes : FALLBACK_SIZES;
  const crusts = menu?.pizza?.crusts?.length ? menu.pizza.crusts : FALLBACK_CRUSTS;
  const rawFlavors = menu?.pizza?.flavors?.length ? menu.pizza.flavors : FALLBACK_FLAVORS;

  const flavorList = useMemo(
    () =>
      rawFlavors.map((f) => ({
        ...f,
        color: f.meta?.color || "#E8742A",
      })),
    [rawFlavors]
  );

  const flavorMap = useMemo(
    () => Object.fromEntries(flavorList.map((f) => [f.slug, f])),
    [flavorList]
  );

  const defaultCrustSlug = crusts.find((c) => c.meta?.default)?.slug || crusts[0]?.slug;
  const defaultSizeSlug = sizes.find((s) => s.meta?.default)?.slug || sizes[0]?.slug;

  const [step, setStep] = useState(1);
  const [bordaId, setBordaId] = useState(defaultCrustSlug);
  const [tamanhoId, setTamanhoId] = useState(defaultSizeSlug);
  const [mode, setMode] = useState("multi");
  const [singleFlavor, setSingleFlavor] = useState(flavorList[0]?.slug || "calabresa");
  const [multiFlavors, setMultiFlavors] = useState(() => ({
    tl: flavorList[0]?.slug || "calabresa",
    tr: flavorList[1 % flavorList.length]?.slug || "calabresa",
    bl: flavorList[2 % flavorList.length]?.slug || "calabresa",
    br: flavorList[3 % flavorList.length]?.slug || "calabresa",
  }));
  const [sheet, setSheet] = useState(null);
  const [infoOpen, setInfoOpen] = useState(false);

  useEffect(() => {
    if (!crusts.some((c) => c.slug === bordaId) && defaultCrustSlug) {
      setBordaId(defaultCrustSlug);
    }
    if (!sizes.some((s) => s.slug === tamanhoId) && defaultSizeSlug) {
      setTamanhoId(defaultSizeSlug);
    }
    const fallbackSlug = flavorList[0]?.slug;
    if (!fallbackSlug) return;
    if (!flavorMap[singleFlavor]) {
      setSingleFlavor(fallbackSlug);
    }
    setMultiFlavors((prev) => ({
      tl: flavorMap[prev.tl] ? prev.tl : flavorList[0]?.slug || fallbackSlug,
      tr: flavorMap[prev.tr] ? prev.tr : flavorList[1 % flavorList.length]?.slug || fallbackSlug,
      bl: flavorMap[prev.bl] ? prev.bl : flavorList[2 % flavorList.length]?.slug || fallbackSlug,
      br: flavorMap[prev.br] ? prev.br : flavorList[3 % flavorList.length]?.slug || fallbackSlug,
    }));
  }, [crusts, sizes, flavorList, flavorMap, bordaId, tamanhoId, singleFlavor, defaultCrustSlug, defaultSizeSlug]);

  const crust = crusts.find((b) => b.slug === bordaId) || crusts[0];
  const size = sizes.find((t) => t.slug === tamanhoId) || sizes[0];

  const flavors =
    mode === "single"
      ? { tl: singleFlavor, tr: singleFlavor, bl: singleFlavor, br: singleFlavor }
      : multiFlavors;

  const maxFlavorSurcharge = Math.max(
    0,
    ...Object.values(flavors).map((slug) => flavorMap[slug]?.price_cents ?? 0)
  );
  const unitPriceCents = (size?.price_cents ?? 0) + (crust?.price_cents ?? 0) + maxFlavorSurcharge;

  const sheetSelected = sheet === "single" ? singleFlavor : sheet ? multiFlavors[sheet] : null;
  const sheetTitle = sheet === "single" ? "Escolha o sabor" : sheet ? `Sabor — ${QUADRANTS[sheet].name}` : "";

  const handleSelectFlavor = (slug) => {
    if (sheet === "single") setSingleFlavor(slug);
    else if (sheet) setMultiFlavors((prev) => ({ ...prev, [sheet]: slug }));
    setSheet(null);
  };

  const handleBack = () => {
    if (onBack) onBack();
    else navigate("/principal?categoria=pizzas");
  };

  const handleInfo = () => {
    if (onInfo) onInfo();
    else setInfoOpen(true);
  };

  const handleContinue = () => {
    const uniqueLabels = [...new Set(Object.values(flavors).map((s) => flavorMap[s]?.label || s))];
    const previewName =
      uniqueLabels.length > 1
        ? `Pizza ${size.label} (${uniqueLabels.length} sabores)`
        : `Pizza ${size.label}`;
    const crustLabel = crust.slug === "sem" ? "Sem borda" : `Borda ${crust.label}`;
    const previewDescription = `${uniqueLabels.join(" / ")} · ${crustLabel}`;

    addPizza({
      size: size.slug,
      crust: crust.slug,
      flavors,
      quantity: 1,
      previewName,
      previewDescription,
      previewUnitCents: unitPriceCents,
    });

    if (onContinue) {
      onContinue({ borda: crust.slug, tamanho: size.slug, sabores: flavors });
    } else {
      navigate("/sacola");
    }
  };

  const slices = size?.meta?.slices ?? 6;
  const scale = size?.meta?.scale ?? 0.9;

  return (
    <div className="flex min-h-screen w-full flex-col bg-white font-sans text-neutral-900 select-none">
      {/* Header em largura total */}
      <header className="flex w-full items-center justify-between px-6 pb-2 pt-5 sm:px-10 lg:px-14">
        <button
          onClick={handleBack}
          aria-label="Voltar"
          className="flex h-12 w-12 items-center justify-center rounded-full border border-neutral-200 bg-white active:bg-neutral-100"
        >
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M19 12H5M12 19l-7-7 7-7" />
          </svg>
        </button>
        <h1 className="text-xl font-extrabold tracking-wide sm:text-2xl">MONTE SUA PIZZA</h1>
        <button
          onClick={handleInfo}
          aria-label="Informações"
          className="flex h-12 w-12 items-center justify-center rounded-full border border-neutral-200 bg-white active:bg-neutral-100"
        >
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 16v-4M12 8h.01" />
          </svg>
        </button>
      </header>

      {/* Etapas */}
      <StepTabs current={step} onChange={setStep} />

      {/* Corpo em tela cheia (2 colunas no desktop / monitor horizontal, empilhado no totem vertical) */}
      <main className="grid flex-1 grid-cols-1 items-center gap-8 px-6 py-6 sm:px-10 lg:grid-cols-12 lg:px-14">
        {/* Arena interativa da Pizza */}
        <section className="relative flex min-h-[360px] w-full items-center justify-center rounded-3xl border border-orange-100 bg-gradient-to-br from-[#FFFBF5] to-[#FFF3E0] px-6 py-16 lg:col-span-7 lg:min-h-[72vh]">
          {mode === "multi" ? (
            Object.entries(QUADRANTS).map(([q, { pos }]) => (
              <CornerButton
                key={q}
                className={pos}
                flavor={flavorMap[multiFlavors[q]]}
                onClick={() => setSheet(q)}
              />
            ))
          ) : (
            <button
              type="button"
              onClick={() => setSheet("single")}
              className="absolute left-1/2 top-5 -translate-x-1/2 rounded-full border-2 border-[#FF6B00] bg-white px-5 py-2 text-[16px] font-bold text-[#E65100] shadow-sm"
            >
              Sabor: {flavorMap[singleFlavor]?.label || singleFlavor} ▾
            </button>
          )}

          <motion.div
            className="aspect-square w-[min(68vw,44vh,420px)] lg:w-[min(42vw,56vh,480px)]"
            animate={{ scale }}
            transition={{ type: "spring", stiffness: 220, damping: 20 }}
          >
            <PizzaSvg
              crust={crust}
              slices={slices}
              flavors={flavors}
              flavorMap={flavorMap}
            />
          </motion.div>
        </section>

        {/* Painel de controles */}
        <section className="flex flex-col gap-5 lg:col-span-5">
          <div>
            <h2 className="mb-2.5 text-sm font-semibold uppercase tracking-wider text-neutral-500">
              Divisão de sabores
            </h2>
            <div className="flex gap-3">
              <OptionPill
                selected={mode === "single"}
                onClick={() => {
                  setMode("single");
                  setSheet("single");
                }}
              >
                Sabor único
              </OptionPill>
              <OptionPill
                selected={mode === "multi"}
                onClick={() => {
                  setMode("multi");
                  setSheet(null);
                }}
              >
                Mais de um sabor
              </OptionPill>
            </div>
          </div>

          <div className="rounded-3xl border border-neutral-200 bg-neutral-50 p-6">
            <h2 className="mb-3 text-[15px] font-semibold text-neutral-700">Escolha a borda</h2>
            <div className="flex flex-wrap gap-2.5">
              {crusts.map((b) => (
                <OptionPill key={b.slug} selected={b.slug === bordaId} onClick={() => setBordaId(b.slug)}>
                  <span className="block leading-tight">{b.label}</span>
                  {b.price_cents > 0 && (
                    <span className="block text-[11px] opacity-80">+ {formatCents(b.price_cents)}</span>
                  )}
                </OptionPill>
              ))}
            </div>

            <div className="my-5 h-px bg-neutral-200" />

            <h2 className="mb-3 text-[15px] font-semibold text-neutral-700">Tamanho</h2>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-2 xl:grid-cols-4">
              {sizes.map((t) => (
                <SizeCard
                  key={t.slug}
                  selected={t.slug === tamanhoId}
                  onClick={() => setTamanhoId(t.slug)}
                  label={t.label}
                  priceCents={t.price_cents}
                  slices={t.meta?.slices ?? 8}
                />
              ))}
            </div>
          </div>

          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={handleContinue}
            className="flex min-h-[68px] w-full items-center justify-center gap-3 rounded-2xl bg-[#FFB800] px-6 text-xl font-extrabold text-neutral-900 shadow-lg shadow-amber-300/50"
          >
            <span>Adicionar · {formatCents(unitPriceCents)}</span>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
              <path d="M5 12h14M12 5l7 7-7 7" />
            </svg>
          </motion.button>
        </section>
      </main>

      {/* Lista de sabores */}
      <FlavorSheet
        open={sheet !== null}
        title={sheetTitle}
        flavors={flavorList}
        selectedId={sheetSelected}
        onSelect={handleSelectFlavor}
        onClose={() => setSheet(null)}
      />

      {/* Modal de informações */}
      <AnimatePresence>
        {infoOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center px-5">
            <motion.div
              className="absolute inset-0 bg-black/40"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setInfoOpen(false)}
            />
            <motion.div
              initial={{ opacity: 0, scale: 0.92 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.92 }}
              className="relative z-10 w-full max-w-sm rounded-3xl bg-white p-6 shadow-2xl"
            >
              <h3 className="text-lg font-bold text-neutral-900">Como funciona?</h3>
              <p className="mt-2 text-sm leading-relaxed text-neutral-600">
                Escolha entre sabor único ou até 4 quadrantes diferentes. Quando houver sabores com adicional, prevalece apenas o adicional do sabor mais caro selecionado.
              </p>
              <button
                type="button"
                onClick={() => setInfoOpen(false)}
                className="mt-5 h-12 w-full rounded-2xl bg-[#FF6B00] font-bold text-white"
              >
                Entendi
              </button>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
