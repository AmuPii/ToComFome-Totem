import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useNavigate } from "react-router-dom";

import useCartStore from "../../store/useCartStore";
import { formatCents } from "../../utils/api";

/* ---------- Ícones ---------- */
const Icon = ({ children, className = "h-6 w-6" }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
    className={className}
    aria-hidden="true"
  >
    {children}
  </svg>
);

const ArrowLeft = (p) => (
  <Icon {...p}>
    <path d="M19 12H5M12 19l-7-7 7-7" />
  </Icon>
);
const ArrowRight = (p) => (
  <Icon {...p}>
    <path d="M5 12h14M12 5l7 7-7 7" />
  </Icon>
);
const Trash = (p) => (
  <Icon {...p}>
    <path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6M10 11v6M14 11v6" />
  </Icon>
);
const Plus = (p) => (
  <Icon {...p}>
    <path d="M12 5v14M5 12h14" />
  </Icon>
);
const Minus = (p) => (
  <Icon {...p}>
    <path d="M5 12h14" />
  </Icon>
);
const Card = (p) => (
  <Icon {...p}>
    <rect x="2" y="5" width="20" height="14" rx="2" />
    <path d="M2 10h20M6 15h4" />
  </Icon>
);

const PAYMENT_METHODS = [
  { id: "pix", label: "PIX", hint: "QR Code na tela" },
  { id: "credito", label: "Crédito", hint: "Aproxime ou insira" },
  { id: "debito", label: "Débito", hint: "Aproxime ou insira" },
  { id: "dinheiro", label: "Balcão", hint: "Pague no caixa" },
];

/* ---------- Componentes reutilizáveis ---------- */
function IconButton({ onClick, label, className = "", children }) {
  return (
    <motion.button
      type="button"
      whileTap={{ scale: 0.9 }}
      onClick={onClick}
      aria-label={label}
      className={`flex h-12 w-12 items-center justify-center rounded-xl text-gray-600 transition-colors hover:text-gray-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF6B00] ${className}`}
    >
      {children}
    </motion.button>
  );
}

function QuantityControl({ value, onDecrease, onIncrease }) {
  return (
    <div className="flex items-center rounded-full border border-gray-200 bg-gray-100 p-1">
      <IconButton
        label="Diminuir quantidade"
        onClick={onDecrease}
        className="!h-11 !w-11 !rounded-full"
      >
        <Minus className="h-5 w-5" />
      </IconButton>
      <span className="w-8 text-center text-lg font-medium text-gray-900 tabular-nums">
        {value}
      </span>
      <IconButton
        label="Aumentar quantidade"
        onClick={onIncrease}
        className="!h-11 !w-11 !rounded-full"
      >
        <Plus className="h-5 w-5" />
      </IconButton>
    </div>
  );
}

function CartItem({ item, onChangeQty, onRemove }) {
  return (
    <motion.li
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, x: -80, transition: { duration: 0.2 } }}
      transition={{ type: "spring", stiffness: 380, damping: 32 }}
      className="flex gap-4 rounded-2xl border border-gray-200 bg-white p-4 shadow-sm"
    >
      {item.image ? (
        <img
          src={item.image}
          alt={item.name}
          className="h-28 w-28 shrink-0 rounded-xl object-cover"
        />
      ) : (
        <div
          aria-hidden="true"
          className="flex h-28 w-28 shrink-0 items-center justify-center rounded-xl bg-orange-50 text-5xl"
        >
          {item.emoji ?? "🍽️"}
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col justify-between">
        <div>
          <h3 className="truncate text-lg font-bold text-gray-900">
            {item.name}
          </h3>
          {item.description && (
            <p className="line-clamp-2 text-sm text-gray-500">{item.description}</p>
          )}
        </div>

        <div className="flex items-end justify-between gap-2">
          <div>
            <span className="text-lg font-bold text-[#E65100]">
              {formatCents(item.totalCents)}
            </span>
            {item.quantity > 1 && (
              <span className="block text-xs text-gray-400">
                {formatCents(item.unitPriceCents)} cada
              </span>
            )}
          </div>
          <div className="flex items-center gap-1">
            <QuantityControl
              value={item.quantity}
              onDecrease={() => onChangeQty(item.id, -1)}
              onIncrease={() => onChangeQty(item.id, 1)}
            />
            <IconButton
              label={`Remover ${item.name}`}
              onClick={() => onRemove(item.id)}
              className="hover:!text-red-500"
            >
              <Trash className="h-5 w-5" />
            </IconButton>
          </div>
        </div>
      </div>
    </motion.li>
  );
}

function SummaryRow({ label, value, className = "" }) {
  return (
    <div className={`flex items-center justify-between text-base ${className}`}>
      <span>{label}</span>
      <span className="tabular-nums">{value}</span>
    </div>
  );
}

/* ---------- Comprovante de Pedido Confirmado ---------- */
function OrderReceipt({ order, onNewOrder }) {
  useEffect(() => {
    const t = setTimeout(onNewOrder, 14000);
    return () => clearTimeout(t);
  }, [onNewOrder]);

  const senha = String(order.number).padStart(3, "0");

  return (
    <div className="flex min-h-screen w-full flex-col items-center justify-center bg-[#FFF8F0] px-6 py-10 font-sans text-gray-900">
      <motion.div
        initial={{ scale: 0.85, opacity: 0, y: 20 }}
        animate={{ scale: 1, opacity: 1, y: 0 }}
        transition={{ type: "spring", stiffness: 260, damping: 22 }}
        className="w-full max-w-lg rounded-3xl border border-orange-200 bg-white p-8 text-center shadow-xl"
      >
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-emerald-100 text-4xl text-emerald-600">
          ✓
        </div>

        <p className="mt-4 text-sm font-bold uppercase tracking-widest text-[#E65100]">
          Pedido enviado para a cozinha!
        </p>
        <h1 className="mt-1 text-2xl font-extrabold text-gray-900">
          Retire sua senha
        </h1>

        <div className="my-6 rounded-2xl border-2 border-dashed border-[#FF6B00] bg-orange-50 py-5">
          <span className="block text-xs font-bold uppercase tracking-widest text-gray-500">
            SENHA DO PEDIDO
          </span>
          <span className="mt-1 block text-6xl font-black tracking-wider text-[#E65100] tabular-nums">
            #{senha}
          </span>
          {order.customer_name && (
            <span className="mt-2 block text-base font-semibold text-gray-700">
              Cliente: {order.customer_name}
            </span>
          )}
        </div>

        <ul className="max-h-48 space-y-2 overflow-y-auto border-t border-gray-100 pt-4 text-left text-sm">
          {order.items.map((it) => (
            <li key={it.id} className="flex justify-between gap-2 text-gray-700">
              <span className="truncate">
                <strong>{it.quantity}x</strong> {it.name}
              </span>
              <span className="shrink-0 font-semibold tabular-nums">
                {formatCents(it.total_cents)}
              </span>
            </li>
          ))}
        </ul>

        <div className="mt-4 flex items-center justify-between border-t border-gray-200 pt-4 text-lg font-extrabold">
          <span>Total Pago</span>
          <span className="text-[#E65100]">{formatCents(order.total_cents)}</span>
        </div>

        <motion.button
          type="button"
          whileTap={{ scale: 0.96 }}
          onClick={onNewOrder}
          className="mt-7 h-16 w-full rounded-full bg-[#FFB800] text-lg font-extrabold text-gray-900 shadow-lg shadow-amber-300/50"
        >
          Fazer Novo Pedido
        </motion.button>
      </motion.div>
    </div>
  );
}

/* ---------- Tela ---------- */
export default function SacolaLight({ onBack, onContinue, onCheckout }) {
  const navigate = useNavigate();
  const {
    items,
    subtotalCents,
    discountCents,
    taxCents,
    totalCents,
    quoting,
    quoteError,
    submitting,
    updateQuantity,
    removeItem,
    clearCart,
    checkout,
  } = useCartStore();

  const [checkoutModalOpen, setCheckoutModalOpen] = useState(false);
  const [customerName, setCustomerName] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("pix");
  const [confirmedOrder, setConfirmedOrder] = useState(null);

  const voltar = onBack ?? (() => navigate(-1));
  const continuar = onContinue ?? (() => navigate("/principal"));

  const changeQty = (id, delta) => {
    const item = items.find((cartItem) => cartItem.id === id);
    if (item) {
      const next = item.quantity + delta;
      if (next <= 0) removeItem(id);
      else updateQuantity(id, next);
    }
  };

  const handleOpenCheckout = () => {
    if (onCheckout) {
      onCheckout();
      return;
    }
    setCheckoutModalOpen(true);
  };

  const handleConfirmOrder = async (e) => {
    e.preventDefault();
    try {
      const created = await checkout({ customerName, paymentMethod });
      setCheckoutModalOpen(false);
      setConfirmedOrder(created);
    } catch {
      // erro fica visível em `quoteError`
    }
  };

  if (confirmedOrder) {
    return (
      <OrderReceipt
        order={confirmedOrder}
        onNewOrder={() => navigate("/", { replace: true })}
      />
    );
  }

  return (
    <div className="flex min-h-screen w-full flex-col bg-[#F7F7F8] font-sans text-gray-900 select-none">
      {/* Header em largura total */}
      <header className="flex w-full items-center justify-between border-b border-gray-200/80 bg-white px-6 py-4 sm:px-10 lg:px-14">
        <div className="flex items-center gap-3">
          <IconButton label="Voltar" onClick={voltar} className="border border-gray-200 bg-white">
            <ArrowLeft />
          </IconButton>
          <h1 className="text-xl font-extrabold tracking-widest">SACOLA</h1>
        </div>
        {items.length > 0 && (
          <IconButton
            label="Esvaziar sacola"
            onClick={clearCart}
            className="hover:!text-red-500"
          >
            <Trash />
          </IconButton>
        )}
      </header>

      {quoteError && (
        <div className="mx-6 mt-4 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700 sm:mx-10 lg:mx-14">
          {quoteError}
        </div>
      )}

      {/* Conteúdo responsivo em tela cheia */}
      <div className="grid flex-1 grid-cols-1 gap-8 px-6 py-6 sm:px-10 lg:grid-cols-12 lg:px-14">
        {/* Lista de itens */}
        <main className="lg:col-span-7">
          {items.length === 0 ? (
            <div className="flex min-h-[45vh] flex-col items-center justify-center gap-2 rounded-3xl border border-dashed border-gray-300 bg-white p-8 text-center text-gray-500">
              <p className="text-xl font-bold text-gray-900">
                Sua sacola está vazia
              </p>
              <p>Adicione itens para continuar.</p>
            </div>
          ) : (
            <ul className="flex flex-col gap-3.5">
              <AnimatePresence initial={false}>
                {items.map((item) => (
                  <CartItem
                    key={item.id}
                    item={item}
                    onChangeQty={changeQty}
                    onRemove={removeItem}
                  />
                ))}
              </AnimatePresence>
            </ul>
          )}
        </main>

        {/* Resumo + ações */}
        <aside className="lg:col-span-5">
          <div className="sticky top-6 rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-extrabold text-gray-900">Resumo do Pedido</h2>
            <div className="flex flex-col gap-2.5">
              <SummaryRow
                label="Subtotal"
                value={formatCents(subtotalCents)}
                className="text-gray-500"
              />
              {discountCents > 0 && (
                <SummaryRow
                  label="Desconto"
                  value={`- ${formatCents(discountCents)}`}
                  className="text-emerald-600"
                />
              )}
              {taxCents > 0 && (
                <SummaryRow
                  label="Taxa de serviço"
                  value={`+ ${formatCents(taxCents)}`}
                  className="text-gray-500"
                />
              )}
            </div>

            <div className="my-5 h-px bg-gray-200" />

            <div className="flex items-center justify-between">
              <span className="text-2xl font-bold">Total</span>
              <motion.span
                key={totalCents}
                initial={{ scale: 1.08 }}
                animate={{ scale: 1 }}
                className="text-3xl font-extrabold text-[#E65100] tabular-nums"
              >
                {quoting ? "..." : formatCents(totalCents)}
              </motion.span>
            </div>

            <div className="mt-6 flex flex-col gap-3 sm:flex-row lg:flex-col xl:flex-row">
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={continuar}
                className="flex h-16 items-center justify-center gap-2 rounded-full border-2 border-gray-200 bg-white px-6 text-base font-semibold text-gray-700 transition-colors active:bg-gray-100"
              >
                <ArrowLeft className="h-5 w-5" />
                Continuar Comprando
              </motion.button>

              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={handleOpenCheckout}
                disabled={items.length === 0 || quoting || submitting}
                className="flex h-16 flex-1 items-center justify-center gap-3 rounded-full bg-[#FFB800] px-6 text-lg font-extrabold text-[#121212] shadow-[0_8px_24px_rgba(255,184,0,0.4)] transition-opacity disabled:opacity-40"
              >
                <Card />
                Finalizar Pedido
                <ArrowRight />
              </motion.button>
            </div>
          </div>
        </aside>
      </div>

      {/* Modal de Pagamento / Identificação (Nome Obrigatório) */}
      <AnimatePresence>
        {checkoutModalOpen && (
          <div className="fixed inset-0 z-50 flex items-end justify-center sm:items-center sm:p-6">
            <motion.div
              className="absolute inset-0 bg-black/45"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => !submitting && setCheckoutModalOpen(false)}
            />
            <motion.form
              onSubmit={handleConfirmOrder}
              initial={{ y: 60, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              exit={{ y: 60, opacity: 0 }}
              transition={{ type: "spring", stiffness: 300, damping: 30 }}
              className="relative z-10 w-full max-w-lg rounded-t-3xl bg-white p-6 pb-8 shadow-2xl sm:rounded-3xl"
            >
              <div className="mx-auto mb-4 h-1.5 w-12 rounded-full bg-gray-300 sm:hidden" />
              <h2 className="text-xl font-extrabold text-gray-900">
                Confirmar Pedido
              </h2>
              <p className="mt-1 text-sm text-gray-500">
                Escolha a forma de pagamento para enviar à cozinha.
              </p>

              <label className="mt-4 block">
                <span className="text-xs font-bold uppercase tracking-wider text-gray-600">
                  Seu nome para chamada (opcional)
                </span>
                <input
                  type="text"
                  maxLength={80}
                  value={customerName}
                  onChange={(e) => setCustomerName(e.target.value)}
                  placeholder="Ex.: Maria"
                  className="mt-1.5 h-14 w-full rounded-2xl border-2 border-gray-300 px-4 text-base font-medium text-gray-900 outline-none transition-colors focus:border-[#FF6B00]"
                />
              </label>

              <div className="mt-4">
                <span className="text-xs font-bold uppercase tracking-wider text-gray-700">
                  Forma de pagamento
                </span>
                <div className="mt-2 grid grid-cols-2 gap-2.5">
                  {PAYMENT_METHODS.map((pm) => {
                    const active = paymentMethod === pm.id;
                    return (
                      <button
                        key={pm.id}
                        type="button"
                        onClick={() => setPaymentMethod(pm.id)}
                        className={`flex flex-col rounded-2xl border-2 p-3.5 text-left transition-colors ${
                          active
                            ? "border-[#FF6B00] bg-orange-50"
                            : "border-gray-200 bg-white"
                        }`}
                      >
                        <span className={`text-base font-bold ${active ? "text-[#E65100]" : "text-gray-900"}`}>
                          {pm.label}
                        </span>
                        <span className="text-xs text-gray-500">{pm.hint}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="mt-6 flex gap-3">
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => setCheckoutModalOpen(false)}
                  className="h-14 rounded-full border-2 border-gray-200 px-6 font-semibold text-gray-700"
                >
                  Voltar
                </button>
                <motion.button
                  type="submit"
                  whileTap={{ scale: 0.97 }}
                  disabled={submitting}
                  className="h-14 flex-1 rounded-full bg-gradient-to-r from-[#E65100] to-[#FF6B00] text-lg font-extrabold text-white shadow-lg shadow-orange-500/30 transition-opacity disabled:opacity-50"
                >
                  {submitting
                    ? "Enviando..."
                    : `Confirmar · ${formatCents(totalCents)}`}
                </motion.button>
              </div>
            </motion.form>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
