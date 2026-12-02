import { create } from "zustand";
import { fetchMenu, fetchSettings } from "../utils/api";

const DEFAULT_SETTINGS = {
  "brand.first_name": "PIZZA",
  "brand.second_name": "BURGER",
  "brand.tagline": "Duas paixões, um só lugar",
  "rest.headline": "Escolha seus sabores favoritos e monte seu pedido do seu jeito.",
  "rest.cta_label": "Toque para pedir",
  "rest.categories": ["Pizzas", "Hambúrgueres", "Combos"],
  "start.title": "LANCHES",
  "start.options": [
    { id: "pizzas", label: "PIZZAS", emoji: "🍕", gradient: "linear-gradient(135deg, #FFF1DC 0%, #FFFFFF 70%)" },
    { id: "hamburgueres", label: "HAMBÚRGUERES", emoji: "🍔", gradient: "linear-gradient(135deg, #FFE4E4 0%, #FFFFFF 70%)" },
    { id: "extras", label: "EXTRAS", emoji: "🍟", gradient: "linear-gradient(135deg, #FFF6D6 0%, #FFFFFF 70%)" },
    { id: "nao-sei", label: "NÃO SEI O QUE PEDIR", emoji: "🎰", gradient: "linear-gradient(135deg, #EDE4FF 0%, #FFFFFF 70%)" },
  ],
  "roulette.eyebrow": "Pizza & Burger",
  "roulette.title": "Roleta da Sorte",
  "roulette.subtitle": "Gire e descubra o seu lanche!",
  "burger_combo.upsell_title": "Que tal um combo?",
  "burger_combo.upsell_subtitle": "Batata + Bebida por apenas",
  "burger_combo.description": "Hambúrguer + Batata frita + Refrigerante.",
  "pricing.burger_combo_cents": 1290,
  "pricing.discount_cents": 690,
  "pricing.tax_rate": 0,
  "totem.idle_timeout_seconds": 90,
};

const useCatalogStore = create((set, get) => ({
  menu: null,
  settings: DEFAULT_SETTINGS,
  loading: false,
  error: null,
  loaded: false,

  loadCatalog: async ({ silent = false } = {}) => {
    if (!silent) {
      set({ loading: true, error: null });
    }
    try {
      const [menu, remoteSettings] = await Promise.all([
        fetchMenu(),
        fetchSettings(),
      ]);
      set({
        menu,
        settings: { ...DEFAULT_SETTINGS, ...remoteSettings },
        loading: false,
        error: null,
        loaded: true,
      });
    } catch (err) {
      set({
        loading: false,
        error: err?.message || "Não foi possível carregar o cardápio.",
      });
    }
  },

  findProductById: (productId) => {
    const categories = get().menu?.categories ?? [];
    for (const cat of categories) {
      const found = cat.products.find((p) => p.id === productId);
      if (found) return { product: found, category: cat };
    }
    return null;
  },
}));

export default useCatalogStore;
