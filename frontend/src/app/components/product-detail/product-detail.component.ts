import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ProductService } from '../../services/product.service';
import { InventoryService } from '../../services/inventory.service';
import { CartService } from '../../services/cart.service';
import { ProductResponse } from '../../models/product.model';
import { ZarCurrencyPipe } from '../../pipes/zar-currency.pipe';

@Component({
  selector: 'app-product-detail',
  standalone: true,
  imports: [CommonModule, RouterLink, ZarCurrencyPipe],
  template: `
    <div class="product-detail-page">
      @if (loading) {
        <div class="loading">Loading product...</div>
      }
      @if (error) {
        <div class="error">{{ error }}</div>
      }
      @if (product) {
        <div class="back-link">
          <a routerLink="/">Back to Shop</a>
        </div>
        <div class="product-detail">
          <div class="product-image-container">
            <img
              [src]="product.image_url"
              [alt]="product.name"
              class="product-image"
              (error)="onImageError($event)"
            />
          </div>
          <div class="product-info">
            <h1>{{ product.name }}</h1>
            @if (product.material) {
              <p class="material">{{ product.material }}</p>
            }
            <p class="price">{{ product.price | zarCurrency }}</p>
            @if (product.description) {
              <p class="description">{{ product.description }}</p>
            }
            <div class="stock-actions">
              @if (quantityAvailable > 0) {
                <span class="badge in-stock">In Stock ({{ quantityAvailable }})</span>
                <button class="btn add-to-cart" (click)="addToCart()">Add to Cart</button>
              } @else {
                <span class="badge out-of-stock">Out of Stock</span>
                <button class="btn add-to-cart" disabled>Add to Cart</button>
              }
            </div>
            @if (addedToCart) {
              <p class="added-msg">Added to cart!</p>
            }
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .product-detail-page { padding: 2rem; max-width: 1000px; margin: 0 auto; }
    .back-link { margin-bottom: 1.5rem; }
    .back-link a { color: #1a1a2e; text-decoration: none; }
    .back-link a:hover { text-decoration: underline; }
    .product-detail { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    .product-image-container { border-radius: 8px; overflow: hidden; }
    .product-image { width: 100%; height: auto; display: block; }
    .product-info h1 { margin: 0 0 0.5rem; color: #1a1a2e; }
    .material { color: #666; font-size: 0.9rem; margin: 0 0 1rem; }
    .price { font-size: 1.6rem; font-weight: bold; color: #2c3e50; margin: 0 0 1rem; }
    .description { color: #444; line-height: 1.6; margin: 0 0 1.5rem; }
    .stock-actions { display: flex; align-items: center; gap: 1rem; }
    .badge { padding: 0.3rem 0.8rem; border-radius: 12px; font-size: 0.85rem; font-weight: bold; }
    .in-stock { background: #d4edda; color: #155724; }
    .out-of-stock { background: #f8d7da; color: #721c24; }
    .btn { padding: 0.6rem 1.2rem; border: none; border-radius: 4px; cursor: pointer; font-size: 1rem; }
    .add-to-cart { background: #1a1a2e; color: #e0c068; }
    .add-to-cart:hover:not(:disabled) { background: #2a2a4e; }
    .add-to-cart:disabled { background: #ccc; color: #666; cursor: not-allowed; }
    .added-msg { color: #155724; margin-top: 0.5rem; }
    .loading, .error { text-align: center; padding: 2rem; }
    .error { color: #e74c3c; }
  `]
})
export class ProductDetailComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private productService = inject(ProductService);
  private inventoryService = inject(InventoryService);
  private cartService = inject(CartService);

  product: ProductResponse | null = null;
  quantityAvailable = 0;
  loading = false;
  error: string | null = null;
  addedToCart = false;

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.loading = true;
    this.productService.getProduct(id).subscribe({
      next: product => {
        this.product = product;
        this.loading = false;
        this.inventoryService.getInventory(product.id).subscribe({
          next: inv => this.quantityAvailable = inv.quantity_available,
          error: () => this.quantityAvailable = 0
        });
      },
      error: () => {
        this.error = 'Product not found.';
        this.loading = false;
      }
    });
  }

  addToCart(): void {
    if (this.product) {
      this.cartService.addToCart(this.product);
      this.addedToCart = true;
      setTimeout(() => this.addedToCart = false, 2000);
    }
  }

  onImageError(event: Event): void {
    const img = event.target as HTMLImageElement;
    img.style.display = 'none';
  }
}
