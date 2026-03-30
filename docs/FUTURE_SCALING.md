# Future scaling notes (Baby Factory MVP)

## Database: SQLite → PostgreSQL

- **Connection string**: Set `DATABASE_URL=postgresql+psycopg://user:pass@host:5432/baby_factory` in `.env` (or rename `database_url` in `app/config.py`). Install `psycopg[binary]`.
- **Engine**: `create_engine` already uses SQLAlchemy; swap the URL and remove SQLite-only `connect_args` when not using SQLite.
- **Migrations**: Introduce Alembic for versioned schema changes before production.
- **Concurrency**: SQLite suits single-user local MVP; PostgreSQL adds row-level locking, replication, and partitioning for high write volume.

## Microservices

- **Current shape**: One FastAPI process with routers under `app/api/` and domain logic in `app/services/`. Boundaries already align with future services: `inventory`, `production`, `sales`, `analytics`.
- **Split**: Extract each router + service into a deployable service; add an API gateway (Kong, Envoy, or cloud LB) for routing and auth. Share nothing except via events or a single DB per service (preferred: event bus + read models for analytics).
- **Async integration**: Production completion might publish `BatchCompleted` to Kafka/NATS; inventory and analytics consumers update projections.

## Analytics

- **Dashboards**: Embed Grafana or Metabase on top of PostgreSQL; keep OLTP schema normalized and add materialized views or a warehouse (BigQuery, Snowflake) for heavy reporting.
- **Forecasting**: Export time series (production, sales) to Python notebooks or a forecasting service (Prophet, ARIMA); store predictions in new tables keyed by `product_id` and `forecast_date`.
- **Caching**: Cache `/api/analytics/*` responses in Redis with TTL when traffic grows.

## Frontend

- The SPA is static files under `frontend/` for zero build tooling. For larger teams, replace with React/Vite (or similar) and point `VITE_API_URL` at the same `/api` origin or a deployed API URL.
