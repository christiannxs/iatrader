# iATrader – Automação de Trading (Backend Centralizado)

Plataforma web de automação de trading que opera **24h no servidor**, mesmo com o usuário offline. Desenvolvida conforme o escopo do documento técnico (Arquitetura de Sistema de Automação de Trading com Backend Centralizado).

## Funcionalidades

- **Login no sistema próprio** – Autenticação JWT na plataforma
- **Conexão com múltiplas corretoras** – Polarium, Broker10, Vorna, Quotex, Binomo, Stockity (simuladas)
- **Execução automática de ordens** – Backend executa na corretora, sem depender do navegador
- **Motor de estratégia** – IA e modelo probabilístico (sinais CALL/PUT)
- **WebSocket** – Velas e sinais em tempo real para o frontend
- **Cache de velas** – Redis (opcional)

## Arquitetura

```
Usuário (Browser) → Frontend (React) → Backend (FastAPI) → Corretora
                                        ↓
                                   Redis (velas)
                                   PostgreSQL (usuários, conexões, ordens)
                                   Strategy Engine + Execution Engine
```

## Pré-requisitos

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+ (ou use Docker)
- Redis (opcional; o app funciona sem Redis, sem cache de velas)

## Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Crie o banco e configure o `.env`:

```bash
cp .env.example .env
# Edite .env: DATABASE_URL, SECRET_KEY, REDIS_URL (opcional)
```

Crie o banco PostgreSQL (ex.: `createdb iatrader`) e ajuste `DATABASE_URL` no `.env`.

Subir o servidor:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API: http://127.0.0.1:8000/docs

## Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Acesse: http://localhost:5173  
O proxy do Vite encaminha `/api` e WebSocket para o backend na porta 8000.

## Docker (PostgreSQL + Redis)

```bash
docker compose up -d
```

Isso sobe PostgreSQL (5432) e Redis (6379). Crie o banco:

```bash
docker compose exec postgres psql -U postgres -c "CREATE DATABASE iatrader;"
```

Use no `.env` do backend:

- `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/iatrader`
- `REDIS_URL=redis://localhost:6379/0`

## Endpoints principais

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | /api/auth/register | Cadastro |
| POST | /api/auth/login | Login (retorna JWT) |
| GET | /api/auth/me | Usuário atual (Bearer) |
| GET | /api/brokers/ | Listar corretoras disponíveis |
| POST | /api/brokers/connect | Conectar corretora (broker_slug, username, password) |
| GET | /api/brokers/connections | Minhas conexões |
| GET | /api/orders/ | Listar ordens |
| POST | /api/orders/ | Criar e executar ordem |
| GET | /api/candles/?broker_slug=... | Velas (cache Redis) |
| WS | /api/ws?token=JWT | WebSocket (velas/sinais) |

## Estrutura do projeto

```
iatrader/
├── backend/
│   ├── app/
│   │   ├── api/          # auth, brokers, orders, candles, websocket
│   │   ├── core/          # security, deps
│   │   ├── models/        # User, BrokerConnection, Order
│   │   ├── schemas/
│   │   ├── services/      # broker_manager, candle_service, brokers/
│   │   ├── strategy_engine/  # signal_manager, execution_manager
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── redis_client.py
│   │   └── websocket_manager.py
│   └── requirements.txt
├── frontend/              # React + Vite + TypeScript
│   └── src/
│       ├── api/           # client (fetch + tipos)
│       ├── context/       # AuthContext
│       └── pages/          # Login, Register, Dashboard, Brokers, Orders
├── docker-compose.yml
└── README.md
```

## Modo simulação

As corretoras estão em **modo simulado**: qualquer usuário/senha conecta e gera saldo e ordens fictícios. Para integrar corretoras reais, implemente adapters em `backend/app/services/brokers/` (ex.: `polarium.py`, `quotex.py`) seguindo a interface `BaseBrokerAdapter`.

## Licença

Uso interno / projeto conforme escopo fornecido.
