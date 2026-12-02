/**
 * Cliente HTTP do Totem — toda a inteligência de dados, preços e pedidos
 * vem do backend Python (FastAPI).
 */

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

export function resolveMediaUrl(url) {
  if (!url) return null;
  if (/^(https?:|data:|blob:)/i.test(url)) return url;
  return `${API_BASE}${url.startsWith("/") ? "" : "/"}${url}`;
}

export function formatCents(cents) {
  const value = (Number(cents) || 0) / 100;
  return value.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `Erro HTTP ${response.status}`;
    try {
      const data = await response.json();
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (Array.isArray(data?.detail)) {
        detail = data.detail.map((e) => e.msg).join("; ");
      }
    } catch {
      // mantém mensagem padrão
    }
    throw new Error(detail);
  }

  return response.json();
}

export function fetchMenu() {
  return request("/api/menu");
}

export function fetchSettings() {
  return request("/api/settings");
}

export function quoteCart(items) {
  return request("/api/cart/quote", {
    method: "POST",
    body: JSON.stringify({ items }),
  });
}

export function createOrder({ items, customerName, paymentMethod }) {
  return request("/api/orders", {
    method: "POST",
    body: JSON.stringify({
      items,
      customer_name: customerName?.trim() || null,
      payment_method: paymentMethod || null,
    }),
  });
}
