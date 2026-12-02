# ToComFome Totem 🍕🍔

Sistema completo de **totem de autoatendimento** e **gestão administrativa desktop**, com **toda a inteligência de negócio, persistência, cálculo de preços e execução centralizados em Python** e interface touch animada em **React 18 + Tailwind CSS + Framer Motion**.

---

## Arquitetura do Projeto

```text
ToComFome Totem/
├── backend/                     # Núcleo em Python
│   ├── app/                     # API FastAPI + SQLAlchemy 2.0 + SQLite
│   │   ├── models.py            # Tabelas (categories, products, combos, pizza_options, roulette_items, app_settings, orders, order_items)
│   │   ├── schemas.py           # Validação de contratos com Pydantic v2
│   │   ├── seed.py              # Carga inicial idempotente do cardápio e configurações
│   │   ├── services/            # Regras puras e serviços (preços, combos, descontos, pedidos, cardápio)
│   │   └── routers/             # Rotas públicas do totem (/api/*) e rotas administrativas (/api/admin/*)
│   ├── manager/                 # Aplicativo Desktop Gerenciador em Flet
│   │   ├── client.py            # Cliente híbrido (HTTP ao vivo ou banco SQLite local quando o Totem está fechado)
│   │   ├── ui.py                # Janela principal com NavigationRail
│   │   └── views_*.py           # Telas: Pedidos, Produtos, Abas/Combos, Pizza, Roleta e Textos/Preços
│   ├── totem_app/               # Launcher do Totem Cliente (FastAPI embarcado + pywebview)
│   └── tests/                   # Suíte automatizada com pytest
├── pizza-burger-totem/          # Frontend touch (React 18 + Vite + Tailwind + Framer Motion + Zustand)
├── totem.py                     # Ponto de entrada do Totem (tela cheia ou --windowed)
├── gerenciador.py               # Ponto de entrada do Painel Gerenciador (Flet)
└── build_executaveis.py         # Gera dist/GerenciadorTotem.exe e dist/ToComFomeTotem.exe
```

---

## Como Executar (Modo Desenvolvimento / Portfólio)

### 1. Preparar o ambiente Python
```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m app.seed
cd ..
```

### 2. Compilar o Frontend React (caso altere o código em `pizza-burger-totem/`)
```powershell
npm --prefix pizza-burger-totem install
npm --prefix pizza-burger-totem run build
```

### 3. Abrir o Totem Cliente (`pywebview`)
```powershell
# Em tela cheia (modo totem real):
backend\.venv\Scripts\python totem.py

# Em janela vertical 520x920 (ideal para testar lado a lado com o Gerenciador):
backend\.venv\Scripts\python totem.py --windowed
```

### 4. Abrir o Painel Gerenciador (`Flet`)
```powershell
backend\.venv\Scripts\python gerenciador.py
```
O Gerenciador detecta automaticamente se o Totem está aberto em `127.0.0.1:8000` (operando via HTTP em tempo real) ou, caso o Totem esteja fechado, conecta-se diretamente ao mesmo banco `backend/data/totem.db` e pasta `backend/data/uploads/`.

Nele você pode editar **sem mexer em código**:
- **Pedidos**: fila da cozinha em tempo real (`Pendente → Em preparo → Pronto → Entregue` ou `Cancelado`).
- **Produtos**: nome, subtítulo, descrição, preço em `R$`, foto (upload direto do computador), categoria e chave liga/desliga de disponibilidade.
- **Abas & Combos do Dia**: abas do cardápio, card *"Monte sua..."* e banners *"COMBO DO DIA"*.
- **Pizza**: tamanhos (preço base e nº de fatias), bordas (adicional e cores do anel SVG) e sabores.
- **Roleta da Sorte**: fatias ativas vinculadas aos produtos do catálogo.
- **Textos & Preços**: nome da marca, slogan, textos da tela de descanso/roleta/upsell, desconto fixo da sacola, taxa percentual, valor adicional do combo de hambúrguer e tempo de inatividade.

---

## Executáveis Windows (`.exe`)

Para gerar ou atualizar os dois executáveis independentes em `dist/`:

```powershell
backend\.venv\Scripts\python build_executaveis.py
```

Arquivos gerados:
- `dist/GerenciadorTotem.exe` — Painel Administrativo Desktop em Flet.
- `dist/ToComFomeTotem.exe` — Totem Cliente com FastAPI + build do React embarcados (`--windowed` também funciona via linha de comando).

---

## Testes Automatizados

```powershell
cd backend
.venv\Scripts\python -m pytest
```
