import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ShoppingCart, ChevronRight, ArrowRight, ClipboardList, Check } from "lucide-react";
import { useNavigate, useSearchParams } from "react-router-dom";

import useCartStore from "../../store/useCartStore";
import useCatalogStore from "../../store/useCatalogStore";
import { formatCents, resolveMediaUrl } from "../../utils/api";

/* ---------- Cores ---------- */
const ORANGE = "#FF6B00";
const WHITE = "#FFFFFF";
const TEXT_DARK = "#374151";
const BORDER = "#E5E7EB";

const tap = { whileTap: { scale: 0.97 }, transition: { type: "spring", stiffness: 400, damping: 22 } };

/* Mostra a foto (`image`) quando existir; senão usa o emoji como reserva */
function Media({ image, emoji, alt = "", imgClassName, emojiClassName }) {
  const resolved = resolveMediaUrl(image);
  if (resolved) {
    return (
      <img
        src={resolved}
        alt={alt}
        draggable={false}
        className={`select-none object-cover ${imgClassName}`}
      />
    );
  }
  return <span className={`select-none ${emojiClassName}`}>{emoji || "🍽️"}</span>;
}

/* ---------- Logo Pac-Man animado ---------- */
const MOUTH_OPEN = "M50 50 L95 22 A50 50 0 1 0 95 78 Z";
const MOUTH_CLOSED = "M50 50 L99 47 A50 50 0 1 0 99 53 Z";

function PacLogo({ size = 44 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden>
      <defs>
        <linearGradient id="pac" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FF6B00" />
          <stop offset="100%" stopColor="#E65100" />
        </linearGradient>
      </defs>
      <motion.path
        fill="url(#pac)"
        initial={{ d: MOUTH_OPEN }}
        animate={{ d: [MOUTH_OPEN, MOUTH_CLOSED, MOUTH_OPEN] }}
        transition={{ duration: 0.8, repeat: Infinity, ease: "easeInOut" }}
      />
      <circle cx="55" cy="28" r="6" fill="#121212" />
    </svg>
  );
}

/* ---------- Header ---------- */
function Header({ firstName, secondName, cartCount, onBrandClick, onCartClick }) {
  return (
    <header className="flex w-full items-center justify-between border-b border-gray-200/70 bg-white px-6 py-4 sm:px-10 lg:px-14">
      <button
        type="button"
        onClick={onBrandClick}
        className="flex items-center gap-3 text-left active:opacity-80"
      >
        <PacLogo />
        <h1 className="text-2xl font-extrabold tracking-wide text-gray-900">
          {firstName} <span className="text-[#FF6B00]">&amp;</span> {secondName}
        </h1>
      </button>

      <motion.button
        aria-label="Abrir carrinho"
        onClick={onCartClick}
        initial={false}
        animate={{ backgroundColor: WHITE, color: TEXT_DARK, borderColor: BORDER }}
        whileTap={{ scale: 0.96, backgroundColor: ORANGE, color: WHITE, borderColor: ORANGE }}
        transition={{ type: "spring", stiffness: 400, damping: 22 }}
        className="relative flex h-13 w-13 items-center justify-center rounded-2xl border p-3 shadow-sm"
      >
        <ShoppingCart size={26} color="currentColor" />
        {cartCount > 0 && (
          <motion.span
            key={cartCount}
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="absolute -right-1.5 -top-1.5 flex h-6 min-w-6 items-center justify-center rounded-full bg-[#E65100] px-1.5 text-xs font-bold text-white"
          >
            {cartCount}
          </motion.span>
        )}
      </motion.button>
    </header>
  );
}

/* ---------- Tabs ---------- */
function Tabs({ categories, activeSlug, onChange }) {
  return (
    <nav className="flex w-full gap-3 overflow-x-auto px-6 pt-5 pb-2 sm:px-10 lg:px-14 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
      {categories.map((cat) => {
        const isActive = cat.slug === activeSlug;
        return (
          <motion.button
            key={cat.slug}
            onClick={() => onChange(cat.slug)}
            aria-pressed={isActive}
            initial={false}
            animate={{
              backgroundColor: isActive ? ORANGE : WHITE,
              color: isActive ? WHITE : TEXT_DARK,
              borderColor: isActive ? ORANGE : BORDER,
            }}
            whileTap={{ scale: 0.96 }}
            transition={{ duration: 0.2 }}
            className="shrink-0 rounded-full border px-8 py-3.5 text-base font-bold shadow-sm"
          >
            {cat.tab_label}
          </motion.button>
        );
      })}
    </nav>
  );
}

/* ---------- Card de combo ---------- */
function PromoCard({ combo, onClick }) {
  return (
    <motion.section
      {...tap}
      onClick={onClick}
      className="relative flex h-full min-h-[190px] cursor-pointer items-center overflow-hidden rounded-3xl border border-[#FF6B00]/30 bg-gradient-to-br from-[#FFE9D2] via-[#FFF6EC] to-white p-6 shadow-sm"
    >
      <div className="absolute -right-10 top-1/2 h-60 w-60 -translate-y-1/2 rounded-full bg-[#FF6B00]/20 blur-3xl" />

      <div className="relative z-10 max-w-[62%]">
        <span className="inline-block rounded-md bg-[#E65100] px-3 py-1 text-xs font-bold tracking-wide text-white">
          {combo.badge}
        </span>
        <h2 className="mt-3 text-2xl font-extrabold leading-tight text-gray-900 sm:text-3xl">
          {combo.title}
        </h2>
        {combo.subtitle && (
          <p className="mt-1 text-base font-semibold text-gray-800">{combo.subtitle}</p>
        )}
        <p className="mt-2 text-3xl font-extrabold text-[#E65100]">
          {formatCents(combo.price_cents)}
        </p>
        <span className="mt-3 inline-flex items-center gap-1 text-sm font-bold text-[#E65100]">
          Adicionar combo <ChevronRight size={16} />
        </span>
      </div>

      <div className="absolute right-6 top-1/2 -translate-y-1/2 drop-shadow-[0_8px_16px_rgba(230,81,0,0.35)]">
        <motion.div
          animate={{ y: [0, -6, 0] }}
          transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
        >
          <Media
            image={combo.image_url}
            emoji={combo.emoji}
            alt={combo.title}
            imgClassName="h-36 w-36 rounded-2xl"
            emojiClassName="text-8xl"
          />
        </motion.div>
      </div>
      {(combo.extra_image_url || combo.extra_emoji) && (
        <div className="absolute bottom-3 right-6">
          <Media
            image={combo.extra_image_url}
            emoji={combo.extra_emoji}
            imgClassName="h-16 w-16 rounded-xl"
            emojiClassName="text-5xl"
          />
        </div>
      )}
    </motion.section>
  );
}

/* ---------- Card "Monte sua..." ---------- */
function BuildCard({ data, onClick }) {
  return (
    <motion.section
      {...tap}
      onClick={onClick}
      className="flex h-full min-h-[190px] cursor-pointer items-center justify-between rounded-3xl border border-gray-200 bg-white p-6 shadow-sm"
    >
      <div className="max-w-[58%]">
        <span className="inline-block rounded-md bg-orange-100 px-3 py-1 text-xs font-bold tracking-wide text-[#E65100]">
          DO SEU JEITO
        </span>
        <h3 className="mt-3 text-2xl font-extrabold tracking-wide text-gray-900">{data.title}</h3>
        <p className="mt-1.5 text-sm leading-relaxed text-gray-500 sm:text-base">{data.description}</p>
      </div>

      <div className="flex items-center gap-4">
        <motion.div
          className="drop-shadow-[0_6px_12px_rgba(230,81,0,0.3)]"
          animate={{ rotate: 360 }}
          transition={{ duration: 18, repeat: Infinity, ease: "linear" }}
        >
          <Media
            image={data.image_url}
            emoji={data.emoji}
            alt={data.title}
            imgClassName="h-28 w-28 rounded-full"
            emojiClassName="text-7xl sm:text-8xl"
          />
        </motion.div>
        <ArrowRight className="text-[#E65100]" size={30} />
      </div>
    </motion.section>
  );
}

/* ---------- Card de produto (grid) ---------- */
function ProductCard({ product, index, onClick }) {
  const glow = product.glow || "from-orange-100";
  return (
    <motion.button
      {...tap}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0, transition: { delay: 0.04 * index, duration: 0.3 } }}
      onClick={() => onClick(product)}
      className="flex flex-col overflow-hidden rounded-3xl border border-gray-200 bg-white text-left shadow-sm transition-shadow hover:shadow-md"
    >
      <div className={`flex h-36 w-full items-center justify-center overflow-hidden bg-gradient-to-b sm:h-40 ${glow} to-transparent`}>
        <Media
          image={product.image_url}
          emoji={product.emoji}
          alt={product.name}
          imgClassName="h-full w-full"
          emojiClassName="text-7xl"
        />
      </div>
      <div className="flex flex-1 flex-col p-4">
        <h4 className="text-lg font-bold text-gray-900">{product.name}</h4>
        <p className="mt-0.5 line-clamp-2 text-sm text-gray-500">{product.subtitle || product.description}</p>
        <p className="mt-auto pt-3 text-xl font-extrabold text-[#E65100]">
          {formatCents(product.price_cents)}
        </p>
      </div>
    </motion.button>
  );
}

/* ---------- Barra inferior fixa ---------- */
function BottomBar({ items, totalCents, onOpen }) {
  return (
    <motion.footer
      initial={{ y: 100 }}
      animate={{ y: 0 }}
      transition={{ type: "spring", stiffness: 200, damping: 24 }}
      className="fixed inset-x-0 bottom-0 z-50 flex w-full items-center justify-between border-t border-gray-200 bg-white/95 px-6 py-4 shadow-[0_-4px_20px_rgba(0,0,0,0.06)] backdrop-blur sm:px-10 lg:px-14"
    >
      <div className="flex items-center gap-3">
        <ClipboardList className="text-[#E65100]" size={28} />
        <p className="text-base text-gray-600 sm:text-lg">
          <span className="font-bold text-gray-900">Meu Pedido:</span>{" "}
          {items} {items === 1 ? "item" : "itens"} ·{" "}
          <span className="font-extrabold text-[#E65100]">{formatCents(totalCents)}</span>
        </p>
      </div>

      <motion.button
        {...tap}
        onClick={onOpen}
        className="flex items-center gap-2 rounded-full bg-gradient-to-r from-[#E65100] to-[#FF6B00] px-8 py-4 text-base font-bold text-white shadow-[0_6px_18px_rgba(255,107,0,0.35)]"
      >
        VER SACOLA <ArrowRight size={20} />
      </motion.button>
    </motion.footer>
  );
}

/* ---------- Tela Home ---------- */
export default function Home() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [toast, setToast] = useState(null);

  const { menu, settings, loading, error, loadCatalog } = useCatalogStore();
  const { addProduct, addCombo, totalCents, totalItems } = useCartStore();

  const categories = menu?.categories ?? [];
  const requestedSlug = searchParams.get("categoria");
  const activeCategory =
    categories.find((c) => c.slug === requestedSlug) ?? categories[0] ?? null;

  const firstName = settings["brand.first_name"] || "PIZZA";
  const secondName = settings["brand.second_name"] || "BURGER";

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => {
      setToast((curr) => (curr === msg ? null : curr));
    }, 1800);
  };

  function selecionarAba(slug) {
    setSearchParams({ categoria: slug });
  }

  function handleAddProduct(product) {
    addProduct(product, { quantity: 1, withCombo: false });
    showToast(`${product.name} adicionado!`);
  }

  function handleAddCombo(combo) {
    addCombo(combo, 1);
    showToast(`${combo.title} adicionado!`);
  }

  function irParaPersonalizacao() {
    if (!activeCategory) return;
    if (activeCategory.kind === "burger") {
      navigate("/hamburguer");
    } else {
      navigate("/pizza");
    }
  }

  const hasHeroBoth = Boolean(activeCategory?.combo && activeCategory?.build);

  return (
    <main className="min-h-screen w-full bg-[#FAFAFA] pb-28 font-sans text-gray-900">
      <Header
        firstName={firstName}
        secondName={secondName}
        cartCount={totalItems}
        onBrandClick={() => navigate("/lanches")}
        onCartClick={() => navigate("/sacola")}
      />

      {categories.length > 0 && activeCategory && (
        <Tabs
          categories={categories}
          activeSlug={activeCategory.slug}
          onChange={selecionarAba}
        />
      )}

      {loading && !menu && (
        <div className="flex flex-col items-center justify-center gap-3 px-6 py-24 text-center text-gray-500">
          <div className="h-10 w-10 animate-spin rounded-full border-4 border-orange-200 border-t-[#FF6B00]" />
          <p className="text-sm font-medium">Carregando cardápio...</p>
        </div>
      )}

      {error && !menu && (
        <div className="mx-6 mt-10 rounded-2xl border border-red-200 bg-red-50 p-6 text-center sm:mx-10 lg:mx-14">
          <p className="font-bold text-red-700">Erro ao carregar cardápio</p>
          <p className="mt-1 text-sm text-red-600">{error}</p>
          <button
            type="button"
            onClick={() => loadCatalog()}
            className="mt-4 rounded-full bg-[#FF6B00] px-6 py-2.5 text-sm font-bold text-white"
          >
            Tentar novamente
          </button>
        </div>
      )}

      {activeCategory && (
        <AnimatePresence mode="wait">
          <motion.div
            key={activeCategory.slug}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
            className="w-full px-6 sm:px-10 lg:px-14"
          >
            {(activeCategory.combo || activeCategory.build) && (
              <div className={`mt-4 grid gap-5 ${hasHeroBoth ? "grid-cols-1 lg:grid-cols-2" : "grid-cols-1"}`}>
                {activeCategory.combo && (
                  <PromoCard
                    combo={activeCategory.combo}
                    onClick={() => handleAddCombo(activeCategory.combo)}
                  />
                )}
                {activeCategory.build && (
                  <BuildCard
                    data={activeCategory.build}
                    onClick={irParaPersonalizacao}
                  />
                )}
              </div>
            )}

            <h2 className="mt-8 text-xl font-extrabold text-gray-900 sm:text-2xl">
              {activeCategory.grid_title}
            </h2>
            <section className="mt-4 grid grid-cols-2 gap-5 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
              {activeCategory.products.map((product, i) => (
                <ProductCard
                  key={product.id}
                  product={product}
                  index={i}
                  onClick={handleAddProduct}
                />
              ))}
            </section>
          </motion.div>
        </AnimatePresence>
      )}

      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.95 }}
            className="fixed inset-x-0 bottom-24 z-50 mx-auto flex w-fit items-center gap-2 rounded-full bg-gray-900/95 px-6 py-3 text-sm font-semibold text-white shadow-lg"
          >
            <Check size={16} className="text-[#FFB800]" />
            {toast}
          </motion.div>
        )}
      </AnimatePresence>

      {totalItems > 0 && (
        <BottomBar
          items={totalItems}
          totalCents={totalCents}
          onOpen={() => navigate("/sacola")}
        />
      )}
    </main>
  );
}
