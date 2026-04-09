# StockApp B3

Aplicação web para acompanhamento de ações da B3, stocks americanos e criptomoedas com cotações em tempo real.

## Funcionalidades

- **Watchlist personalizada** por mercado (Ações BR, Stocks USA, Criptos)
- **Cotações em tempo real** via WebSocket (atualização a cada 60s)
- **Gráficos candlestick** interativos com seletor de período (1D, 1S, 1M, 6M, 1A)
- **Widget de câmbio** (USD/BRL, EUR/BRL, GBP/BRL, EUR/USD, GBP/USD, JPY/BRL, BTC/BRL)
- **Busca de ativos** com autocomplete (65+ ativos pré-cadastrados)
- **Autenticação** com login, registro e logout

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Django 5 + Django Channels 4 |
| Servidor ASGI | Daphne |
| Frontend dinâmico | HTMX + TailwindCSS |
| Gráficos | TradingView Lightweight Charts v4 |
| Dados | yfinance (B3, NYSE/NASDAQ, Forex, Crypto) |
| Tarefas agendadas | Celery + Redis |
| Banco de dados | PostgreSQL |

## Pré-requisitos

- Python 3.11+
- Docker Desktop (para PostgreSQL e Redis)

## Instalação

```bash
# 1. Clonar o repositório
git clone https://github.com/seu-usuario/stockapp.git
cd stockapp

# 2. Criar e ativar ambiente virtual
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Linux/Mac

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
copy .env.example .env      # Windows
cp .env.example .env        # Linux/Mac
# Edite o .env com suas configurações

# 5. Subir PostgreSQL via Docker
docker-compose up -d

# 6. Aplicar migrações
python manage.py migrate

# 7. Popular banco de dados
python manage.py seed_stocks

# 8. Criar superusuário (opcional)
python manage.py createsuperuser
```

## Executando

Abra **4 terminais** na raiz do projeto:

```bash
# Terminal 1 — Servidor ASGI
venv\Scripts\daphne -b 127.0.0.1 -p 8000 config.asgi:application

# Terminal 2 — Celery Worker (--pool=solo obrigatório no Windows)
venv\Scripts\celery -A tasks worker --loglevel=info --pool=solo

# Terminal 3 — Celery Beat (agendador)
venv\Scripts\celery -A tasks beat --loglevel=info

# Terminal 4 — Docker (se ainda não estiver rodando)
docker-compose up
```

Acesse: **http://localhost:8000**

## Variáveis de Ambiente

| Variável | Descrição | Padrão |
|---|---|---|
| `SECRET_KEY` | Chave secreta Django | — |
| `DEBUG` | Modo debug | `True` |
| `DB_NAME` | Nome do banco | `stockapp` |
| `DB_USER` | Usuário do banco | `stockapp` |
| `DB_PASSWORD` | Senha do banco | — |
| `DB_HOST` | Host do banco | `localhost` |
| `DB_PORT` | Porta do banco | `5432` |
| `REDIS_URL` | URL do Redis | `redis://localhost:6379/0` |

## Notas

- Dados via yfinance têm ~15min de delay fora do horário de mercado
- Símbolos B3 usam sufixo `.SA` internamente (PETR4 → PETR4.SA)
- Crypto: 24/7 — cotações atualizadas independente do horário
- BTC/BRL calculado como `BTC-USD × USD/BRL`
