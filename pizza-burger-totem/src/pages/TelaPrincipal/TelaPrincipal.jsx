import { useNavigate, useSearchParams } from "react-router-dom";

import { MENU_ITEMS } from "../RoletaDeComida/RoletaTotem";
import useCartStore from "../../store/useCartStore";
import BottomBar from "./BottomBar";
import Header from "./Header";
import ProductCard from "./ProductCard";
import Tabs from "./Tabs";

const TABS = ["Pizzas", "Hambúrgueres"];
const CATEGORIAS = {
  pizzas: "Pizzas",
  hamburgueres: "Hambúrgueres",
};

const formatarPreco = (valor) =>
  valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

export default function TelaPrincipal() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeCategory = CATEGORIAS[searchParams.get("categoria")] ?? "Pizzas";
  const { total, totalItems, addItem } = useCartStore();
  const produtos = MENU_ITEMS.filter((item) =>
    activeCategory === "Pizzas" ? item.type === "pizza" : item.type === "burger"
  );

  function selecionarAba(tab) {
    setSearchParams({
      categoria: tab === "Pizzas" ? "pizzas" : "hamburgueres",
    });
  }

  function adicionarProduto(id) {
    const produto = produtos.find((item) => item.id === id);
    if (!produto) return;

    addItem({
      id: produto.id,
      name: produto.name,
      price: produto.price,
      category: produto.type,
      emoji: produto.emoji,
    });
  }

  return (
    <main className="mx-auto min-h-screen w-full max-w-md bg-gray-50 pb-28">
      <Header
        cartCount={totalItems}
        onCartClick={() => navigate("/sacola")}
      />

      <div className="px-5 pt-5">
        <h2 className="text-2xl font-extrabold text-gray-900">
          {activeCategory}
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          Escolha seu favorito para adicionar ao pedido.
        </p>
      </div>

      <Tabs tabs={TABS} active={activeCategory} onChange={selecionarAba} />

      <section
        aria-label={`Cardápio de ${activeCategory.toLowerCase()}`}
        className="grid grid-cols-2 gap-3 px-5 pb-6"
      >
        {produtos.map((produto, index) => (
          <ProductCard
            key={produto.id}
            index={index}
            item={{
              id: produto.id,
              title: produto.name,
              subtitle:
                produto.type === "pizza" ? "Pizza da casa" : "Hambúrguer da casa",
              price: formatarPreco(produto.price),
              emoji: produto.emoji,
              glow:
                produto.type === "pizza"
                  ? "from-orange-100"
                  : "from-amber-100",
            }}
            onClick={adicionarProduto}
          />
        ))}
      </section>

      {totalItems > 0 && (
        <BottomBar
          items={totalItems}
          total={total}
          onOpen={() => navigate("/sacola")}
        />
      )}
    </main>
  );
}
