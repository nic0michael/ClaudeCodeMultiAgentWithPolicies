import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, map } from 'rxjs';
import { ProductResponse } from '../models/product.model';

export interface CartItem {
  product: ProductResponse;
  quantity: number;
}

@Injectable({ providedIn: 'root' })
export class CartService {
  private cartItemsSubject = new BehaviorSubject<CartItem[]>([]);
  cartItems$: Observable<CartItem[]> = this.cartItemsSubject.asObservable();

  total$: Observable<number> = this.cartItems$.pipe(
    map(items => items.reduce((sum, item) => sum + item.product.price * item.quantity, 0))
  );

  cartCount$: Observable<number> = this.cartItems$.pipe(
    map(items => items.reduce((count, item) => count + item.quantity, 0))
  );

  addToCart(product: ProductResponse): void {
    const items = [...this.cartItemsSubject.value];
    const existing = items.find(item => item.product.id === product.id);
    if (existing) {
      if (existing.quantity < 99) {
        existing.quantity++;
      }
    } else {
      items.push({ product, quantity: 1 });
    }
    this.cartItemsSubject.next(items);
  }

  removeFromCart(productId: number): void {
    const items = this.cartItemsSubject.value.filter(item => item.product.id !== productId);
    this.cartItemsSubject.next(items);
  }

  updateQuantity(productId: number, quantity: number): void {
    const items = [...this.cartItemsSubject.value];
    const item = items.find(i => i.product.id === productId);
    if (item) {
      item.quantity = Math.max(1, Math.min(99, quantity));
    }
    this.cartItemsSubject.next(items);
  }

  clearCart(): void {
    this.cartItemsSubject.next([]);
  }
}
