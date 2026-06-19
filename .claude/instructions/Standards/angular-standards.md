# Angular Standards

Angular 19+ with standalone components, TypeScript, reactive programming.

---

## 1. Architecture

**Angular 19 Standalone:**
- No NgModule — all components standalone
- Providers in `app.config.ts`
- Each component declares `imports: []`

---

## 2. Project Structure

```
src/app/
├── core/                          # Singletons (providedIn: 'root')
│   ├── models/                    # Domain interfaces
│   ├── services/                  # Business logic
│   ├── interceptors/
│   │   └── auth.interceptor.ts    # Functional HttpInterceptorFn
│   └── guards/
│       └── auth.guard.ts          # Functional CanActivateFn
├── features/                      # One folder per screen/domain
│   ├── auth/login/
│   ├── dashboard/
│   └── products/
├── shared/                        # Reusable (2+ features)
│   └── nav/nav.component.ts
├── app.config.ts                  # App configuration
├── app.routes.ts                  # Routes
└── app.component.ts               # Root component
```

**Rules:**
- **core/** — Singletons, models, guards, interceptors
- **features/** — One folder per screen, standalone components
- **shared/** — Only truly reusable components (2+ features)
- No shared module barrels

---

## 3. Component Standards

```typescript
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';

@Component({
  selector: 'app-products',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './products.component.html',
  styleUrl: './products.component.scss',
})
export class ProductsComponent implements OnInit {
  products: Product[] = [];
  loading = true;
  error: string | null = null;

  constructor(private productService: ProductService) {}

  ngOnInit(): void {
    this.loadProducts();
  }

  private loadProducts(): void {
    this.loading = true;
    this.productService.findAll().subscribe({
      next: (data) => { this.products = data; this.loading = false; },
      error: (err) => { this.error = 'Failed to load products'; this.loading = false; },
    });
  }

  deleteProduct(id: number): void {
    this.productService.delete(id).subscribe({
      next: () => this.loadProducts(),
      error: (err) => console.error('Delete failed', err),
    });
  }
}
```

**Rules:**
1. Always `standalone: true`
2. List all modules in `imports: []`
3. Constructor: DI only; `ngOnInit`: initialization, subscriptions
4. Never subscribe in constructor
5. Keep components thin — delegate to services
6. Handle `loading` and `error` states
7. `private` for non-template methods
8. File naming: `product-list.component.ts`, `.html`, `.scss`

---

## 4. Template Control Flow (Angular 17+)

```html
<!-- @if instead of *ngIf -->
@if (loading) {
  <mat-spinner></mat-spinner>
}

@if (products.length > 0) {
  <table mat-table [dataSource]="products"></table>
} @else {
  <p>No products found.</p>
}

<!-- @for instead of *ngFor -->
@for (product of products; track product.id) {
  <div class="product-card">
    <h3>{{ product.name }}</h3>
    <p>{{ product.price | currency }}</p>
  </div>
}

<!-- @switch instead of *ngSwitch -->
@switch (status) {
  @case ('pending') { <span class="badge badge-warning">Pending</span> }
  @case ('approved') { <span class="badge badge-success">Approved</span> }
  @default { <span class="badge badge-secondary">Unknown</span> }
}
```

**Rules:**
1. Use `@if`, `@for`, `@switch` (Angular 17+)
2. Always use `track` in `@for` — `track product.id`
3. Handle empty states with `@else` or `@empty`
4. Avoid complex logic — move to component/pipe

---

## 5. Reactive Forms

```typescript
import { Component } from '@angular/core';
import { FormBuilder, FormGroup, Validators, ReactiveFormsModule } from '@angular/forms';

@Component({
  selector: 'app-product-form',
  standalone: true,
  imports: [ReactiveFormsModule, CommonModule],
  templateUrl: './product-form.component.html',
})
export class ProductFormComponent {
  form: FormGroup;

  constructor(private fb: FormBuilder, private service: ProductService) {
    this.form = this.fb.group({
      name: ['', [Validators.required, Validators.maxLength(200)]],
      category: ['', Validators.required],
      price: [0, [Validators.required, Validators.min(0)]],
    });
  }

  onSubmit(): void {
    if (this.form.invalid) return;
    const request: ProductRequest = this.form.value;
    this.service.create(request).subscribe({
      next: () => this.form.reset(),
      error: (err) => console.error('Save failed', err),
    });
  }
}
```

**Template:**
```html
<form [formGroup]="form" (ngSubmit)="onSubmit()">
  <mat-form-field>
    <mat-label>Product Name</mat-label>
    <input matInput formControlName="name" />
    @if (form.get('name')?.hasError('required')) {
      <mat-error>Name is required</mat-error>
    }
  </mat-form-field>

  <button mat-raised-button color="primary" type="submit" [disabled]="form.invalid">
    Save
  </button>
</form>
```

**Rules:**
1. Reactive Forms only — never `ngModel` for complex forms
2. Use `FormBuilder` to create forms
3. Define validators in component
4. Use `FormGroup<MyFormType>` when possible
5. Show validation errors in template

---

## 6. RxJS and Reactive Programming

```typescript
import { Component } from '@angular/core';
import { Observable, combineLatest, switchMap, takeUntilDestroyed } from 'rxjs';

@Component({
  selector: 'app-product-list',
  standalone: true,
  templateUrl: './product-list.component.html',
})
export class ProductListComponent {
  products$: Observable<Product[]>;
  categories$: Observable<Category[]>;

  constructor(
    private productService: ProductService,
    private categoryService: CategoryService
  ) {
    this.products$ = this.productService.findAll().pipe(takeUntilDestroyed());
    this.categories$ = this.categoryService.findAll().pipe(takeUntilDestroyed());
  }
}
```

**Template:**
```html
@if (products$ | async; as products) {
  @for (product of products; track product.id) {
    <div>{{ product.name }}</div>
  }
}
```

**Rules:**
1. Use async pipe — never subscribe manually unless necessary
2. `takeUntilDestroyed()` — automatic cleanup (Angular 16+)
3. Operators: `switchMap` (cancel previous), `combineLatest` (multiple observables), `map` (transform), `filter` (filter values)
4. Avoid nested subscriptions — use RxJS operators

```typescript
// ❌ BAD — nested subscriptions
this.userService.getUser().subscribe(user => {
  this.orderService.getOrders(user.id).subscribe(orders => {});
});

// ✅ GOOD — use switchMap
this.userService.getUser().pipe(
  switchMap(user => this.orderService.getOrders(user.id))
).subscribe(orders => {});
```

---

## 7. Services

```typescript
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '@environments/environment';

@Injectable({ providedIn: 'root' })
export class ProductService {
  private readonly API_URL = `${environment.apiUrl}/api/v1/products`;

  constructor(private http: HttpClient) {}

  findAll(): Observable<Product[]> {
    return this.http.get<Product[]>(this.API_URL);
  }

  findById(id: number): Observable<Product> {
    return this.http.get<Product>(`${this.API_URL}/${id}`);
  }

  create(request: ProductRequest): Observable<Product> {
    return this.http.post<Product>(this.API_URL, request);
  }

  update(id: number, request: ProductRequest): Observable<Product> {
    return this.http.put<Product>(`${this.API_URL}/${id}`, request);
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.API_URL}/${id}`);
  }
}
```

**Rules:**
1. `@Injectable({ providedIn: 'root' })` for singletons
2. Always type HTTP: `http.get<Product[]>`
3. Define interfaces for all API responses
4. Use `environment.apiUrl` — never hardcode URLs
5. Services return Observables, components subscribe/async pipe

---

## 8. Routing

```typescript
// app.routes.ts
import { Routes } from '@angular/router';
import { authGuard } from '@core/guards/auth.guard';

export const routes: Routes = [
  { path: '', redirectTo: '/dashboard', pathMatch: 'full' },
  { path: 'login', loadComponent: () => import('./features/auth/login/login.component').then(m => m.LoginComponent) },
  {
    path: 'dashboard',
    loadComponent: () => import('./features/dashboard/dashboard.component').then(m => m.DashboardComponent),
    canActivate: [authGuard]
  },
  {
    path: 'products',
    loadChildren: () => import('./features/products/products.routes').then(m => m.PRODUCT_ROUTES)
  },
  { path: '**', redirectTo: '/dashboard' }
];
```

**Rules:**
1. Use `loadComponent` for lazy loading standalone components
2. Use `loadChildren` for feature route modules
3. Use functional guards (`authGuard`), not class-based
4. Apply `canActivate` for route protection
5. Use `ActivatedRoute` to access params

---

## 9. Angular Material

```typescript
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

@Component({
  selector: 'app-example',
  standalone: true,
  imports: [MatTableModule, MatButtonModule, MatFormFieldModule, MatInputModule],
  // ...
})
```

**Rules:**
1. Import per component — no shared Material module
2. Granular imports — specific modules, not entire `MatModule`
3. Configure theme in `styles.scss`

---

## 10. Best Practices Summary

1. **Standalone components** — No NgModule, declare imports per component
2. **Reactive forms** — Never `ngModel` for complex forms
3. **Async pipe** — Prefer over manual subscriptions
4. **takeUntilDestroyed()** — Automatic cleanup
5. **RxJS operators** — Use `switchMap`, `combineLatest`, not nested subscriptions
6. **Lazy loading** — Use `loadComponent` and `loadChildren`
7. **Type safety** — Strong types on HTTP requests and form controls
8. **Component structure** — Thin components, delegate to services
9. **New control flow** — Use `@if`, `@for`, `@switch` (Angular 17+)
10. **Environment variables** — Never hardcode API URLs or secrets
