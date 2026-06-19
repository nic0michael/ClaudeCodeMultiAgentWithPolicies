# Damascus Dagger Shop — Tasks and Phases

**Project:** Damascus Dagger Shop (Angular + FastAPI + SQLite)
**Folder layout:** `backend/` · `frontend/` · `contracts/`
**Date authored:** 2026-04-27

---

## Execution Model

```
Phase 0  (sequential)
  └── Task 0.1  openapi-contract-author
              ↓  (all of Phase 1 is unblocked when 0.1 is done)
Phase 1  (parallel — A, B, C run simultaneously)
  ├── Tasks 1.1–1.3  sqlalchemy-expert-developer
  ├── Tasks 1.4–1.7  python-fastapi-expert
  └── Tasks 1.8–1.12 angular-expert-developer
              ↓  (all of Phase 2 is unblocked when all of Phase 1 is done)
Phase 2  (parallel — D, E, F run simultaneously)
  ├── Tasks 2.1–2.3  python-pytest-expert
  ├── Tasks 2.4–2.6  angular-expert-tester
  └── Task  2.7      senior-business-analyst
```

---

## Phase 0 — Contract (Sequential)

> **Purpose:** Produce the single source of truth that all three Phase 1 agents consume. Nothing in Phase 1 may start until `contracts/openapi.yaml` is committed and complete.

---

### Task 0.1 — Author the OpenAPI 3.1 contract

**Owning subagent:** `openapi-contract-author`

**Description:**
Write `contracts/openapi.yaml` from scratch covering every endpoint mandated by the requirements. The file must be self-contained and reference-free (no `$ref` to external files) so that downstream agents can consume it without additional context.

**Inputs / Dependencies:**
- ProjectRequirements.md (API Requirements section, Validation Rules section, Error Handling section)
- No prior tasks

**Acceptance Criteria:**
1. File exists at `contracts/openapi.yaml` and is valid OpenAPI 3.1.
2. `info` block contains `title: Damascus Dagger Shop API`, `version: 1.0.0`, `description` summarising the shop.
3. `servers` entry lists `http://localhost:8000`.
4. All 14 endpoints are present and correctly specified:
   - `GET /products` — optional query param `category_id` (integer); 200 response is array of ProductResponse.
   - `GET /products/{id}` — path param `id` (integer); 200 ProductResponse, 404 on not found.
   - `POST /products` — request body ProductCreate; 201 ProductResponse, 400 on validation error.
   - `PUT /products/{id}` — request body ProductUpdate; 200 ProductResponse, 404, 400.
   - `DELETE /products/{id}` — 204 on success, 404 on not found.
   - `GET /categories` — 200 response is array of CategoryResponse.
   - `POST /categories` — request body CategoryCreate; 201 CategoryResponse, 400.
   - `PUT /categories/{id}` — request body CategoryUpdate; 200 CategoryResponse, 404, 400.
   - `DELETE /categories/{id}` — 204 on success, 404.
   - `GET /inventory/{product_id}` — 200 InventoryResponse, 404.
   - `PUT /inventory/{product_id}` — request body InventoryUpdate; 200 InventoryResponse, 400, 404.
   - `POST /checkout` — request body CheckoutRequest; 200 CheckoutResponse, 400.
5. `components/schemas` defines all named schemas with correct types and constraints:
   - `ProductResponse`: id (integer), name (string, 3–200 chars), description (string, max 1000, nullable), price (number, 0.01–999999.99), material (string, max 50, nullable), image_url (string), category_id (integer), created_at (string/date-time).
   - `ProductCreate`: name, description, price, material, image_url, category_id — all required except description and material.
   - `ProductUpdate`: same fields as ProductCreate, all optional.
   - `CategoryResponse`: id (integer), name (string), description (string, nullable).
   - `CategoryCreate`: name (required), description (optional).
   - `CategoryUpdate`: name (optional), description (optional).
   - `InventoryResponse`: id (integer), product_id (integer), quantity_available (integer, 0–9999), last_updated (string/date-time).
   - `InventoryUpdate`: quantity_available (integer, 0–9999, required).
   - `CheckoutRequest`: customer_name (string, 2–100 chars, letters/spaces only), customer_email (string/email format), cart_items (array of CartItem, min 1 item).
   - `CartItem`: product_id (integer), quantity (integer, 1–99).
   - `CheckoutResponse`: success (boolean), message (string).
   - `ErrorResponse`: detail (string).
6. All 4xx responses reference `ErrorResponse`.
7. CORS is noted in the description (it is enforced at runtime, not in the contract).
8. The file passes `openapi-spec-validator contracts/openapi.yaml` with zero errors.

**Size estimate:** Medium

---

## Phase 1 — Parallel Build

> **Prerequisite:** Task 0.1 complete and `contracts/openapi.yaml` present.
> All three subagents (A, B, C) start simultaneously. They do not depend on each other — only on the contract.

---

### Subagent A — `sqlalchemy-expert-developer` (backend/)

---

#### Task 1.1 — Scaffold the backend project structure and Gradle-equivalent build configuration

**Owning subagent:** `sqlalchemy-expert-developer`

**Description:**
Create the `backend/` directory skeleton and all non-application configuration files required before any Python code can run. This is the foundation every other backend task builds on.

**Inputs / Dependencies:**
- Task 0.1 (contracts/openapi.yaml — confirms db field names and types)
- Build Practices (Python equivalent: `requirements.txt` or `pyproject.toml`)

**Acceptance Criteria:**
1. `backend/` contains: `main.py` (empty placeholder), `requirements.txt`, `README.md`, `alembic.ini` or Flyway-equivalent migration config.
2. `requirements.txt` pins: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `alembic`, `pydantic[email]`, `pytest`, `httpx`.
3. `backend/app/` package exists with `__init__.py`.
4. Sub-packages created (empty `__init__.py` only at this stage): `app/models/`, `app/schemas/`, `app/routers/`, `app/crud/`, `app/db/`.
5. Running `pip install -r requirements.txt` completes without errors in a clean venv.

**Size estimate:** Small

---

#### Task 1.2 — Define SQLAlchemy ORM models and Alembic migration for initial schema

**Owning subagent:** `sqlalchemy-expert-developer`

**Description:**
Implement the three SQLAlchemy ORM model classes (Category, Product, Inventory) exactly matching the schema in the requirements, and produce an Alembic migration that creates all three tables in SQLite.

**Inputs / Dependencies:**
- Task 1.1 (project structure must exist)
- Task 0.1 (field names and types confirmed in contract schemas)
- ProjectRequirements.md — Database Schema section

**Acceptance Criteria:**
1. `app/models/category.py` defines `Category` with columns: id (Integer PK autoincrement), name (String NOT NULL), description (String nullable).
2. `app/models/product.py` defines `Product` with columns: id (Integer PK autoincrement), name (String NOT NULL), description (String nullable), price (Numeric(10,2) NOT NULL), material (String nullable), image_url (String NOT NULL), category_id (Integer FK → categories.id NOT NULL), created_at (DateTime default utcnow).
3. `app/models/inventory.py` defines `Inventory` with columns: id (Integer PK autoincrement), product_id (Integer FK → products.id NOT NULL UNIQUE), quantity_available (Integer NOT NULL default 0), last_updated (DateTime default utcnow onupdate utcnow).
4. `app/db/base.py` exports a `Base = declarative_base()` shared by all models.
5. `app/db/session.py` creates a `SessionLocal` factory and a `get_db` dependency function yielding a session and closing it on exit.
6. `app/db/session.py` configures SQLite with `connect_args={"check_same_thread": False}`.
7. Alembic migration file `migrations/versions/V1__init_schema.sql` (or Alembic autogenerated equivalent) creates tables in correct FK dependency order: categories → products → inventory.
8. Running `alembic upgrade head` against a fresh SQLite file creates all three tables with correct columns — verified by inspecting the schema with `sqlite3 .schema`.
9. All models are re-exported from `app/models/__init__.py`.

**Size estimate:** Medium

---

#### Task 1.3 — Create seed data script with representative product catalogue

**Owning subagent:** `sqlalchemy-expert-developer`

**Description:**
Write a standalone seed script that populates the database with the three required categories and at least eight products covering all product types mentioned in the requirements, each with an inventory record.

**Inputs / Dependencies:**
- Task 1.2 (ORM models and DB session must exist)

**Acceptance Criteria:**
1. Script lives at `backend/seed.py` and is runnable with `python seed.py` from the `backend/` directory.
2. Inserts exactly three Category rows: "Pocket Knives", "Daggers", "Swords" — with a short description each.
3. Inserts at minimum the following products (one row per product, correct category FK):
   - Pocket Knives: at least 2 products made of "Tempered Steel" or "Damascus Steel".
   - Daggers: "Bowie Knife" and "Gurkha Kukri" — one each, materials as above.
   - Swords: "Japanese Katana" and "Sabre" — note: requirements state swords are NOT made from tempered/Damascus steel; material field may be empty or a different value such as "High Carbon Steel".
4. Each product has a realistic ZAR price (0.01–999999.99), a non-empty image_url string, and a description under 1000 characters.
5. Each product has a corresponding Inventory row with quantity_available between 0 and 9999.
6. Script is idempotent: running it twice does not create duplicate rows (uses upsert or clears tables first).
7. Script prints a summary line per table: "Inserted N categories", "Inserted N products", "Inserted N inventory records".

**Size estimate:** Small

---

### Subagent B — `python-fastapi-expert` (backend/)

---

#### Task 1.4 — Implement Pydantic request/response schemas

**Owning subagent:** `python-fastapi-expert`

**Description:**
Implement all Pydantic v2 schema classes that map exactly to the component schemas defined in `contracts/openapi.yaml`. These schemas are used by both routers (request validation) and CRUD functions (response serialisation).

**Inputs / Dependencies:**
- Task 0.1 (contracts/openapi.yaml — canonical field names, types, and constraints)
- Task 1.1 (project structure — `app/schemas/` package must exist)

**Acceptance Criteria:**
1. `app/schemas/category.py` defines: `CategoryBase`, `CategoryCreate(CategoryBase)`, `CategoryUpdate` (all fields optional), `CategoryResponse(CategoryBase)` with `id` field and `model_config = ConfigDict(from_attributes=True)`.
2. `app/schemas/product.py` defines: `ProductBase`, `ProductCreate(ProductBase)`, `ProductUpdate` (all fields optional), `ProductResponse(ProductBase)` with `id` and `created_at` fields and `from_attributes=True`.
3. `app/schemas/inventory.py` defines: `InventoryResponse`, `InventoryUpdate` — `quantity_available` constrained `ge=0, le=9999`.
4. `app/schemas/checkout.py` defines: `CartItem` (product_id integer, quantity `ge=1, le=99`), `CheckoutRequest` (customer_name string `min_length=2, max_length=100` with regex `^[a-zA-Z ]+$`, customer_email `EmailStr`, cart_items list with `min_length=1`), `CheckoutResponse` (success bool, message str).
5. Price field on ProductCreate/ProductBase uses `Decimal` type with `ge=Decimal("0.01"), le=Decimal("999999.99")`.
6. Product name constrained `min_length=3, max_length=200`.
7. Description constrained `max_length=1000` where present.
8. Material constrained `max_length=50` where present.
9. All schemas are re-exported from `app/schemas/__init__.py`.
10. Importing `app/schemas` raises no errors in a clean Python environment.

**Size estimate:** Medium

---

#### Task 1.5 — Implement CRUD functions for all entities

**Owning subagent:** `python-fastapi-expert`

**Description:**
Implement the database-layer CRUD functions in `app/crud/` that the routers will call. All database access must be through these functions — no inline SQL or ORM queries in routers.

**Inputs / Dependencies:**
- Task 1.2 (ORM models must exist)
- Task 1.4 (Pydantic schemas must exist)

**Acceptance Criteria:**
1. `app/crud/category.py` implements: `get_category(db, id)`, `get_categories(db)`, `create_category(db, schema)`, `update_category(db, id, schema)`, `delete_category(db, id)`.
2. `app/crud/product.py` implements: `get_product(db, id)`, `get_products(db, category_id=None)`, `create_product(db, schema)`, `update_product(db, id, schema)`, `delete_product(db, id)`. `get_products` filters by `category_id` when supplied.
3. `app/crud/inventory.py` implements: `get_inventory_by_product(db, product_id)`, `update_inventory(db, product_id, schema)`. `update_inventory` sets `last_updated` to current UTC datetime on every call.
4. All get-by-id functions return `None` when the row does not exist (routers raise HTTP 404, not CRUD functions).
5. `create_product` raises `ValueError` if `category_id` does not exist in the categories table.
6. All functions accept a SQLAlchemy `Session` as first argument.
7. All functions are re-exported from `app/crud/__init__.py`.

**Size estimate:** Medium

---

#### Task 1.6 — Implement FastAPI routers and wire the application

**Owning subagent:** `python-fastapi-expert`

**Description:**
Implement all FastAPI route handlers using the CRUD functions and Pydantic schemas. Wire them into the application entry point with CORS middleware and confirm the automatic Swagger UI is accessible.

**Inputs / Dependencies:**
- Task 1.4 (Pydantic schemas)
- Task 1.5 (CRUD functions)
- Task 0.1 (contracts/openapi.yaml — paths, methods, and status codes must match exactly)

**Acceptance Criteria:**
1. `app/routers/products.py` implements all five product endpoints with correct HTTP methods, paths, status codes, and response models matching the contract.
2. `app/routers/categories.py` implements all four category endpoints.
3. `app/routers/inventory.py` implements `GET /inventory/{product_id}` and `PUT /inventory/{product_id}`.
4. `app/routers/checkout.py` implements `POST /checkout`: validates `CheckoutRequest` via Pydantic, returns `CheckoutResponse(success=True, message="Order received. Thank you, {name}!")` on valid input — no database writes.
5. `main.py` creates the FastAPI app with `title="Damascus Dagger Shop API"` and `version="1.0.0"`, includes all four routers, and adds `CORSMiddleware` allowing origin `http://localhost:4200`, all methods, and all headers.
6. All 404 responses return `{"detail": "<entity> not found"}`.
7. All 400 responses return `{"detail": "<validation message>"}` — Pydantic validation errors are re-raised as HTTP 400 (not the default 422 behaviour), achieved via an exception handler.
8. Running `uvicorn app.main:app --reload` starts without error and `GET http://localhost:8000/docs` returns 200.
9. `GET /products` without a filter returns all products; with `?category_id=1` returns only products in that category.
10. `DELETE /products/{id}` and `DELETE /categories/{id}` return HTTP 204 with no body.

**Size estimate:** Large — split into 1.6a and 1.6b below if sprint capacity requires it.

> **Split guidance:** 1.6a = product + category routers + main.py wiring; 1.6b = inventory router + checkout router + CORS + error handler.

---

#### Task 1.7 — Implement application-wide error handling and CORS configuration

**Owning subagent:** `python-fastapi-expert`

**Description:**
Add a global exception handler that converts Pydantic `RequestValidationError` to HTTP 400 responses (matching the contract) and ensure CORS is correctly configured so the Angular frontend can reach the API without browser errors.

**Inputs / Dependencies:**
- Task 1.6 (main.py and routers must exist)

**Acceptance Criteria:**
1. `main.py` registers an `@app.exception_handler(RequestValidationError)` that returns a JSON `{"detail": <first error message>}` with status 400.
2. `main.py` registers an `@app.exception_handler(ValueError)` that returns `{"detail": <message>}` with status 400.
3. CORS middleware allows `http://localhost:4200` as origin, methods `["*"]`, headers `["*"]`.
4. A preflight `OPTIONS` request to `http://localhost:8000/products` from `http://localhost:4200` returns status 200 with correct `Access-Control-Allow-Origin` header.
5. Sending a `POST /products` with `price: -1` returns HTTP 400 (not 422).
6. Sending a `POST /checkout` with a malformed email returns HTTP 400 with a descriptive message.

**Size estimate:** Small

---

### Subagent C — `angular-expert-developer` (frontend/)

---

#### Task 1.8 — Scaffold the Angular project and configure environment files

**Owning subagent:** `angular-expert-developer`

**Description:**
Generate the Angular application skeleton using the Angular CLI, configure environment files for API base URL, and establish the module/routing structure for all planned routes before any feature work begins.

**Inputs / Dependencies:**
- Task 0.1 (contracts/openapi.yaml — confirms API base URL and endpoints)

**Acceptance Criteria:**
1. `frontend/` contains a fully generated Angular project (standalone components or NgModule — consistent throughout).
2. `src/environments/environment.ts` exports `{ apiBase: 'http://localhost:8000', production: false }`.
3. `src/environments/environment.prod.ts` exports `{ apiBase: '', production: true }` (relative URL for prod build).
4. Routes registered: `/` (product listing), `/products/:id` (product detail), `/cart` (cart page), `/checkout` (checkout form), `/checkout/success` (success page), `/admin` (admin dashboard).
5. `AppComponent` renders `<router-outlet>` and a navigation bar with links to Shop and Admin.
6. `ng serve` starts without errors and loads the root route in a browser.
7. No placeholder lorem-ipsum content — all empty views show a relevant heading only.

**Size estimate:** Small

---

#### Task 1.9 — Implement the API service layer

**Owning subagent:** `angular-expert-developer`

**Description:**
Implement typed Angular services that wrap all HTTP calls to the backend. These services are consumed by every feature component — getting them right prevents rework across all other frontend tasks.

**Inputs / Dependencies:**
- Task 1.8 (Angular project must exist)
- Task 0.1 (contracts/openapi.yaml — exact paths, query params, and response shapes)

**Acceptance Criteria:**
1. `product.service.ts` provides: `getProducts(categoryId?: number): Observable<ProductResponse[]>`, `getProduct(id: number): Observable<ProductResponse>`, `createProduct(body: ProductCreate): Observable<ProductResponse>`, `updateProduct(id: number, body: ProductUpdate): Observable<ProductResponse>`, `deleteProduct(id: number): Observable<void>`.
2. `category.service.ts` provides: `getCategories(): Observable<CategoryResponse[]>`, `createCategory(body: CategoryCreate): Observable<CategoryResponse>`, `updateCategory(id: number, body: CategoryUpdate): Observable<CategoryResponse>`, `deleteCategory(id: number): Observable<void>`.
3. `inventory.service.ts` provides: `getInventory(productId: number): Observable<InventoryResponse>`, `updateInventory(productId: number, body: InventoryUpdate): Observable<InventoryResponse>`.
4. `checkout.service.ts` provides: `checkout(body: CheckoutRequest): Observable<CheckoutResponse>`.
5. All services use `HttpClient` injected via `inject()` or constructor. Base URL read from `environment.apiBase`.
6. TypeScript interfaces matching every schema in `contracts/openapi.yaml` are defined in `src/app/models/` (one file per entity).
7. All services are `providedIn: 'root'`.
8. No hardcoded `http://localhost:8000` strings anywhere except `environment.ts`.

**Size estimate:** Medium

---

#### Task 1.10 — Implement product listing, category filter, and product detail pages

**Owning subagent:** `angular-expert-developer`

**Description:**
Build the customer-facing product browse and detail experience including the category filter sidebar/bar, the product card grid, stock availability display, and the product detail view.

**Inputs / Dependencies:**
- Task 1.8 (routing)
- Task 1.9 (API services)

**Acceptance Criteria:**
1. Product listing page (`/`) calls `getProducts()` on init and renders one card per product showing: image (with placeholder fallback if image_url is broken), name, price formatted as `R 1,299.99`, material, and stock badge.
2. Stock badge shows "In Stock" when `quantity_available > 0` and "Out of Stock" (styled distinctly) when `quantity_available === 0`. "Add to Cart" button is disabled when out of stock.
3. Category filter renders one button/chip per category fetched from `getCategories()`. Selecting a category calls `getProducts(categoryId)` and re-renders the grid. An "All" option clears the filter.
4. Product detail page (`/products/:id`) calls `getProduct(id)` using the route param and displays all product fields including description. "Add to Cart" button present and disabled when out of stock.
5. Placeholder image displayed when `<img>` fires an `error` event — fallback path `assets/images/placeholder.png`.
6. Price pipe or utility function formats all prices as `R` + space + thousands-separated value with 2 decimal places (e.g., `R 1,299.99`, `R 250.00`).
7. Page shows a loading indicator while HTTP calls are in flight and an error message if the call fails.

**Size estimate:** Medium

---

#### Task 1.11 — Implement cart state management, cart page, and checkout flow

**Owning subagent:** `angular-expert-developer`

**Description:**
Build the client-side shopping cart (Angular service using a BehaviorSubject), the cart page with quantity controls, and the checkout form with validation and mock success page.

**Inputs / Dependencies:**
- Task 1.8 (routing)
- Task 1.9 (checkout service)
- Task 1.10 (product listing must be able to trigger addToCart)

**Acceptance Criteria:**
1. `CartService` maintains cart state as a `BehaviorSubject<CartItem[]>` where `CartItem` holds `product` (full ProductResponse), `quantity` (integer 1–99).
2. `CartService` exposes: `addToCart(product)`, `removeFromCart(productId)`, `updateQuantity(productId, qty)`, `clearCart()`, `cartItems$` observable, `total$` observable (sum of price × quantity).
3. Cart item count displayed in the navigation bar, updating reactively.
4. Cart page (`/cart`) lists items with product name, unit price, quantity stepper (1–99), line total, and a remove button. Displays cart grand total in ZAR format.
5. Checkout button on cart page is disabled and shows "Cart is empty" when cart has no items; otherwise navigates to `/checkout`.
6. Checkout page (`/checkout`) displays order summary (read-only cart items and total) and a form with: customer_name (required, 2–100 chars, letters/spaces only regex `^[a-zA-Z ]+$`), customer_email (required, valid email format). Both fields show inline validation error messages on blur/submit.
7. Submit button is disabled while the form is invalid.
8. On submit, calls `checkout.service.checkout(payload)` with the form data and cart items. On success, calls `cartService.clearCart()`, navigates to `/checkout/success`.
9. Success page displays a confirmation message including the customer name and a "Continue Shopping" link back to `/`.
10. On HTTP error from checkout, displays an inline error message without navigating away.

**Size estimate:** Large — split into 1.11a (CartService + cart page) and 1.11b (checkout form + success page) if sprint capacity requires it.

---

#### Task 1.12 — Implement the admin dashboard (/admin)

**Owning subagent:** `angular-expert-developer`

**Description:**
Build the unauthenticated admin section at `/admin` covering product CRUD, inventory updates, and category CRUD — all rendered as table-based forms per the requirements.

**Inputs / Dependencies:**
- Task 1.8 (routing)
- Task 1.9 (API services — product, category, inventory)

**Acceptance Criteria:**
1. `/admin` route renders an admin layout with tabbed or sectioned navigation: "Products", "Inventory", "Categories".
2. Products section: table listing all products (id, name, category, price, material); "Add Product" button opens an inline form or modal with all required fields and validation matching Task 1.4 constraints; each row has "Edit" (pre-fills form) and "Delete" (confirms before calling `deleteProduct`) actions. Table refreshes after any mutation.
3. Inventory section: table listing all products with their current `quantity_available`; each row has an editable quantity field (integer, 0–9999) with a "Save" button that calls `updateInventory`. Shows last_updated timestamp.
4. Categories section: table listing all categories with "Add", "Edit", and "Delete" actions. Delete is blocked with a user-visible warning if the category has products (frontend check: if any product in the cached product list references this category_id, show warning — do not call the API).
5. All forms display field-level validation errors before allowing submission.
6. All delete actions require a confirmation (native `confirm()` dialog is acceptable for POC).
7. Loading and error states handled for all API calls.
8. Admin section is accessible at `/admin` with no authentication challenge.

**Size estimate:** Large — split into 1.12a (product CRUD table + form) and 1.12b (inventory table + category CRUD) if sprint capacity requires it.

---

## Phase 2 — Parallel QA

> **Prerequisite:** All Phase 1 tasks complete.
> All three subagents (D, E, F) start simultaneously.

---

### Subagent D — `python-pytest-expert` (backend/)

---

#### Task 2.1 — Configure pytest and implement fixtures

**Owning subagent:** `python-pytest-expert`

**Description:**
Set up the pytest configuration and shared fixtures that all backend tests depend on. Tests must use an in-memory SQLite database so they do not touch the development database.

**Inputs / Dependencies:**
- Task 1.2 (ORM models)
- Task 1.6 (main.py with all routers wired)
- Task 1.7 (error handlers)

**Acceptance Criteria:**
1. `backend/pytest.ini` or `pyproject.toml [tool.pytest.ini_options]` configures `testpaths = ["tests"]`.
2. `backend/tests/__init__.py` exists.
3. `backend/tests/conftest.py` defines:
   - `engine` fixture (session-scoped) creating an in-memory SQLite engine and running all `Base.metadata.create_all`.
   - `db` fixture (function-scoped) providing a clean session per test, rolling back after each test.
   - `client` fixture (function-scoped) providing a `TestClient` that overrides the `get_db` dependency with the test session.
4. Importing `conftest.py` raises no errors.
5. Running `pytest tests/ --collect-only` shows no collection errors.

**Size estimate:** Small

---

#### Task 2.2 — Write endpoint tests for products, categories, and inventory

**Owning subagent:** `python-pytest-expert`

**Description:**
Write comprehensive pytest tests covering every product, category, and inventory endpoint — happy paths and error paths.

**Inputs / Dependencies:**
- Task 2.1 (fixtures)
- Task 0.1 (contracts/openapi.yaml — expected status codes and response shapes)

**Acceptance Criteria:**
1. `tests/test_products.py` covers:
   - `GET /products` returns 200 and an empty list when no products exist.
   - `GET /products?category_id=X` returns only products in that category.
   - `GET /products/{id}` returns 200 with correct fields for an existing product.
   - `GET /products/{id}` returns 404 for a non-existent id.
   - `POST /products` returns 201 with created product when payload is valid.
   - `POST /products` returns 400 when price is negative.
   - `POST /products` returns 400 when category_id does not exist.
   - `PUT /products/{id}` returns 200 with updated fields.
   - `PUT /products/{id}` returns 404 for non-existent id.
   - `DELETE /products/{id}` returns 204 with no body.
   - `DELETE /products/{id}` returns 404 for non-existent id.
2. `tests/test_categories.py` covers equivalent create/read/update/delete and 404 cases for categories.
3. `tests/test_inventory.py` covers:
   - `GET /inventory/{product_id}` returns 200 for existing product with inventory.
   - `GET /inventory/{product_id}` returns 404 for non-existent product.
   - `PUT /inventory/{product_id}` returns 200 and updates `quantity_available`.
   - `PUT /inventory/{product_id}` returns 400 when quantity is -1.
   - `PUT /inventory/{product_id}` returns 400 when quantity is 10000.
4. Each test is independent — creates its own data via the API or fixtures, does not rely on seed data.
5. `pytest tests/` passes with zero failures.

**Size estimate:** Medium

---

#### Task 2.3 — Write checkout endpoint tests and validation rule tests

**Owning subagent:** `python-pytest-expert`

**Description:**
Write tests for the checkout endpoint and test every Pydantic validation rule identified in the requirements to ensure the 400 error handler works correctly.

**Inputs / Dependencies:**
- Task 2.1 (fixtures)
- Task 1.6 (checkout router)
- Task 1.7 (error handlers)

**Acceptance Criteria:**
1. `tests/test_checkout.py` covers:
   - `POST /checkout` with valid name, valid email, and one cart item returns 200 with `success: true`.
   - `POST /checkout` with invalid email format returns 400.
   - `POST /checkout` with name containing numbers returns 400.
   - `POST /checkout` with name shorter than 2 characters returns 400.
   - `POST /checkout` with name longer than 100 characters returns 400.
   - `POST /checkout` with empty `cart_items` array returns 400.
   - `POST /checkout` with cart item quantity 0 returns 400.
   - `POST /checkout` with cart item quantity 100 returns 400.
2. `tests/test_validation.py` covers one focused test per validation rule in the requirements (price range, product name length, description max length, material max length).
3. All 400 responses have `Content-Type: application/json` and a `detail` key in the body.
4. `pytest tests/` passes with zero failures.
5. Overall backend test coverage reported by `pytest --cov=app` is >= 80%.

**Size estimate:** Medium

---

### Subagent E — `angular-expert-tester` (frontend/)

---

#### Task 2.4 — Write unit tests for CartService

**Owning subagent:** `angular-expert-tester`

**Description:**
Write Jasmine/Karma unit tests covering all CartService methods and the reactive total$ observable behaviour.

**Inputs / Dependencies:**
- Task 1.11 (CartService implementation)

**Acceptance Criteria:**
1. `cart.service.spec.ts` covers:
   - `addToCart` adds a new item with quantity 1 when product is not in cart.
   - `addToCart` increments quantity when product already in cart (up to max 99).
   - `addToCart` does not exceed quantity 99 — adding again at 99 keeps quantity at 99.
   - `removeFromCart` removes the item with matching productId.
   - `updateQuantity` sets quantity to given value; clamps to 1 minimum.
   - `clearCart` results in an empty `cartItems$`.
   - `total$` emits 0 for an empty cart.
   - `total$` emits the correct sum of price × quantity for a two-item cart.
   - `total$` updates reactively when an item is added or removed.
2. All tests pass with `ng test --no-watch --browsers=ChromeHeadless`.
3. No tests rely on HTTP calls — CartService is pure client state.

**Size estimate:** Small

---

#### Task 2.5 — Write unit tests for checkout form validation

**Owning subagent:** `angular-expert-tester`

**Description:**
Write Jasmine/Karma unit tests for the checkout component's reactive form, testing each validation rule independently.

**Inputs / Dependencies:**
- Task 1.11b (checkout form component)

**Acceptance Criteria:**
1. `checkout.component.spec.ts` covers:
   - Form is invalid when customer_name is empty.
   - Form is invalid when customer_name is 1 character.
   - Form is valid when customer_name is 2 characters of letters.
   - Form is invalid when customer_name contains a digit.
   - Form is invalid when customer_name is 101 characters.
   - Form is invalid when customer_email is empty.
   - Form is invalid when customer_email is "notanemail".
   - Form is valid when customer_email is "test@example.com".
   - Submit button is disabled when form is invalid.
   - Submit button is enabled when form is valid and cart has items.
   - Submit button is disabled when cart is empty even if form is valid (uses CartService spy).
2. `HttpClient` is mocked using `HttpClientTestingModule` — no real HTTP calls made.
3. All tests pass with `ng test --no-watch --browsers=ChromeHeadless`.

**Size estimate:** Small

---

#### Task 2.6 — Write unit tests for category filtering on the product listing component

**Owning subagent:** `angular-expert-tester`

**Description:**
Write Jasmine/Karma unit tests verifying that selecting a category correctly filters the product list and that the "All" option resets the display.

**Inputs / Dependencies:**
- Task 1.10 (product listing component)
- Task 1.9 (ProductService and CategoryService — to be mocked)

**Acceptance Criteria:**
1. `product-list.component.spec.ts` covers:
   - On init, `getCategories()` and `getProducts()` are both called.
   - Selecting a category calls `getProducts(categoryId)` with the correct ID.
   - Selecting "All" calls `getProducts()` with no argument.
   - Products returned by the service are rendered as cards (one card per product in the mocked response).
   - When a product has `quantity_available === 0`, the "Out of Stock" badge is present in the DOM and "Add to Cart" button is disabled.
   - When a product has `quantity_available > 0`, "Add to Cart" button is enabled.
   - Placeholder image `onerror` handler is set on all product images.
2. All service calls are mocked using jasmine spies — no real HTTP calls.
3. All tests pass with `ng test --no-watch --browsers=ChromeHeadless`.

**Size estimate:** Small

---

### Subagent F — `senior-business-analyst`

---

#### Task 2.7 — Validate implemented API against the OpenAPI contract

**Owning subagent:** `senior-business-analyst`

**Description:**
Execute a structured review comparing the live FastAPI Swagger output (`http://localhost:8000/openapi.json`) against `contracts/openapi.yaml`. Produce a gap report. This task does not write code — it produces a findings document for the team.

**Inputs / Dependencies:**
- Task 0.1 (contracts/openapi.yaml)
- Task 1.6 + 1.7 (backend running at localhost:8000)

**Acceptance Criteria:**
1. The reviewer starts the backend (`uvicorn app.main:app`) and fetches `http://localhost:8000/openapi.json`.
2. A structured comparison is made across these dimensions for every endpoint:
   - Path and HTTP method match.
   - Request body schema field names and types match.
   - Response schema field names and types match.
   - Documented status codes match (200/201/204/400/404).
   - Query parameters (name, type, required/optional) match.
3. Any deviation is recorded as a numbered finding with: endpoint affected, expected (per contract), actual (per Swagger), severity (Breaking / Minor / Cosmetic).
4. Findings document produced at `contracts/contract-validation-report.md`.
5. All Breaking findings (wrong status code, missing field, wrong type) must be raised as defects and assigned to `python-fastapi-expert` before the project is considered complete.
6. The report includes a summary table: total endpoints checked, findings by severity, and an overall Pass/Fail verdict.

**Size estimate:** Small

---

## Task Summary Table

| Task | Title | Subagent | Phase | Size | Depends On |
|------|-------|----------|-------|------|------------|
| 0.1 | Author the OpenAPI 3.1 contract | openapi-contract-author | 0 | Medium | — |
| 1.1 | Scaffold backend project structure | sqlalchemy-expert-developer | 1 | Small | 0.1 |
| 1.2 | SQLAlchemy ORM models + Alembic migration | sqlalchemy-expert-developer | 1 | Medium | 1.1, 0.1 |
| 1.3 | Seed data script | sqlalchemy-expert-developer | 1 | Small | 1.2 |
| 1.4 | Pydantic request/response schemas | python-fastapi-expert | 1 | Medium | 0.1, 1.1 |
| 1.5 | CRUD functions for all entities | python-fastapi-expert | 1 | Medium | 1.2, 1.4 |
| 1.6 | FastAPI routers + application wiring | python-fastapi-expert | 1 | Large | 1.4, 1.5, 0.1 |
| 1.7 | Error handling + CORS configuration | python-fastapi-expert | 1 | Small | 1.6 |
| 1.8 | Scaffold Angular project + routing | angular-expert-developer | 1 | Small | 0.1 |
| 1.9 | Angular API service layer | angular-expert-developer | 1 | Medium | 1.8, 0.1 |
| 1.10 | Product listing + category filter + detail pages | angular-expert-developer | 1 | Medium | 1.8, 1.9 |
| 1.11 | Cart service + cart page + checkout flow | angular-expert-developer | 1 | Large | 1.8, 1.9, 1.10 |
| 1.12 | Admin dashboard (/admin) | angular-expert-developer | 1 | Large | 1.8, 1.9 |
| 2.1 | pytest configuration + fixtures | python-pytest-expert | 2 | Small | 1.2, 1.6, 1.7 |
| 2.2 | Endpoint tests: products, categories, inventory | python-pytest-expert | 2 | Medium | 2.1, 0.1 |
| 2.3 | Checkout + validation rule tests | python-pytest-expert | 2 | Medium | 2.1, 1.6, 1.7 |
| 2.4 | Unit tests: CartService | angular-expert-tester | 2 | Small | 1.11 |
| 2.5 | Unit tests: checkout form validation | angular-expert-tester | 2 | Small | 1.11 |
| 2.6 | Unit tests: category filtering | angular-expert-tester | 2 | Small | 1.10 |
| 2.7 | Contract validation report | senior-business-analyst | 2 | Small | 0.1, 1.6, 1.7 |

---

## Ambiguities and Assumptions

The following items were ambiguous in the requirements and have been resolved with explicit assumptions. These should be confirmed with the product owner before Phase 1 begins if any are incorrect.

1. **Pydantic validation errors return HTTP 400, not 422.** The requirements state "Invalid inventory update: 400 with message" and list no 422 responses in the contract. Task 1.7 enforces this globally via an exception handler. If 422 is acceptable, Task 1.7 can be simplified.

2. **Admin delete of a category that has products.** The requirements do not specify backend behaviour. The contract defines `DELETE /categories/{id}` as returning 204 or 404 only. Task 1.12 adds a frontend guard; the backend does not enforce referential integrity on delete. If cascade or restrict behaviour is required, a migration and CRUD change in Tasks 1.2 and 1.5 will be needed.

3. **Swords material field.** The requirements explicitly state swords are NOT made from "Tempered Steel" or "Damascus Steel". The seed data (Task 1.3) uses "High Carbon Steel" as a placeholder. The material field is a free text string with no enforced values — this is consistent with requirements.

4. **Image storage.** The requirements mention `frontend/src/assets/images/products/` as a storage location and name images `{product-id}.png` or `{product-slug}.jpg`. The `image_url` field in the database stores a path string (e.g., `assets/images/products/bowie-knife.jpg`). No file upload endpoint is in scope — images are placed manually.

5. **Admin category delete frontend guard.** Task 1.12 uses a cached product list to detect products belonging to the category. If the product list is large or stale, this check may be incomplete. For a POC this is acceptable; a production system would require a backend referential integrity check.

6. **`last_updated` on Inventory.** The requirements include a `last_updated` column. Task 1.2 sets this via SQLAlchemy `onupdate`. All `PUT /inventory/{product_id}` calls will refresh this timestamp automatically without explicit code in the router.

7. **No pagination.** The requirements list no pagination parameters on `GET /products` or `GET /categories`. Tasks 1.5 and 1.6 return full result sets. If the product catalogue grows beyond a few hundred items this will need revisiting.
