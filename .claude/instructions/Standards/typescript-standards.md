# TypeScript Coding Standards

Enterprise TypeScript for frontend: Angular, React, Vue, Node.js.

---

## 1. Type Safety
```typescript
// ❌ BAD
getItems(): any { }
save(data: any): any { }
function process(input: any) { }

// ✅ GOOD
getItems(): Observable<Product[]> { }
save(data: ProductRequest): Observable<Product> { }
function process(input: ProductRequest): ProcessResult { }
```

- Never use `any` — use `unknown` if type truly unknown
- Enable `strict: true`, `noImplicitAny`, `strictNullChecks` in tsconfig.json
- Use type guards with `unknown`

**Interfaces:**

```typescript
// Domain entity
export interface Product {
  id: number;
  name: string;
  category: string;
  price: number;
  inStock: boolean;
}

// Request DTO
export interface ProductRequest {
  name: string;
  category: string;
  price: number;
}

// Response DTO
export interface ProductResponse {
  id: number;
  name: string;
  categoryName: string;  // Often flat, not nested
  price: number;
}
```

- Use `interface` for data shapes, `type` for unions/intersections
- Never assume nested objects — verify API contract
- Place in `models/` or `types/` folder
- One interface per file for large models
- Use `readonly` when appropriate

---

## 2. Naming Conventions

```typescript
// Interfaces: PascalCase, no 'I' prefix
interface Product { }          // ✅
interface IProduct { }         // ❌

// Types: PascalCase
type ProductStatus = 'active' | 'inactive';

// Classes: PascalCase
class ProductService { }

// Methods and variables: camelCase
getProductById(id: number) { }
const totalPrice = 0;
let userName = '';

// Constants: UPPER_SNAKE_CASE
const MAX_RETRIES = 3;
const API_BASE_URL = 'https://api.example.com';

// Enums: PascalCase for enum, UPPER_SNAKE_CASE for values
enum OrderStatus {
  PENDING = 'PENDING',
  COMPLETED = 'COMPLETED',
  CANCELLED = 'CANCELLED',
}

// Files: kebab-case
// product.model.ts
// product.service.ts
// shopping-cart.component.ts
```

---

## 3. Functions and Methods
```typescript
// ❌ BAD — implicit return type
function calculateTotal(items) {
  return items.reduce((sum, item) => sum + item.price, 0);
}

// ✅ GOOD — explicit types
function calculateTotal(items: Product[]): number {
  return items.reduce((sum, item) => sum + item.price, 0);
}
```

**Arrow Functions:**
```typescript
// ✅ GOOD
const prices = products.map(p => p.price);
const activeProducts = products.filter(p => p.inStock);

// ✅ GOOD — multiline arrow function
const formatted = products.map(product => {
  return {
    id: product.id,
    displayName: product.name.toUpperCase(),
  };
});
```

**Async/Await:**
```typescript
// ❌ BAD
function loadData() {
  return fetch('/api/products')
    .then(res => res.json())
    .then(data => processData(data))
    .catch(err => handleError(err));
}

// ✅ GOOD
async function loadData(): Promise<Product[]> {
  try {
    const response = await fetch('/api/products');
    const data = await response.json();
    return processData(data);
  } catch (error) {
    handleError(error);
    throw error;
  }
}
```

---

## 4. Error Handling
```typescript
export class ValidationError extends Error {
  constructor(message: string, public field: string) {
    super(message);
    this.name = 'ValidationError';
  }
}

export class ApiError extends Error {
  constructor(message: string, public statusCode: number) {
    super(message);
    this.name = 'ApiError';
  }
}
```

**Typed Handling:**
```typescript
// ✅ GOOD
async function saveProduct(data: ProductRequest): Promise<Product> {
  try {
    const response = await api.post('/products', data);
    return response.data;
  } catch (error) {
    if (error instanceof ApiError && error.statusCode === 409) {
      throw new ValidationError('Product already exists', 'name');
    }
    throw error;
  }
}
```

---

## 5. Null and Undefined
```typescript
// ✅ GOOD
const userName = user?.profile?.name ?? 'Guest';
const price = product?.price ?? 0;

// ❌ BAD
const userName = user && user.profile && user.profile.name || 'Guest';
```

**Explicit Checks:**
```typescript
// ✅ GOOD
if (value !== null && value !== undefined) {
  process(value);
}

// ✅ GOOD — type guard
function isDefined<T>(value: T | null | undefined): value is T {
  return value !== null && value !== undefined;
}
```

---

## 6. Array and Object Operations
```typescript
// ✅ GOOD — immutable
const newItems = [...items, newItem];
const updatedUser = { ...user, name: 'New Name' };

// ❌ BAD — mutating
items.push(newItem);
user.name = 'New Name';
```

**Array Methods:**
```typescript
// ✅ GOOD
const activeProducts = products.filter(p => p.active);
const total = prices.reduce((sum, price) => sum + price, 0);
const hasExpensive = products.some(p => p.price > 1000);

// ❌ BAD
const activeProducts = [];
for (let i = 0; i < products.length; i++) {
  if (products[i].active) {
    activeProducts.push(products[i]);
  }
}
```

---

## 7. JSON Field Naming
```typescript
// ✅ GOOD
interface UserResponse {
  userId: number;
  userName: string;
  emailAddress: string;
  createdAt: string;
}

// ❌ BAD — snake_case
interface UserResponse {
  user_id: number;
  user_name: string;
}
```

- Frontend/backend must agree on camelCase for JSON
- Use serialization libraries if backend uses snake_case
- Document deviations in `CLAUDE.md` or API spec

---

## 8. Comments and Documentation
```typescript
/**
 * Calculates the total price including tax.
 * @param basePrice - The price before tax
 * @param taxRate - Tax rate as decimal (e.g., 0.2 for 20%)
 * @returns The final price including tax
 */
export function calculateTotalPrice(basePrice: number, taxRate: number): number {
  return basePrice * (1 + taxRate);
}
```

**No Explanatory Comments:**
```typescript
// ❌ BAD — comment explaining bad code
// Loop through products and check if price is greater than 1000
if (p.price > 1000) { }

// ✅ GOOD — self-documenting
if (isExpensiveProduct(product)) { }
```

---

## 9. Module Imports
```typescript
// 1. External libraries
import { Component, OnInit } from '@angular/core';
import { Observable } from 'rxjs';

// 2. Internal modules
import { Product } from '@/models/product.model';
import { ProductService } from '@/services/product.service';

// 3. Relative imports
import { formatPrice } from '../utils/formatters';
```

**Path Aliases:**
```typescript
// tsconfig.json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["src/*"],
      "@models/*": ["src/app/core/models/*"],
      "@services/*": ["src/app/core/services/*"]
    }
  }
}

// ✅ GOOD
import { Product } from '@models/product.model';

// ❌ BAD
import { Product } from '../../../core/models/product.model';
```

---

## 10. Standards Checklist

- [ ] No `any` — strong types everywhere
- [ ] Explicit return types on all functions
- [ ] Interfaces for data — one file per major entity
- [ ] camelCase for JSON — consistent API contracts
- [ ] Async/await over promise chains
- [ ] Immutable operations — spread operators, not mutations
- [ ] Optional chaining — `?.` and `??` for null safety
- [ ] JSDoc for public APIs — no inline comments
- [ ] Path aliases — avoid relative import hell
- [ ] Enable strict mode — `strict: true` in tsconfig.json
