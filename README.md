# Baby Factory

Local-first MVP for **inventory**, **production batches**, **sales**, and **historical analytics**. Stack: **FastAPI** + **SQLAlchemy** + **SQLite**, static **HTML/CSS/JS** UI (no Node build).

## Architecture (scalability)

| Layer | Role |
|--------|------|
| `backend/app/api/` | HTTP routers only — thin controllers |
| `backend/app/services/` | Business rules (stock movements, batches, sales) |
| `backend/app/models/` | SQLAlchemy models — normalized OLTP schema |
| `frontend/` | Static SPA; Chart.js (CDN) for analytics |

**Why this scales:** Services map cleanly to future microservices; timestamps on batches, sales, and inventory movements support time-series analytics and later warehousing; swapping `DATABASE_URL` moves from SQLite to PostgreSQL without redesigning entities.

## Data model (summary)

- **products** — SKU, name, unit, `created_at` / `updated_at`
- **inventory_balances** — current quantity per product (fast read)
- **inventory_movements** — every stock change (`quantity_delta`, `movement_type`, `created_at`) for audit and “inventory change over time” charts
- **production_batches** — `quantity_produced`, `completed_at`, optional `batch_code`
- **sales** — `quantity`, `unit_price`, `total_revenue`, `sold_at`

## Run locally

### 1. Python environment

```bash
cd /home/jrl/baby-factory
python3 -m venv venv
source venv/bin/activate   
pip install -r backend/requirements.txt
```

### 2. Initialize database (optional)

Tables are also created on API startup. To initialize only:

```bash
python backend/scripts/init_db.py
```

SQLite file: `backend/data/baby_factory.db`.

### 3. Start the server

From the **backend** directory so imports resolve:

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 4. Open the app

- **UI:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **API docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

## API highlights

| Area | Endpoints |
|------|-----------|
| Products | `GET/POST /api/products`, `PATCH /api/products/{id}` |
| Inventory | `GET /api/inventory/balances`, `GET /api/inventory/movements`, `POST /api/inventory/adjustments` |
| Production | `GET/POST /api/production/batches` |
| Sales | `GET/POST /api/sales` |
| Analytics | `GET /api/analytics/summary`, `.../production-volume`, `.../sales-trends?grain=daily|weekly`, `.../inventory-changes` |

## Future scaling

See [docs/FUTURE_SCALING.md](docs/FUTURE_SCALING.md) for PostgreSQL migration, microservices, and richer analytics.
