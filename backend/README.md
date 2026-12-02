# ToComFome Totem — Núcleo Python (`backend/`)

Concentra toda a inteligência do sistema em três pacotes Python:

1. **`app/`**: API REST em **FastAPI + SQLAlchemy 2.0 + SQLite** (catálogo, cálculos de preço/combo/desconto/taxa, upload seguro de imagens e máquina de estados dos pedidos).
2. **`manager/`**: Painel Administrativo Desktop em **Flet** (`gerenciador.py`).
3. **`totem_app/`**: Launcher do Totem Cliente em **pywebview** com servidor Uvicorn embarcado (`totem.py`).

## Comandos Rápidos

```powershell
# Popular banco inicial (idempotente)
.venv\Scripts\python -m app.seed

# Subir apenas a API para desenvolvimento com Vite (http://127.0.0.1:8000/docs)
.venv\Scripts\python -m uvicorn app.main:app --reload

# Rodar todos os testes (API, regras de preço, Gerenciador Flet e Launcher)
.venv\Scripts\python -m pytest
```

## Rotas Principais

| Método | Rota | Uso |
|---|---|---|
| GET | `/api/menu` | Abas, produtos disponíveis, combos, opções de pizza e roleta |
| GET | `/api/settings` | Textos e parâmetros públicos das telas |
| POST | `/api/cart/quote` | Calcula subtotal, desconto, taxa e total no servidor |
| POST | `/api/orders` | Registra pedido com senha (`#001`..`#999`) e snapshot de preços |
| GET | `/api/orders` | Lista pedidos (filtrável por `?status=pending`) |
| PATCH | `/api/orders/{id}/status` | Avança status (`pending → preparing → ready → delivered` ou `cancelled`) |
| CRUD | `/api/admin/{categories,products,combos,pizza-options,roulette-items}` | Gestão completa do catálogo (`X-Admin-Token`) |
| GET/PUT | `/api/admin/settings[/{key}]` | Textos configuráveis e regras financeiras (`X-Admin-Token`) |
| POST | `/api/admin/uploads` | Upload validado por magic bytes (`PNG/JPG/WEBP/GIF` até 5 MB) |

## Variáveis de Ambiente

| Variável | Padrão |
|---|---|
| `TOTEM_DATA_DIR` | `backend/data` (ou `data/` ao lado do `.exe` distribuído isoladamente) |
| `TOTEM_DATABASE_URL` | `sqlite:///<DATA_DIR>/totem.db` |
| `TOTEM_UPLOADS_DIR` | `<DATA_DIR>/uploads` |
| `TOTEM_FRONTEND_DIST` | `pizza-burger-totem/dist` (ou `frontend_dist` embutido no `.exe`) |
| `TOTEM_ADMIN_TOKEN` | `troque-este-token` |
| `TOTEM_API_URL` | `http://127.0.0.1:8000` (usada pelo Gerenciador para detectar o Totem aberto) |
| `TOTEM_WINDOWED` | `0` (`1` abre o Totem em janela em vez de tela cheia) |
