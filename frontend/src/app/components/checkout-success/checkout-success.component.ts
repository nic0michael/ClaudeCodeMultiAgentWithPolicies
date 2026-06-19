import { Component, inject } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';

@Component({
  selector: 'app-checkout-success',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="success-page">
      <div class="success-card">
        <div class="success-icon">&#10003;</div>
        <h1>Order Placed Successfully!</h1>
        <p class="thank-you">Thank you{{ customerName ? ', ' + customerName : '' }}! Your order has been received.</p>
        <p class="info">A confirmation email will be sent shortly.</p>
        <a routerLink="/" class="btn continue-btn">Continue Shopping</a>
      </div>
    </div>
  `,
  styles: [`
    .success-page { padding: 4rem 2rem; display: flex; justify-content: center; }
    .success-card { text-align: center; max-width: 500px; padding: 3rem; background: #fff; border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.1); }
    .success-icon { font-size: 4rem; color: #27ae60; margin-bottom: 1rem; }
    h1 { color: #1a1a2e; margin-bottom: 1rem; }
    .thank-you { font-size: 1.1rem; color: #333; margin-bottom: 0.5rem; }
    .info { color: #666; margin-bottom: 2rem; }
    .btn { padding: 0.75rem 1.5rem; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; font-size: 1rem; }
    .continue-btn { background: #1a1a2e; color: #e0c068; }
    .continue-btn:hover { background: #2a2a4e; }
  `]
})
export class CheckoutSuccessComponent {
  private route = inject(ActivatedRoute);
  customerName = '';

  constructor() {
    this.customerName = this.route.snapshot.queryParamMap.get('name') || '';
  }
}
