# project requirements
## project description
We want an ebusiness to sell Knifes,Daggers, and Swords called "Damascus Dagger Shop"
We stock pocket Knifes, Daggers like : The Bowie Knifes, Gurkha Kukri Knifes words like : Japanese Katana, Sabres 
These made from tempered Steel, or Damascus Steel except the Swords
This is an empty project it needs to be built from scratch
This document is the source for truth
Use a suitable SubAgent to create tasks from this and identify the Phases
Then schedule the other subagents to build this project from the tasks

## building this project 
We want to use multiple Agents running **in parallel**:
- **Agent 1 — Database**: Build SQLite schema, ORM models, seed data
- **Agent 2 — Backend**: Build Python FastAPI with Swagger, wired to the DB
- **Agent 3 — Frontend**: Build Angular storefront, cart, and checkout

All three agents launch simultaneously. They share a pre-written API contract file (`contracts/openapi.yaml`) so the frontend and backend can be built independently without waiting on each other.

## Agent Identified Requirements

### Authentication & User Management
- **No user authentication** - guest checkout only
- No login, no user accounts, no order history

### Product Catalog
- **Categories**: Products organized into categories (Pocket Knives, Daggers, Swords)
  - Separate categories table
  - Category-based filtering/browsing capability
- **Images**: Single image per product (one image URL field)
- **Materials**: Simple text field on product (e.g., "Tempered Steel", "Damascus Steel")
  - No separate materials table or material filtering

### Inventory Management
- **Inventory table required** with stock levels
- **Manual inventory updates** - admin can add/edit inventory
- **No automatic deduction** - checkout does not reduce inventory counts
- Display stock availability to customers

### Shopping Cart & Checkout
- **Mock checkout process** - simulates order completion but does not persist orders
- **Simple checkout form**: Collect customer name and email only
- **No shipping**: No address collection, no shipping cost calculation
- **No payment integration**: No real payment gateway (Stripe, PayPal, etc.)
- Cart functionality: add/remove items, update quantities, view cart total

### Database Schema (SQLite)
- **Products** table: id, name, description, price, material, image_url, category_id, created_at
- **Categories** table: id, name, description
- **Inventory** table: id, product_id, quantity_available, last_updated

### API Requirements
- RESTful API with FastAPI
- Automatic Swagger/OpenAPI documentation
- CORS enabled for Angular frontend
- Endpoints needed:
  - GET /products (with optional category filter)
  - GET /products/{id}
  - GET /categories
  - POST /checkout (mock - validates data but doesn't persist)
  - GET /inventory/{product_id}
  - PUT /inventory/{product_id} (admin update stock)

### Frontend Requirements (Angular)
- Product listing page with category filters
- Product detail page
- Shopping cart (client-side state management)
- Checkout form (name, email, order summary)
- Mock success confirmation page
- Responsive design

### Validation Rules
- **Email**: Valid email format required (regex validation)
- **Name**: Required, 2-100 characters, letters/spaces only
- **Price**: Decimal values only, min 0.01, max 999999.99
- **Quantity in cart**: Integer, min 1, max 99 per product
- **Product name**: Required, 3-200 characters
- **Category**: Must exist in categories table (foreign key)
- **Inventory quantity**: Integer, min 0, max 9999
- **Description**: Optional, max 1000 characters
- **Material**: Optional, max 50 characters
- **Image URL**: Required, valid file path format

### Images & Assets
- **Storage**: Local folder `frontend/src/assets/images/products/`
- **Format**: PNG or JPG, recommended 800x800px
- **Naming convention**: `{product-id}.png` or `{product-slug}.jpg`
- **Fallback**: Display placeholder image if product image not found

### Currency & Pricing
- **Currency**: ZAR (South African Rand) only
- **Display format**: R 1,299.99 (with thousands separator)
- **Decimal places**: 2 decimal places always shown
- **Symbol**: "R" prefix with space

### Error Handling
- **Product not found**: Exclude from storefront display (filter out in query)
- **Category not found**: Return 404 with message
- **Invalid inventory update**: Return 400 with validation error
- **Out of stock**: Display "Out of Stock" badge, disable "Add to Cart" button
- **Empty cart checkout**: Disable checkout button, show message

### Admin Configuration Tab
- **Location**: Separate admin section in Angular app (`/admin` route)
- **Features**:
  - View all products in table format
  - Add new product (form with all fields)
  - Edit existing product (inline or modal)
  - Update inventory levels (quantity field per product)
  - Add/edit/delete categories
- **No authentication required** (POC - open access)
- **UI**: Simple table-based interface with edit/delete actions

### Non-Functional Requirements
- **Note**: NFRs are minimal - this is a POC/proof-of-concept project
- **Browser support**: Modern browsers only (Chrome, Firefox, Edge latest)
- **Performance**: No specific targets, standard development mode acceptable
- **Accessibility**: Basic HTML semantics, no WCAG compliance required

### Testing Requirements
- **Frontend (Angular)**:
  - Unit tests for components using Jasmine/Karma
  - Test cart logic, form validation, category filtering
  - Minimum coverage: critical paths (add to cart, checkout form)
  
- **Backend (FastAPI)**:
  - Unit tests using pytest
  - Test all API endpoints (GET, POST, PUT)
  - Test validation logic and error responses
  - Minimum coverage: all endpoint handlers
  
- **API Testing**:
  - Swagger UI for manual REST API testing
  - Interactive testing of all endpoints via Swagger
  - Example requests/responses documented in Swagger

### Development Workflow
- Pre-written OpenAPI contract (`contracts/openapi.yaml`) created first
- Three agents work in parallel:
  1. Database agent: schema, models, seed data
  2. Backend agent: FastAPI implementation
  3. Frontend agent: Angular storefront
- All agents share the contract as source of truth

### Startup & Shutdown Scripts
- **`start.sh`** — shell script in project root that:
  - Seeds the database (`python backend/seed.py`) if `backend/shop.db` does not exist
  - Starts the FastAPI backend (`uvicorn backend.app.main:app --reload --port 8000`) in the background
  - Starts the Angular frontend (`ng serve`) in the background
  - Prints the URLs: `http://localhost:8000/docs` and `http://localhost:4200`
- **`stop.sh`** — shell script in project root that:
  - Kills the uvicorn process
  - Kills the ng serve process
  - Prints confirmation that both services have stopped
- Both scripts must be executable (`chmod +x`)
- Target shell: bash (compatible with Git Bash on Windows)
