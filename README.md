# Damascus Dagger Shop

An online shop selling handcrafted blades including Pocket Knives, Daggers (Bowie, Gurkha Kukri), and Swords (Katana, Sabre, Claymore) made from Damascus and Tempered Steel. This is a full-stack e-commerce proof-of-concept built with Angular 19 and Python FastAPI.

## Tech Stack

- **Frontend:** Angular 19, standalone components, Jasmine/Karma tests
- **Backend:** Python FastAPI, SQLAlchemy ORM, SQLite
- **Contract:** OpenAPI 3.1 (`contracts/openapi.yaml`)

## Project Structure

```
contracts/       # OpenAPI contract (source of truth)
backend/
  app/
    main.py      # FastAPI entry point
    models/      # SQLAlchemy ORM models
    schemas/     # Pydantic schemas
    crud/        # Database CRUD operations
    routers/     # API route handlers
  tests/         # pytest test suite
  seed.py        # Database seed script
frontend/
  src/app/       # Angular components, services, pipes
logs/            # Runtime logs (created by start.sh)
start.sh         # Start both services
stop.sh          # Stop both services
```

## Quick Start

### Option 1 — Shell scripts (recommended)

```bash
chmod +x start.sh stop.sh   # Linux/Mac only
./start.sh
# Backend: http://localhost:8000
# Frontend: http://localhost:4200
# Swagger:  http://localhost:8000/docs

./stop.sh   # to stop
```

### Option 2 — Manual

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python seed.py           # seed database (first run only)
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npx ng serve             # http://localhost:4200
```

## Running Tests

**Backend (pytest):**
```bash
cd backend
pytest tests/ -v
```

**Frontend (Jasmine/Karma):**
```bash
cd frontend
npx ng test --no-watch --browsers=ChromeHeadless
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /products | List all products (optional ?category_id filter) |
| GET | /products/{id} | Get product by ID |
| POST | /products | Create product (admin) |
| PUT | /products/{id} | Update product (admin) |
| DELETE | /products/{id} | Delete product (admin) |
| GET | /categories | List all categories |
| POST | /categories | Create category (admin) |
| PUT | /categories/{id} | Update category (admin) |
| DELETE | /categories/{id} | Delete category (admin) |
| POST | /checkout | Mock checkout (validates, no persistence) |
| GET | /inventory/{product_id} | Get stock level |
| PUT | /inventory/{product_id} | Update stock level (admin) |

## Features

- Product catalog with category filtering (Pocket Knives, Daggers, Swords)
- Shopping cart with client-side state (add/remove/update qty)
- Guest checkout (name + email, no account required)
- Mock payment — no real payment gateway
- Admin panel at `/admin` — product/category/inventory CRUD (no auth)
- ZAR currency display (R 1,299.99)
- Out-of-stock badge and disabled Add to Cart

## Constraints

- SQLite only (no external database)
- No authentication
- No real payment integration
- POC/proof-of-concept — minimal NFRs
