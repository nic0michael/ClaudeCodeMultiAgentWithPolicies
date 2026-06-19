import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ProductService } from '../../services/product.service';
import { CategoryService } from '../../services/category.service';
import { InventoryService } from '../../services/inventory.service';
import { CartService } from '../../services/cart.service';
import { ProductResponse } from '../../models/product.model';
import { CategoryResponse } from '../../models/category.model';
import { ZarCurrencyPipe } from '../../pipes/zar-currency.pipe';
import { forkJoin } from 'rxjs';

@Component({
  selector: 'app-product-list',
  standalone: true,
  imports: [CommonModule, RouterLink, ZarCurrencyPipe],
  template: `
    <div class="product-list-page">
      <h1>Our Collection</h1>

      <!-- Category Filter -->
      <div class="category-filter">
        <button
          class="filter-btn"
          [class.active]="selectedCategoryId === null"
          (click)="filterByCategory(null)"
        >All</button>
        @for (cat of categories; track cat.id) {
          <button
            class="filter-btn"
            [class.active]="selectedCategoryId === cat.id"
            (click)="filterByCategory(cat.id)"
          >{{ cat.name }}</button>
        }
      </div>

      <!-- Loading -->
      @if (loading) {
        <div class="loading">Loading products...</div>
      }

      <!-- Error -->
      @if (error) {
        <div class="error">{{ error }}</div>
      }

      <!-- Product Grid -->
      <div class="product-grid">
        @for (product of products; track product.id) {
          <div class="product-card">
            <a [routerLink]="['/products', product.id]" class="product-image-link">
              <img
                [src]="product.image_url"
                [alt]="product.name"
                class="product-image"
                (error)="onImageError($event)"
              />
            </a>
            <div class="product-info">
              <a [routerLink]="['/products', product.id]" class="product-name-link">
                <h3 class="product-name">{{ product.name }}</h3>
              </a>
              @if (product.material) {
                <p class="product-material">{{ product.material }}</p>
              }
              <p class="product-price">{{ product.price | zarCurrency }}</p>
              <div class="product-actions">
                @if (getStock(product.id) > 0) {
                  <span class="badge in-stock">In Stock</span>
                  <button class="btn add-to-cart" (click)="addToCart(product)">Add to Cart</button>
                } @else {
                  <span class="badge out-of-stock">Out of Stock</span>
                  <button class="btn add-to-cart" disabled>Add to Cart</button>
                }
              </div>
            </div>
          </div>
        }
      </div>
    </div>
  `,
  styles: [`
    .product-list-page { padding: 2rem; max-width: 1200px; margin: 0 auto; }
    h1 { text-align: center; color: #1a1a2e; margin-bottom: 1.5rem; }
    .category-filter { display: flex; gap: 0.5rem; justify-content: center; margin-bottom: 2rem; flex-wrap: wrap; }
    .filter-btn {
      padding: 0.5rem 1.2rem; border: 2px solid #1a1a2e; background: #fff;
      color: #1a1a2e; border-radius: 20px; cursor: pointer; font-size: 0.9rem;
      transition: all 0.2s;
    }
    .filter-btn.active, .filter-btn:hover { background: #1a1a2e; color: #e0c068; }
    .product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1.5rem; }
    .product-card {
      border: 1px solid #ddd; border-radius: 8px; overflow: hidden;
      background: #fff; box-shadow: 0 2px 8px rgba(0,0,0,0.1); transition: transform 0.2s;
    }
    .product-card:hover { transform: translateY(-4px); }
    .product-image-link { display: block; }
    .product-image { width: 100%; height: 220px; object-fit: cover; }
    .product-info { padding: 1rem; }
    .product-name-link { text-decoration: none; color: inherit; }
    .product-name { margin: 0 0 0.5rem; font-size: 1.1rem; color: #1a1a2e; }
    .product-material { color: #666; font-size: 0.85rem; margin: 0 0 0.5rem; }
    .product-price { font-size: 1.2rem; font-weight: bold; color: #2c3e50; margin: 0 0 0.75rem; }
    .product-actions { display: flex; align-items: center; gap: 0.75rem; }
    .badge {
      padding: 0.25rem 0.6rem; border-radius: 12px; font-size: 0.75rem; font-weight: bold;
    }
    .in-stock { background: #d4edda; color: #155724; }
    .out-of-stock { background: #f8d7da; color: #721c24; }
    .btn {
      padding: 0.5rem 1rem; border: none; border-radius: 4px; cursor: pointer;
      font-size: 0.9rem; transition: background 0.2s;
    }
    .add-to-cart { background: #1a1a2e; color: #e0c068; }
    .add-to-cart:hover:not(:disabled) { background: #2a2a4e; }
    .add-to-cart:disabled { background: #ccc; color: #666; cursor: not-allowed; }
    .loading, .error { text-align: center; padding: 2rem; font-size: 1.1rem; }
    .error { color: #e74c3c; }
  `]
})
export class ProductListComponent implements OnInit {
  private productService = inject(ProductService);
  private categoryService = inject(CategoryService);
  private inventoryService = inject(InventoryService);
  private cartService = inject(CartService);

  products: ProductResponse[] = [];
  categories: CategoryResponse[] = [];
  inventoryMap: Map<number, number> = new Map();
  selectedCategoryId: number | null = null;
  loading = false;
  error: string | null = null;

  ngOnInit(): void {
    this.categoryService.getCategories().subscribe({
      next: cats => this.categories = cats,
      error: () => {}
    });
    this.loadProducts();
  }

  filterByCategory(categoryId: number | null): void {
    this.selectedCategoryId = categoryId;
    this.loadProducts();
  }

  loadProducts(): void {
    this.loading = true;
    this.error = null;
    const categoryId = this.selectedCategoryId ?? undefined;
    this.productService.getProducts(categoryId).subscribe({
      next: products => {
        this.products = products;
        this.loadInventory(products);
        this.loading = false;
      },
      error: () => {
        this.error = 'Failed to load products. Please try again.';
        this.loading = false;
      }
    });
  }

  private loadInventory(products: ProductResponse[]): void {
    if (products.length === 0) return;
    const requests = products.map(p => this.inventoryService.getInventory(p.id));
    forkJoin(requests).subscribe({
      next: inventories => {
        this.inventoryMap.clear();
        inventories.forEach(inv => {
          this.inventoryMap.set(inv.product_id, inv.quantity_available);
        });
      },
      error: () => {}
    });
  }

  getStock(productId: number): number {
    return this.inventoryMap.get(productId) ?? 0;
  }

  addToCart(product: ProductResponse): void {
    this.cartService.addToCart(product);
  }

  onImageError(event: Event): void {
    const img = event.target as HTMLImageElement;
    img.style.display = 'none';
  }
}
