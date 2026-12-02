import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useNavigate } from "react-router-dom";

import useCatalogStore from "../../store/useCatalogStore";
import useCartStore from "../../store/useCartStore";
import { formatCents, resolveMediaUrl } from "../../utils/api";

const FALLBACK_COMBO_IMAGE =
  "https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?auto=format&fit=crop&w=600&q=80";

/* ---------- Ícones ---------- */
const ArrowLeftIcon = () => (
  <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M19 12H5M12 19l-7-7 7-7" />
  </svg>
);

const CartIcon = () => (
  <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="9" cy="21" r="1" />
    <circle cx="20" cy="21" r="1" />
    <path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6" />
  </svg>
);

const CloseIcon = () => (
  <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
    <path d="M18 6 6 18M6 6l12 12" />
  </svg>
);

const PacManIcon = ({ className = "h-10 w-10" }) => (
  <svg viewBox="0 0 100 100" className={className} aria-hidden="true">
    <motion.path
      fill="#FF6B00"
      initial={false}
      animate={{
        d: [
          "M50 50 L91 21.3 A50 50 0 1 0 91 78.7 Z",
          "M50 50 L99.9 47.4 A50 50 0 1 0 99.9 52.6 Z",
          "M50 50 L91 21.3 A50 50 0 1 0 91 78.7 Z",
        ],
      }}
      transition={{ duration: 0.7, repeat: Infinity, ease: "easeInOut" }}
    />
    <circle cx="52" cy="26" r="5" fill="#FFFFFF" />
  </svg>
);

/* ---------- Componentes reutilizáveis ---------- */
const Header = ({ title, cartCount, onBack, onCartClick }) => (
  <header className="sticky top-0 z-20 flex w-full items-center justify-between border-b border-gray-200/70 bg-white/95 px-6 py-3.5 backdrop-blur sm:px-10 lg:px-14">
    <motion.button
      whileTap={{ scale: 0.9 }}
      onClick={onBack}
      aria-label="Voltar"
      className="flex h-12 w-12 items-center justify-center rounded-full border border-gray-200 bg-white text-gray-900"
    >
      <ArrowLeftIcon />
    </motion.button>

    <h1 className="text-xl font-extrabold uppercase tracking-wide text-gray-900 sm:text-2xl">
      {title}
    </h1>

    <motion.button
      whileTap={{ scale: 0.9 }}
      onClick={onCartClick}
      aria-label="Abrir sacola"
      className="relative flex h-12 w-12 items-center justify-center rounded-full border border-gray-200 bg-white text-gray-900"
    >
      <CartIcon />
      <AnimatePresence>
        {cartCount > 0 && (
          <motion.span
            key={cartCount}
            initial={{ scale: 0.4 }}
            animate={{ scale: 1 }}
            transition={{ type: "spring", stiffness: 500, damping: 18 }}
            className="absolute -right-1 -top-1 flex h-6 min-w-6 items-center justify-center rounded-full bg-[#FF6B00] px-1.5 text-xs font-bold text-white"
          >
            {cartCount}
          </motion.span>
        )}
      </AnimatePresence>
    </motion.button>
  </header>
);

const QuantityControl = ({ value, onChange, min = 1 }) => (
  <div className="flex h-12 w-full items-center justify-between rounded-2xl border border-gray-200 bg-gray-50">
    <motion.button
      whileTap={{ scale: 0.85 }}
      onClick={() => onChange(Math.max(min, value - 1))}
      aria-label="Diminuir quantidade"
      className="flex h-12 w-12 items-center justify-center text-2xl font-bold text-gray-900 disabled:opacity-30"
      disabled={value <= min}
    >
      −
    </motion.button>
    <span className="text-lg font-medium text-gray-900">{value}</span>
    <motion.button
      whileTap={{ scale: 0.85 }}
      onClick={() => onChange(value + 1)}
      aria-label="Aumentar quantidade"
      className="flex h-12 w-12 items-center justify-center text-2xl font-bold text-gray-900"
    >
      +
    </motion.button>
  </div>
);

const ProductCard = ({ card, quantity, onQuantityChange, onAdd, index }) => {
  const imageSrc = resolveMediaUrl(card.imageUrl);
  return (
    <motion.article
      layout
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.04 }}
      className={`relative flex flex-col overflow-hidden rounded-3xl bg-white shadow-md shadow-gray-200/80 ${
        card.isCombo ? "border-2 border-[#FF6B00]" : "border border-gray-100"
      }`}
    >
      {card.isCombo && (
        <span className="absolute left-3 top-3 z-10 flex items-center gap-1 rounded-full bg-white/95 py-1 pl-1.5 pr-3 text-xs font-bold text-[#E65100] shadow">
          <PacManIcon className="h-4 w-4" />
          COMBO
        </span>
      )}

      {imageSrc ? (
        <img
          src={imageSrc}
          alt={card.name}
          className="h-40 w-full object-cover sm:h-44"
          draggable={false}
        />
      ) : (
        <div className="flex h-40 w-full items-center justify-center bg-gradient-to-b from-amber-100 to-orange-50 text-7xl sm:h-44">
          {card.emoji || "🍔"}
        </div>
      )}

      <div className="flex flex-1 flex-col gap-2.5 p-4">
        <h2 className="text-lg font-bold leading-tight text-gray-900">
          {card.name}
        </h2>
        <p className="line-clamp-3 text-xs leading-relaxed text-gray-500 sm:text-sm">
          {card.description}
        </p>
        <p className="mt-auto text-xl font-extrabold text-[#E65100]">
          {formatCents(card.priceCents)}
        </p>

        <QuantityControl value={quantity} onChange={onQuantityChange} />
        <motion.button
          whileTap={{ scale: 0.96 }}
          onClick={() => onAdd(card)}
          className={`h-12 w-full rounded-2xl text-base font-bold ${
            card.isCombo
              ? "bg-gradient-to-r from-[#E65100] to-[#FF6B00] text-white"
              : "bg-[#FFB800] text-gray-900"
          }`}
        >
          Adicionar
        </motion.button>
      </div>
    </motion.article>
  );
};

const UpsellSheet = ({ title, subtitle, comboPriceCents, comboImage, onAddCombo, onOnlyBurger, onClose }) => (
  <div className="fixed inset-0 z-40 flex items-end justify-center sm:items-center sm:p-6">
    <motion.div
      className="absolute inset-0 bg-black/40"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    />

    <motion.section
      role="dialog"
      aria-modal="true"
      aria-label="Oferta de combo"
      className="relative z-10 w-full max-w-lg rounded-t-3xl border border-gray-100 bg-white p-6 pb-7 shadow-2xl sm:rounded-3xl"
      initial={{ y: 60, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      exit={{ y: 60, opacity: 0 }}
      transition={{ type: "spring", stiffness: 320, damping: 30 }}
    >
      <div className="flex items-start justify-between">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-orange-50">
          <PacManIcon className="h-8 w-8" />
        </div>
        <motion.button
          whileTap={{ scale: 0.85 }}
          onClick={onClose}
          aria-label="Fechar"
          className="flex h-12 w-12 items-center justify-center rounded-full border border-gray-200 text-gray-700"
        >
          <CloseIcon />
        </motion.button>
      </div>

      <div className="mt-3 flex items-end justify-between gap-4">
        <div>
          <h3 className="text-2xl font-bold text-gray-900">{title}</h3>
          <p className="mt-1 text-sm text-gray-500">{subtitle}</p>
          <p className="mt-2 text-2xl font-bold text-[#E65100]">
            + {formatCents(comboPriceCents)}
          </p>
        </div>
        {comboImage && (
          <motion.img
            src={resolveMediaUrl(comboImage)}
            alt="Batata frita e refrigerante"
            className="h-28 w-28 rounded-2xl object-cover"
            initial={{ scale: 0.8, rotate: -6, opacity: 0 }}
            animate={{ scale: 1, rotate: 0, opacity: 1 }}
            transition={{ delay: 0.15, type: "spring", stiffness: 260, damping: 18 }}
            draggable={false}
          />
        )}
      </div>

      <div className="mt-6 space-y-3">
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={onAddCombo}
          className="h-16 w-full rounded-2xl bg-gradient-to-r from-[#E65100] to-[#FF6B00] text-lg font-bold text-white shadow-lg shadow-[#E65100]/30"
        >
          Adicionar Combo
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={onOnlyBurger}
          className="h-16 w-full rounded-2xl border-2 border-gray-300 text-lg font-medium text-gray-800"
        >
          Só o Hambúrguer
        </motion.button>
      </div>
    </motion.section>
  </div>
);

/* ---------- Tela ---------- */
export default function BurgerUpsellScreen({ onBack }) {
  const navigate = useNavigate();
  const { menu, settings } = useCatalogStore();
  const { addProduct, totalItems, totalCents } = useCartStore();

  const [quantities, setQuantities] = useState({});
  const [upsellFor, setUpsellFor] = useState(null);

  const burgerCategory = (menu?.categories ?? []).find((c) => c.kind === "burger");
  const burgers = burgerCategory?.products ?? [];

  const comboPriceCents = menu?.burger_combo?.price_cents ?? settings["pricing.burger_combo_cents"] ?? 1290;
  const comboDescription =
    menu?.burger_combo?.description ||
    settings["burger_combo.description"] ||
    "Hambúrguer + Batata frita + Refrigerante.";
  const comboImage =
    menu?.burger_combo?.image_url ||
    settings["burger_combo.image_url"] ||
    FALLBACK_COMBO_IMAGE;

  const upsellTitle = settings["burger_combo.upsell_title"] || "Que tal um combo?";
  const upsellSubtitle = settings["burger_combo.upsell_subtitle"] || "Batata + Bebida por apenas";

  const getQty = (cardId) => quantities[cardId] ?? 1;
  const setQty = (cardId, value) => setQuantities((prev) => ({ ...prev, [cardId]: value }));

  const closeUpsell = () => setUpsellFor(null);

  const commitBurger = (burger, quantity, withCombo) => {
    addProduct(burger, {
      quantity,
      withCombo,
      comboExtraCents: comboPriceCents,
      comboImageUrl: comboImage,
      comboDescription,
    });
  };

  const handleAdd = (card) => {
    const qty = getQty(card.cardId);
    if (card.isCombo) {
      commitBurger(card.burger, qty, true);
      setQty(card.cardId, 1);
      return;
    }
    if (card.burger.combo_eligible) {
      setUpsellFor(card);
    } else {
      commitBurger(card.burger, qty, false);
      setQty(card.cardId, 1);
    }
  };

  const handleUpsellChoice = (withCombo) => {
    if (!upsellFor) return;
    const qty = getQty(upsellFor.cardId);
    commitBurger(upsellFor.burger, qty, withCombo);
    setQty(upsellFor.cardId, 1);
    closeUpsell();
  };

  const handleBack = onBack ?? (() => navigate("/principal?categoria=hamburgueres"));

  return (
    <div className="min-h-screen w-full bg-[#FAFAFA] pb-24 font-sans text-gray-900">
      <Header
        title={burgerCategory?.grid_title || "Hambúrgueres"}
        cartCount={totalItems}
        onBack={handleBack}
        onCartClick={() => navigate("/sacola")}
      />

      <main className="grid w-full grid-cols-2 gap-5 px-6 pb-10 pt-6 sm:px-10 md:grid-cols-3 lg:grid-cols-4 lg:px-14">
        {burgers.flatMap((burger, i) => {
          const singleCard = {
            cardId: `burger-${burger.id}`,
            burger,
            name: burger.name,
            description: burger.description || burger.subtitle || "",
            priceCents: burger.price_cents,
            imageUrl: burger.image_url,
            emoji: burger.emoji,
            isCombo: false,
          };
          const cards = [singleCard];
          if (burger.combo_eligible) {
            cards.push({
              cardId: `burger-${burger.id}-combo`,
              burger,
              name: `Combo ${burger.name}`,
              description: comboDescription,
              priceCents: burger.price_cents + comboPriceCents,
              imageUrl: comboImage,
              emoji: "🍔",
              isCombo: true,
            });
          }
          return cards.map((card, j) => (
            <ProductCard
              key={card.cardId}
              index={i * 2 + j}
              card={card}
              quantity={getQty(card.cardId)}
              onQuantityChange={(value) => setQty(card.cardId, value)}
              onAdd={handleAdd}
            />
          ));
        })}
      </main>

      {totalItems > 0 && (
        <div className="fixed inset-x-0 bottom-0 z-20 flex w-full items-center justify-between border-t border-gray-200 bg-white/95 px-6 py-4 shadow-[0_-4px_20px_rgba(0,0,0,0.06)] backdrop-blur sm:px-10 lg:px-14">
          <p className="text-base text-gray-700 sm:text-lg">
            <span className="font-bold text-gray-900">Sacola:</span> {totalItems}{" "}
            {totalItems === 1 ? "item" : "itens"} ·{" "}
            <span className="font-extrabold text-[#E65100]">{formatCents(totalCents)}</span>
          </p>
          <motion.button
            whileTap={{ scale: 0.96 }}
            onClick={() => navigate("/sacola")}
            className="rounded-full bg-gradient-to-r from-[#E65100] to-[#FF6B00] px-8 py-3.5 text-base font-bold text-white shadow-md"
          >
            VER SACOLA →
          </motion.button>
        </div>
      )}

      <AnimatePresence>
        {upsellFor && (
          <UpsellSheet
            title={upsellTitle}
            subtitle={upsellSubtitle}
            comboPriceCents={comboPriceCents}
            comboImage={comboImage}
            onAddCombo={() => handleUpsellChoice(true)}
            onOnlyBurger={() => handleUpsellChoice(false)}
            onClose={closeUpsell}
          />
        )}
      </AnimatePresence>
    </div>
  );
}
