import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <div class="admin-page">
      <h1>Admin Dashboard</h1>
      <nav class="admin-tabs">
        <a routerLink="products" routerLinkActive="active" class="tab-link">Products</a>
        <a routerLink="inventory" routerLinkActive="active" class="tab-link">Inventory</a>
        <a routerLink="categories" routerLinkActive="active" class="tab-link">Categories</a>
      </nav>
      <div class="admin-content">
        <router-outlet></router-outlet>
      </div>
    </div>
  `,
  styles: [`
    .admin-page { padding: 2rem; max-width: 1200px; margin: 0 auto; }
    h1 { color: #1a1a2e; margin-bottom: 1rem; }
    .admin-tabs { display: flex; gap: 0; border-bottom: 2px solid #1a1a2e; margin-bottom: 1.5rem; }
    .tab-link {
      padding: 0.75rem 1.5rem; text-decoration: none; color: #666;
      border: 2px solid transparent; border-bottom: none; border-radius: 4px 4px 0 0;
      margin-bottom: -2px; transition: all 0.2s;
    }
    .tab-link:hover { color: #1a1a2e; background: #f5f5f5; }
    .tab-link.active { color: #1a1a2e; background: #fff; border-color: #1a1a2e; font-weight: bold; }
    .admin-content { min-height: 400px; }
  `]
})
export class AdminComponent {}
