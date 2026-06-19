import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { CartService, CartItem } from '../../services/cart.service';
import { ZarCurrencyPipe } from '../../pipes/zar-currency.pipe';
import { AsyncPipe } from '@angular/common';

@Component({
  selector: 'app-cart',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule, ZarCurrencyPipe, AsyncPipe],
  template: `
    <div class="cart-page">
      <h1>Shopping Cart</h1>
      @if (cartItems$ | async; as items) {
        @if (items.length === 0) {
          <div class="empty-cart">
            <p>Your cart is empty.</p>
            <a routerLink="/" class="btn shop-btn">Continue Shopping</a>
          </div>
        } @else {
          <div class="cart-items">
            <table class="cart-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Price</th>
                  <th>Quantity</th>
                  <th>Total</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                @for (item of items; track item.product.id) {
                  <tr>
                    <td class="product-cell">
                      <img [src]="item.product.image_url" [alt]="item.product.name" class="cart-thumb" (error)="onImageError($event)" />
                      <span>{{ item.product.name }}</span>
                    </td>
                    <td>{{ item.product.price | zarCurrency }}</td>
                    <td>
                      <div class="qty-control">
                        <button class="qty-btn" (click)="decrementQty(item)">-</button>
                        <input
                          type="number"
                          [ngModel]="item.quantity"
                          (ngModelChange)="updateQty(item.product.id, $event)"
                          min="1"
                          max="99"
                          class="qty-input"
                        />
                        <button class="qty-btn" (click)="incrementQty(item)">+</button>
                      </div>
                    </td>
                    <td class="line-total">{{ item.product.price * item.quantity | zarCurrency }}</td>
                    <td>
                      <button class="btn remove-btn" (click)="remove(item.product.id)">Remove</button>
                    </td>
                  </tr>
                }
              </tbody>
            </table>
            <div class="cart-summary">
              <div class="total-row">
                <span class="total-label">Grand Total:</span>
                <span class="total-value">{{ total$ | async | zarCurrency }}</span>
              </div>
              <div class="cart-actions">
                <a routerLink="/" class="btn shop-btn">Continue Shopping</a>
                <a routerLink="/checkout" class="btn checkout-btn">Proceed to Checkout</a>
              </div>
            </div>
          </div>
        }
      }
    </div>
  `,
  styles: [`
    .cart-page { padding: 2rem; max-width: 1000px; margin: 0 auto; }
    h1 { color: #1a1a2e; margin-bottom: 1.5rem; }
    .empty-cart { text-align: center; padding: 3rem; }
    .empty-cart p { font-size: 1.2rem; color: #666; margin-bottom: 1rem; }
    .cart-table { width: 100%; border-collapse: collapse; }
    .cart-table th { text-align: left; padding: 0.75rem; border-bottom: 2px solid #1a1a2e; color: #1a1a2e; }
    .cart-table td { padding: 0.75rem; border-bottom: 1px solid #eee; vertical-align: middle; }
    .product-cell { display: flex; align-items: center; gap: 0.75rem; }
    .cart-thumb { width: 60px; height: 60px; object-fit: cover; border-radius: 4px; }
    .qty-control { display: flex; align-items: center; gap: 0.25rem; }
    .qty-btn { width: 30px; height: 30px; border: 1px solid #ccc; background: #f5f5f5; cursor: pointer; font-size: 1rem; border-radius: 4px; }
    .qty-input { width: 50px; text-align: center; border: 1px solid #ccc; border-radius: 4px; padding: 0.25rem; }
    .line-total { font-weight: bold; }
    .btn { padding: 0.6rem 1.2rem; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; font-size: 0.9rem; }
    .remove-btn { background: #e74c3c; color: #fff; }
    .remove-btn:hover { background: #c0392b; }
    .shop-btn { background: #6c757d; color: #fff; }
    .shop-btn:hover { background: #5a6268; }
    .checkout-btn { background: #1a1a2e; color: #e0c068; }
    .checkout-btn:hover { background: #2a2a4e; }
    .cart-summary { margin-top: 2rem; text-align: right; }
    .total-row { font-size: 1.4rem; margin-bottom: 1rem; }
    .total-label { margin-right: 1rem; }
    .total-value { font-weight: bold; color: #1a1a2e; }
    .cart-actions { display: flex; gap: 1rem; justify-content: flex-end; }
  `]
})
export class CartComponent {
  private cartService = inject(CartService);
  cartItems$ = this.cartService.cartItems$;
  total$ = this.cartService.total$;

  updateQty(productId: number, qty: number): void {
    this.cartService.updateQuantity(productId, qty);
  }

  incrementQty(item: CartItem): void {
    this.cartService.updateQuantity(item.product.id, item.quantity + 1);
  }

  decrementQty(item: CartItem): void {
    this.cartService.updateQuantity(item.product.id, item.quantity - 1);
  }

  remove(productId: number): void {
    this.cartService.removeFromCart(productId);
  }

  onImageError(event: Event): void {
    const img = event.target as HTMLImageElement;
    img.src = 'assets/images/placeholder.png';
  }
}
