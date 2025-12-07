# Transaction Reporting API

A Django REST API for transaction reporting with pivot table aggregation. Dynamically group and aggregate financial transactions by type, status, and year.

## Tech Stack

- Django 5 + Django REST Framework
- PostgreSQL
- Python 3.12

## Quick Start

### Prerequisites

- Docker & Docker Compose

### Start the API

```bash
# Start PostgreSQL and Django
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Load sample data (21 transactions)
docker-compose exec backend python manage.py seed_transactions
```

API available at http://localhost:8000/api/

## API Endpoints

| Endpoint                   | Method | Description           |
| -------------------------- | ------ | --------------------- |
| `/api/transactions/`       | GET    | List all transactions |
| `/api/transactions/pivot/` | GET    | Get pivot table data  |

### Pivot Query Parameters

```
GET /api/transactions/pivot/?row_field=transaction_type&column_fields=year,status
```

- `row_field`: Field for rows (transaction_type, status, year)
- `column_fields`: Comma-separated fields for columns

### Example Response

```json
{
  "row_field": "transaction_type",
  "column_fields": ["year"],
  "rows": ["bill", "direct_expense", "invoice"],
  "columns": [{"field_name": "year", "value": 2023, "key": "2023", "children": []}],
  "data": {"bill": {"2023": "619.21"}, ...},
  "row_totals": {"bill": "1509.71", ...},
  "column_totals": {"2023": "970.21", ...},
  "grand_total": "2427.86"
}
```

## Running Tests

```bash
docker-compose exec backend pytest -v
```

## Project Structure

```
├── backend/
│   ├── core/                    # Django project settings
│   ├── transactions/
│   │   ├── models.py            # Transaction model
│   │   ├── repositories.py      # Database queries
│   │   ├── services/
│   │   │   └── aggregation.py   # Pivot logic
│   │   └── api/
│   │       ├── views.py         # API endpoints
│   │       └── serializers.py   # Request/response validation
│   ├── fixtures/
│   │   └── seed_data.json       # Sample transactions
│   └── tests/
│       ├── unit/                # Service tests (mocked)
│       └── integration/         # API + model tests
└── docker-compose.yml
```

## Environment Variables

Configured in docker-compose.yml:

| Variable               | Default                                                | Description                              |
| ---------------------- | ------------------------------------------------------ | ---------------------------------------- |
| `DATABASE_URL`         | `postgres://postgres:postgres@db:5432/transactions_db` | PostgreSQL connection                    |
| `DEBUG`                | `true`                                                 | Django debug mode                        |
| `SECRET_KEY`           | `secret`                                               | Django secret key (change in production) |
| `ALLOWED_HOSTS`        | `*`                                                    | Allowed HTTP host headers                |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173`                                | Allowed CORS origins                     |

## Development

### Reset Database

```bash
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py seed_transactions
```

### Backend Logs

```bash
docker-compose logs -f backend
```

### Clear Seed Data

```bash
docker-compose exec backend python manage.py seed_transactions --clear
```

## Future Improvements

Given more time, here's what I'd focus on:

The current seed data is small so I'd want to load a realistic dataset and trace queries using `django-debug-toolbar` or `EXPLAIN ANALYZE` to see how the current single-column indexes behave. Query plans will differ significantly with millions of rows, and the indexing strategy may need adjustment. Even though I believe this is the right start, I didn't do covering index for multiple fields intentionally.

For scaling, the obvious candidates are: caching pivot responses in Redis keyed by params (row_field, column_fields, filters), materialized views for pre-computed aggregations (if it really grows that much in usage), and possibly table partitioning by year in PostgreSQL (if data is insanely huge, but again it depends on business logic, most likely it will need partitioning by tenant or org id or something else so it's a guess).

On the tooling side, I'd wire up pre-commit hooks with `ruff` for linting, `mypy` for types, and `commitizen` for conventional commits (I used conventional commits but manually here).

Other improvements: pagination for the transactions list, JWT authentication, OpenAPI docs.

For production: CI/CD pipeline, proper WSGI server (Gunicorn/Uvicorn) behind a load balancer, and observability (logging, metrics, tracing) - especially for those aggregation queries.
