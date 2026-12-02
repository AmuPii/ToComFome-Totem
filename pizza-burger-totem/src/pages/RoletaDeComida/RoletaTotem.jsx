import { useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useNavigate } from "react-router-dom";

import useCatalogStore from "../../store/useCatalogStore";
import useCartStore from "../../store/useCartStore";
import { formatCents } from "../../utils/api";

/* ----------------------------- Tema ----------------------------- */

const LIGHT = {
  page: "#FFF8F0",
  glow: "rgba(255,107,0,0.18)",
  text: "#1A1A1A",
  sub: "#4B5563",
  eyebrow: "#E65100",
  rim: "#FFFFFF",
  rimLight: "#FF6B00",
  segStroke: "#FFFFFF",
  hub: "#FFFFFF",
  card: "#FFFFFF",
  cardShadow: "0 16px 48px rgba(230,81,0,0.22)",
  chip: "#FFF1E0",
  price: "#E65100",
  wheelShadow: "drop-shadow(0 8px 24px rgba(0,0,0,0.22))",
  pointerShadow: "drop-shadow(0 6px 10px rgba(0,0,0,0.28))",
};

const THEME = LIGHT;

const C = {
  orange: "#E65100",
  orangeLight: "#FF6B00",
  yellow: "#FFB800",
  ink: "#121212",
};

const FONT = 'Inter, "SF Pro Display", -apple-system, "Segoe UI", system-ui, sans-serif';

export const MENU_ITEMS = [
  { id: 1, product_id: 1, name: "Calabresa", label: "Calabresa", kind: "pizza", price_cents: 4990, emoji: "🍕" },
  { id: 2, product_id: 7, name: "Cheeseburger Clássico", label: "Cheeseburger", kind: "burger", price_cents: 2990, emoji: "🍔" },
  { id: 3, product_id: 5, name: "Mussarela", label: "Mussarela", kind: "pizza", price_cents: 4990, emoji: "🍕" },
  { id: 4, product_id: 8, name: "Bacon Burger", label: "Bacon Burger", kind: "burger", price_cents: 3490, emoji: "🍔" },
];

const SEGMENT_STYLE = {
  pizza: { fill: C.orange, text: "#FFFFFF", badge: "Pizza" },
  burger: { fill: C.yellow, text: C.ink, badge: "Hambúrguer" },
  drink: { fill: "#FB923C", text: "#FFFFFF", badge: "Bebida" },
  other: { fill: "#F59E0B", text: C.ink, badge: "Especial" },
};

const CONFETTI_COLORS = ["#FFB800", "#FF6B00", "#E65100", "#FFFFFF", "#FFD54F"];
const SPIN_DURATION = 5.8;
const WHEEL_SIZE = "clamp(240px, min(68vw, 48vh), 440px)";

/* ----------------------------- Geometria ----------------------------- */

const CX = 200;
const CY = 200;
const R = 196;

const polar = (cx, cy, r, deg) => {
  const a = ((deg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(a), cy + r * Math.sin(a)];
};

const segmentPath = (i, seg) => {
  if (seg >= 360) {
    return `M${CX} ${CY - R} A${R} ${R} 0 1 1 ${CX - 0.01} ${CY - R} Z`;
  }
  const [x1, y1] = polar(CX, CY, R, i * seg);
  const [x2, y2] = polar(CX, CY, R, (i + 1) * seg);
  const largeArc = seg > 180 ? 1 : 0;
  return `M${CX} ${CY} L${x1} ${y1} A${R} ${R} 0 ${largeArc} 1 ${x2} ${y2} Z`;
};

const fill = (p = 0) => ({ position: "absolute", top: p, left: p, right: p, bottom: p });

const buttonBase = {
  boxSizing: "border-box",
  height: "3.75rem",
  borderRadius: 9999,
  fontFamily: "inherit",
  fontWeight: 700,
  cursor: "pointer",
  touchAction: "manipulation",
  WebkitTapHighlightColor: "transparent",
};

/* ----------------------------- Sub-componentes ----------------------------- */

const PAC_OPEN = "M50 50 L93.3 25 A50 50 0 1 0 93.3 75 Z";
const PAC_CLOSED = "M50 50 L100 48.3 A50 50 0 1 0 100 51.7 Z";

function PacManHub({ fast }) {
  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: "50%",
        zIndex: 10,
        width: "17%",
        height: "17%",
        boxSizing: "border-box",
        padding: "5%",
        transform: "translate(-50%, -50%)",
        borderRadius: "50%",
        background: THEME.hub,
        boxShadow: `0 0 0 4px ${C.orange}, 0 0 30px rgba(255,184,0,0.35)`,
      }}
    >
      <svg viewBox="0 0 100 100" style={{ display: "block", width: "100%", height: "100%" }}>
        <motion.path
          fill={C.yellow}
          initial={{ d: PAC_OPEN }}
          animate={{ d: [PAC_OPEN, PAC_CLOSED, PAC_OPEN] }}
          transition={{ duration: fast ? 0.3 : 0.7, repeat: Infinity, ease: "easeInOut" }}
        />
        <circle cx="56" cy="24" r="5" fill={C.ink} />
      </svg>
    </div>
  );
}

function RimLights({ active }) {
  const lights = Array.from({ length: 20 }, (_, i) => {
    const [x, y] = polar(220, 220, 203, (i * 360) / 20);
    return { i, x, y };
  });

  return (
    <svg viewBox="0 0 440 440" style={{ ...fill(0), width: "100%", height: "100%" }}>
      <circle cx="220" cy="220" r="214" fill={THEME.rim} stroke={C.orange} strokeWidth="6" />
      {lights.map(({ i, x, y }) => (
        <motion.circle
          key={i}
          cx={x}
          cy={y}
          r="5.5"
          fill={THEME.rimLight}
          animate={{ opacity: [1, 0.25, 1] }}
          transition={{
            duration: active ? 0.3 : 1.2,
            delay: (i % 2) * (active ? 0.15 : 0.6),
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      ))}
    </svg>
  );
}

function Pointer({ spinning }) {
  /*
   * O arco `M30 78 L4 22 A28 28 0 1 1 56 22 Z` tem topo em y = -16.4
   * (com strokeWidth=4 chega a y = -18.4). O viewBox `-6 -24 72 108` garante
   * que a curva superior e a sombra nunca sejam cortadas.
   */
  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: "-4%",
        zIndex: 20,
        width: "13%",
        transform: "translateX(-50%)",
        pointerEvents: "none",
      }}
    >
      <motion.div
        style={{ originX: 0.5, originY: 0.28 }}
        animate={spinning ? { rotate: [0, -16, 0] } : { rotate: 0 }}
        transition={spinning ? { duration: 0.16, repeat: Infinity, ease: "easeOut" } : { duration: 0.2 }}
      >
        <svg
          viewBox="-6 -24 72 108"
          style={{
            display: "block",
            width: "100%",
            overflow: "visible",
            filter: THEME.pointerShadow,
          }}
        >
          <path d="M30 78 L4 22 A28 28 0 1 1 56 22 Z" fill={C.yellow} stroke={C.ink} strokeWidth="4" strokeLinejoin="round" />
          <circle cx="30" cy="20" r="9" fill={C.ink} />
        </svg>
      </motion.div>
    </div>
  );
}

function Confetti({ burstKey }) {
  const pieces = useMemo(
    () =>
      Array.from({ length: 40 }, (_, i) => {
        const angle = Math.random() * Math.PI * 2;
        const dist = 160 + Math.random() * 260;
        return {
          id: i,
          x: Math.cos(angle) * dist,
          y: Math.sin(angle) * dist - 60,
          rotate: Math.random() * 720 - 360,
          size: 8 + Math.random() * 10,
          color: CONFETTI_COLORS[i % CONFETTI_COLORS.length],
          delay: Math.random() * 0.12,
          round: i % 3 === 0,
        };
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [burstKey]
  );

  return (
    <div
      style={{
        ...fill(0),
        zIndex: 30,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      {pieces.map((p) => (
        <motion.span
          key={p.id}
          style={{
            position: "absolute",
            display: "block",
            width: p.size,
            height: p.round ? p.size : p.size * 0.5,
            borderRadius: p.round ? "50%" : 2,
            background: p.color,
          }}
          initial={{ x: 0, y: 0, opacity: 1, scale: 0 }}
          animate={{
            x: p.x,
            y: p.y + 120,
            rotate: p.rotate,
            opacity: [1, 1, 0],
            scale: [0, 1, 1],
          }}
          transition={{ duration: 1.7, delay: p.delay, ease: "easeOut" }}
        />
      ))}
    </div>
  );
}

/* ----------------------------- Tela principal ----------------------------- */

export default function RoletaTotem({ items: itemsProp, onAddToBag }) {
  const navigate = useNavigate();
  const { menu, settings, findProductById } = useCatalogStore();
  const { addProduct, totalItems } = useCartStore();

  const items = useMemo(() => {
    const raw = itemsProp ?? (menu?.roulette?.length ? menu.roulette : MENU_ITEMS);
    return raw.map((it) => ({
      id: it.id,
      product_id: it.product_id,
      name: it.name,
      label: it.label || it.name,
      kind: it.kind || it.type || "pizza",
      price_cents: it.price_cents ?? Math.round((it.price || 0) * 100),
      emoji: it.emoji || "🍽️",
      image_url: it.image_url || null,
    }));
  }, [itemsProp, menu]);

  const SEG = items.length > 0 ? 360 / items.length : 360;

  const eyebrow = settings["roulette.eyebrow"] || "Pizza & Burger";
  const title = settings["roulette.title"] || "Roleta da Sorte";
  const subtitle = settings["roulette.subtitle"] || "Gire e descubra o seu lanche!";

  const [rotation, setRotation] = useState(0);
  const [spinning, setSpinning] = useState(false);
  const [winner, setWinner] = useState(null);
  const [burst, setBurst] = useState(0);
  const targetRef = useRef(0);

  const spin = () => {
    if (spinning || items.length === 0) return;

    const idx = Math.floor(Math.random() * items.length);
    const jitter = (Math.random() - 0.5) * SEG * 0.7;
    const center = idx * SEG + SEG / 2;
    const desired = (360 - center + jitter + 360) % 360;
    const base = rotation - (((rotation % 360) + 360) % 360);
    const next = base + 360 * (5 + Math.floor(Math.random() * 3)) + desired;

    targetRef.current = idx;
    setWinner(null);
    setSpinning(true);
    setRotation(next);
  };

  const handleSpinEnd = () => {
    if (!spinning) return;
    setSpinning(false);
    setWinner(items[targetRef.current]);
    setBurst((b) => b + 1);
  };

  const reset = () => {
    if (spinning) return;
    setWinner(null);
  };

  const handleAddWinner = () => {
    if (!winner) return;
    if (onAddToBag) {
      onAddToBag(winner);
      return;
    }
    const found = winner.product_id ? findProductById(winner.product_id) : null;
    const product = found?.product ?? {
      id: winner.product_id,
      name: winner.name,
      price_cents: winner.price_cents,
      emoji: winner.emoji,
      image_url: winner.image_url,
    };
    addProduct(product, { quantity: 1, withCombo: false });
    navigate("/sacola");
  };

  return (
    <section
      style={{
        position: "relative",
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: "0.75rem",
        width: "100%",
        minHeight: "100vh",
        padding: "1rem 1.5rem 1.5rem",
        overflow: "hidden",
        background: THEME.page,
        color: THEME.text,
        fontFamily: FONT,
        userSelect: "none",
        WebkitUserSelect: "none",
      }}
    >
      {/* brilho de fundo */}
      <div
        style={{
          ...fill(0),
          pointerEvents: "none",
          background: `radial-gradient(circle at 50% 42%, ${THEME.glow}, transparent 62%)`,
        }}
      />

      {/* Barra superior compacta (Voltar + Título + Sacola na mesma faixa) */}
      <header
        style={{
          position: "relative",
          zIndex: 20,
          display: "flex",
          width: "100%",
          maxWidth: "72rem",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "1rem",
        }}
      >
        <motion.button
          type="button"
          whileTap={{ scale: 0.92 }}
          onClick={() => navigate("/lanches")}
          aria-label="Voltar"
          style={{
            display: "flex",
            flexShrink: 0,
            alignItems: "center",
            justifyContent: "center",
            width: 50,
            height: 50,
            borderRadius: "9999px",
            border: "1px solid #E5E7EB",
            background: "#FFFFFF",
            color: THEME.text,
            cursor: "pointer",
            boxShadow: "0 2px 8px rgba(0,0,0,0.06)",
          }}
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M19 12H5M12 19l-7-7 7-7" />
          </svg>
        </motion.button>

        <div style={{ textAlign: "center", flex: 1 }}>
          <p
            style={{
              margin: 0,
              fontSize: "0.85rem",
              fontWeight: 600,
              textTransform: "uppercase",
              letterSpacing: "0.3em",
              color: THEME.eyebrow,
            }}
          >
            {eyebrow}
          </p>
          <h1
            style={{
              margin: "0.2rem 0 0",
              fontSize: "clamp(1.6rem, 4.5vw, 2.5rem)",
              fontWeight: 800,
              lineHeight: 1.1,
            }}
          >
            {title}
          </h1>
          <p style={{ margin: "0.2rem 0 0", fontSize: "clamp(0.9rem, 2.2vw, 1.1rem)", color: THEME.sub }}>
            {subtitle}
          </p>
        </div>

        <motion.button
          type="button"
          whileTap={{ scale: 0.92 }}
          onClick={() => navigate("/sacola")}
          aria-label="Abrir sacola"
          style={{
            position: "relative",
            display: "flex",
            flexShrink: 0,
            alignItems: "center",
            justifyContent: "center",
            width: 50,
            height: 50,
            borderRadius: "9999px",
            border: "1px solid #E5E7EB",
            background: "#FFFFFF",
            color: THEME.text,
            cursor: "pointer",
            boxShadow: "0 2px 8px rgba(0,0,0,0.06)",
          }}
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="9" cy="21" r="1" />
            <circle cx="20" cy="21" r="1" />
            <path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6" />
          </svg>
          {totalItems > 0 && (
            <span
              style={{
                position: "absolute",
                top: -4,
                right: -4,
                minWidth: 24,
                height: 24,
                padding: "0 6px",
                borderRadius: 9999,
                background: C.orange,
                color: "#FFFFFF",
                fontSize: 12,
                fontWeight: 700,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              {totalItems}
            </span>
          )}
        </motion.button>
      </header>

      {/* Roleta com folga superior para o seletor não cortar */}
      <div
        style={{
          position: "relative",
          zIndex: 10,
          flexShrink: 0,
          width: WHEEL_SIZE,
          height: WHEEL_SIZE,
          margin: "1.1rem auto 0.25rem",
        }}
      >
        <RimLights active={spinning} />

        <motion.div
          style={fill("7%")}
          animate={{ rotate: rotation }}
          transition={{
            duration: spinning ? SPIN_DURATION : 0,
            ease: [0.17, 0.67, 0.12, 0.99],
          }}
          onAnimationComplete={handleSpinEnd}
        >
          <svg
            viewBox="0 0 400 400"
            style={{ display: "block", width: "100%", height: "100%", filter: THEME.wheelShadow }}
          >
            {items.map((item, i) => {
              const style = SEGMENT_STYLE[item.kind] || SEGMENT_STYLE.other;
              const dimmed = winner && winner.id !== item.id;
              const mid = i * SEG + SEG / 2;
              return (
                <g key={item.id} style={{ opacity: dimmed ? 0.35 : 1, transition: "opacity 0.4s" }}>
                  <path d={segmentPath(i, SEG)} fill={style.fill} stroke={THEME.segStroke} strokeWidth="3" />
                  <g transform={`rotate(${mid - 90} ${CX} ${CY})`}>
                    <text
                      x={CX + R - 24}
                      y={CY}
                      fontSize="24"
                      textAnchor="middle"
                      dominantBaseline="central"
                    >
                      {item.emoji}
                    </text>
                    <text
                      x={CX + R - 46}
                      y={CY}
                      fontSize="14"
                      fontWeight="700"
                      fill={style.text}
                      textAnchor="end"
                      dominantBaseline="central"
                    >
                      {item.label}
                    </text>
                  </g>
                </g>
              );
            })}

            {winner && (
              <motion.path
                d={segmentPath(items.findIndex((it) => it.id === winner.id), SEG)}
                fill="#FFFFFF"
                stroke="#FFFFFF"
                strokeWidth="4"
                initial={{ opacity: 0 }}
                animate={{ opacity: [0, 0.45, 0.05, 0.45, 0.05] }}
                transition={{ duration: 1.6, ease: "easeInOut" }}
              />
            )}
          </svg>
        </motion.div>

        <PacManHub fast={spinning} />
        <Pointer spinning={spinning} />

        {winner && <Confetti burstKey={burst} />}
      </div>

      {/* Ações / Resultado logo abaixo da roleta (sem precisar rolar a página) */}
      <div
        style={{
          position: "relative",
          zIndex: 10,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          width: "100%",
          maxWidth: "36rem",
          marginTop: "0.25rem",
        }}
      >
        <AnimatePresence mode="wait">
          {!winner ? (
            <motion.button
              key="spin"
              type="button"
              onClick={spin}
              disabled={spinning || items.length === 0}
              initial={{ opacity: 0, y: 16 }}
              animate={
                spinning
                  ? { opacity: 0.7, y: 0, scale: 1 }
                  : { opacity: 1, y: 0, scale: [1, 1.03, 1] }
              }
              exit={{ opacity: 0, y: 16 }}
              transition={
                spinning
                  ? { duration: 0.2 }
                  : { scale: { duration: 1.6, repeat: Infinity, ease: "easeInOut" }, duration: 0.3 }
              }
              whileTap={{ scale: 0.95 }}
              style={{
                ...buttonBase,
                width: "100%",
                height: "4.5rem",
                border: "none",
                background: C.yellow,
                color: C.ink,
                fontSize: "clamp(1.25rem, 3.5vw, 1.65rem)",
                fontWeight: 800,
                textTransform: "uppercase",
                letterSpacing: "0.03em",
                boxShadow: "0 10px 32px rgba(255,184,0,0.35)",
                cursor: spinning ? "not-allowed" : "pointer",
              }}
            >
              {spinning ? "Girando..." : "Girar Roleta"}
            </motion.button>
          ) : (
            <motion.div
              key="result"
              initial={{ opacity: 0, y: 30, scale: 0.94 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20 }}
              transition={{ type: "spring", stiffness: 240, damping: 22 }}
              style={{
                boxSizing: "border-box",
                width: "100%",
                padding: "1.25rem 1.5rem",
                borderRadius: "1.5rem",
                border: "1px solid rgba(255,184,0,0.45)",
                background: THEME.card,
                boxShadow: THEME.cardShadow,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
                <motion.div
                  animate={{ rotate: [0, -10, 10, -10, 0], scale: [1, 1.15, 1] }}
                  transition={{ duration: 0.9, delay: 0.2 }}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                    width: 68,
                    height: 68,
                    borderRadius: "1.1rem",
                    background: THEME.chip,
                    fontSize: "2.4rem",
                  }}
                >
                  {winner.emoji}
                </motion.div>

                <div style={{ flex: 1, minWidth: 0 }}>
                  <span
                    style={{
                      display: "inline-block",
                      padding: "0.2rem 0.75rem",
                      borderRadius: 9999,
                      background: C.orange,
                      color: "#FFFFFF",
                      fontSize: "0.75rem",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.05em",
                    }}
                  >
                    {(SEGMENT_STYLE[winner.kind] || SEGMENT_STYLE.other).badge}
                  </span>
                  <h2
                    style={{
                      margin: "0.3rem 0 0",
                      fontSize: "clamp(1.2rem, 3vw, 1.65rem)",
                      fontWeight: 800,
                      lineHeight: 1.15,
                    }}
                  >
                    {winner.name}
                  </h2>
                </div>

                <p
                  style={{
                    flexShrink: 0,
                    margin: 0,
                    fontSize: "clamp(1.25rem, 3vw, 1.75rem)",
                    fontWeight: 800,
                    color: THEME.price,
                  }}
                >
                  {formatCents(winner.price_cents)}
                </p>
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1fr 1fr",
                  gap: "0.75rem",
                  marginTop: "1rem",
                }}
              >
                <motion.button
                  type="button"
                  whileTap={{ scale: 0.95 }}
                  onClick={handleAddWinner}
                  style={{
                    ...buttonBase,
                    border: "none",
                    background: C.yellow,
                    color: C.ink,
                    fontSize: "1rem",
                    boxShadow: "0 8px 24px rgba(255,184,0,0.3)",
                  }}
                >
                  Adicionar à Sacola
                </motion.button>
                <motion.button
                  type="button"
                  whileTap={{ scale: 0.95 }}
                  onClick={reset}
                  style={{
                    ...buttonBase,
                    border: `3px solid ${C.orangeLight}`,
                    background: "transparent",
                    color: C.orangeLight,
                    fontSize: "1rem",
                  }}
                >
                  Girar Novamente
                </motion.button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </section>
  );
}
