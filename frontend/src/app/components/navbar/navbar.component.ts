import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { AsyncPipe } from '@angular/common';
import { CartService } from '../../services/cart.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [RouterLink, AsyncPipe],
  template: `
    <nav class="navbar">
      <div class="navbar-brand">
        <a routerLink="/" class="brand-link">Damascus Dagger Shop</a>
      </div>
      <div class="navbar-links">
        <a routerLink="/" class="nav-link">Shop</a>
        <a routerLink="/cart" class="nav-link cart-link">
          Cart
          @if (cartCount$ | async; as count) {
            <span class="cart-badge">{{ count }}</span>
          }
        </a>
        <a routerLink="/admin" class="nav-link admin-link">Admin</a>
      </div>
    </nav>
  `,
  styles: [`
    .navbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 1rem 2rem;
      background-color: #1a1a2e;
      color: #fff;
      box-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    .brand-link {
      color: #e0c068;
      text-decoration: none;
      font-size: 1.4rem;
      font-weight: bold;
    }
    .navbar-links {
      display: flex;
      gap: 1.5rem;
      align-items: center;
    }
    .nav-link {
      color: #ccc;
      text-decoration: none;
      font-size: 1rem;
      transition: color 0.2s;
    }
    .nav-link:hover {
      color: #e0c068;
    }
    .cart-link {
      position: relative;
    }
    .cart-badge {
      background: #e74c3c;
      color: #fff;
      border-radius: 50%;
      padding: 2px 7px;
      font-size: 0.75rem;
      margin-left: 4px;
      font-weight: bold;
    }
    .admin-link {
      color: #aaa;
      font-size: 0.9rem;
    }
  `]
})
export class NavbarComponent {
  private cartService = inject(CartService);
  cartCount$ = this.cartService.cartCount$;
}
