import { create } from "zustand";
import { createOrder, quoteCart, resolveMediaUrl } from "../utils/api";

/**
 * Store global do carrinho do totem.
 *
 * O frontend armazena apenas a intenção de compra (`payload` enviado ao backend)
 * e metadados visuais (`emoji`, `image`). Todos os preços unitários, descontos,
 * taxas e totais oficiais vêm do Python via `POST /api/cart/quote` e `POST /api/orders`.
 */

let quoteSeq = 0;

function mergeQuoteIntoItems(entries, quote) {
  const quotedLines = quote?.items ?? [];
  return entries.map((entry, idx) => {
    const q = quotedLines[idx];
    const unitCents = q ? q.unit_price_cents : entry.preview.unitPriceCents;
    const quantity = entry.payload.quantity;
    return {
      id: entry.key,
      key: entry.key,
      kind: entry.payload.kind,
      name: q ? q.name : entry.preview.name,
      description: q ? q.description : entry.preview.description,
      unitPriceCents: unitCents,
      totalCents: q ? q.total_cents : unitCents * quantity,
      price: unitCents / 100,
      quantity,
      emoji: entry.preview.emoji,
      image: resolveMediaUrl(entry.preview.imageUrl),
    };
  });
}

function buildFallbackState(entries) {
  const subtotalCents = entries.reduce(
    (acc, e) => acc + e.preview.unitPriceCents * e.payload.quantity,
    0
  );
  const totalItems = entries.reduce((acc, e) => acc + e.payload.quantity, 0);
  return {
    items: mergeQuoteIntoItems(entries, null),
    totalItems,
    subtotalCents,
    discountCents: 0,
    taxCents: 0,
    totalCents: subtotalCents,
    subtotal: subtotalCents / 100,
    total: subtotalCents / 100,
  };
}

const useCartStore = create((set, get) => ({
  entries: [],
  items: [],
  totalItems: 0,
  subtotalCents: 0,
  discountCents: 0,
  taxCents: 0,
  totalCents: 0,
  subtotal: 0,
  total: 0,
  quoting: false,
  quoteError: null,
  submitting: false,

  _applyEntries: (entries) => {
    if (entries.length === 0) {
      quoteSeq += 1;
      set({
        entries: [],
        items: [],
        totalItems: 0,
        subtotalCents: 0,
        discountCents: 0,
        taxCents: 0,
        totalCents: 0,
        subtotal: 0,
        total: 0,
        quoting: false,
        quoteError: null,
      });
      return;
    }

    set({
      entries,
      ...buildFallbackState(entries),
      quoting: true,
      quoteError: null,
    });

    const seq = ++quoteSeq;
    quoteCart(entries.map((e) => e.payload))
      .then((quote) => {
        if (seq !== quoteSeq) return;
        const currentEntries = get().entries;
        set({
          items: mergeQuoteIntoItems(currentEntries, quote),
          totalItems: quote.total_items,
          subtotalCents: quote.subtotal_cents,
          discountCents: quote.discount_cents,
          taxCents: quote.tax_cents,
          totalCents: quote.total_cents,
          subtotal: quote.subtotal_cents / 100,
          total: quote.total_cents / 100,
          quoting: false,
          quoteError: null,
        });
      })
      .catch((err) => {
        if (seq !== quoteSeq) return;
        set({
          quoting: false,
          quoteError: err?.message || "Erro ao calcular sacola.",
        });
      });
  },

  _upsertEntry: (key, payloadBase, preview, quantity = 1) => {
    const state = get();
    const existing = state.entries.find((e) => e.key === key);
    const nextEntries = existing
      ? state.entries.map((e) =>
          e.key === key
            ? {
                ...e,
                payload: {
                  ...e.payload,
                  quantity: Math.min(50, e.payload.quantity + quantity),
                },
              }
            : e
        )
      : [
          ...state.entries,
          {
            key,
            payload: { ...payloadBase, quantity: Math.min(50, quantity) },
            preview,
          },
        ];

    get()._applyEntries(nextEntries);
  },

  addProduct: (
    product,
    {
      quantity = 1,
      withCombo = false,
      comboExtraCents = 0,
      comboImageUrl = null,
      comboDescription = null,
    } = {}
  ) => {
    const key = `product:${product.id}:${withCombo ? "combo" : "single"}`;
    const unitPriceCents =
      (product.price_cents ?? 0) + (withCombo ? comboExtraCents : 0);
    get()._upsertEntry(
      key,
      {
        kind: "product",
        product_id: product.id,
        with_combo: Boolean(withCombo),
      },
      {
        name: withCombo ? `Combo ${product.name}` : product.name,
        description: withCombo
          ? comboDescription || "Hambúrguer + Batata frita + Refrigerante."
          : product.subtitle || product.description || "",
        unitPriceCents,
        emoji: product.emoji || "🍽️",
        imageUrl: withCombo
          ? comboImageUrl || product.image_url
          : product.image_url,
      },
      quantity
    );
  },

  addPizza: ({
    size,
    crust,
    flavors,
    quantity = 1,
    previewName = "Pizza Personalizada",
    previewDescription = "",
    previewUnitCents = 0,
  }) => {
    const fKey = `${flavors.tl}-${flavors.tr}-${flavors.bl}-${flavors.br}`;
    const key = `pizza:${size}:${crust}:${fKey}`;
    get()._upsertEntry(
      key,
      {
        kind: "pizza",
        size,
        crust,
        flavors,
      },
      {
        name: previewName,
        description: previewDescription,
        unitPriceCents: previewUnitCents,
        emoji: "🍕",
        imageUrl: null,
      },
      quantity
    );
  },

  addCombo: (combo, quantity = 1) => {
    const key = `combo:${combo.id}`;
    const name = [combo.title, combo.subtitle].filter(Boolean).join(" ");
    get()._upsertEntry(
      key,
      {
        kind: "combo",
        combo_id: combo.id,
      },
      {
        name,
        description: combo.badge || "Combo do Dia",
        unitPriceCents: combo.price_cents ?? 0,
        emoji: combo.emoji || "🍽️",
        imageUrl: combo.image_url || null,
      },
      quantity
    );
  },

  updateQuantity: (key, quantity) => {
    const current = get().entries;
    const next =
      quantity <= 0
        ? current.filter((e) => e.key !== key)
        : current.map((e) =>
            e.key === key
              ? { ...e, payload: { ...e.payload, quantity: Math.min(50, quantity) } }
              : e
          );
    get()._applyEntries(next);
  },

  removeItem: (key) => {
    get()._applyEntries(get().entries.filter((e) => e.key !== key));
  },

  clearCart: () => {
    get()._applyEntries([]);
  },

  checkout: async ({ customerName = "", paymentMethod = "pix" } = {}) => {
    const entries = get().entries;
    if (entries.length === 0) {
      throw new Error("Sua sacola está vazia.");
    }
    set({ submitting: true, quoteError: null });
    try {
      const order = await createOrder({
        items: entries.map((e) => e.payload),
        customerName: customerName?.trim() || null,
        paymentMethod,
      });
      get().clearCart();
      set({ submitting: false });
      return order;
    } catch (err) {
      set({
        submitting: false,
        quoteError: err?.message || "Não foi possível finalizar o pedido.",
      });
      throw err;
    }
  },
}));

export default useCartStore;
