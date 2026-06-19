import { Component, inject, OnInit } from '@angular/core';
import { CommonModule, AsyncPipe } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { CartService, CartItem } from '../../services/cart.service';
import { CheckoutService } from '../../services/checkout.service';
import { ZarCurrencyPipe } from '../../pipes/zar-currency.pipe';

@Component({
  selector: 'app-checkout',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink, ZarCurrencyPipe, AsyncPipe],
  template: `
    <div class="checkout-page">
      <h1>Checkout</h1>

      @if (cartItems$ | async; as items) {
        @if (items.length === 0) {
          <div class="empty-cart">
            <p>Your cart is empty. Add items before checking out.</p>
            <a routerLink="/" class="btn shop-btn">Continue Shopping</a>
          </div>
        } @else {
          <div class="checkout-layout">
            <!-- Order Summary -->
            <div class="order-summary">
              <h2>Order Summary</h2>
              @for (item of items; track item.product.id) {
                <div class="summary-item">
                  <span>{{ item.product.name }} x {{ item.quantity }}</span>
                  <span>{{ item.product.price * item.quantity | zarCurrency }}</span>
                </div>
              }
              <div class="summary-total">
                <strong>Total:</strong>
                <strong>{{ total$ | async | zarCurrency }}</strong>
              </div>
            </div>

            <!-- Checkout Form -->
            <div class="checkout-form-container">
              <h2>Your Details</h2>
              <form [formGroup]="checkoutForm" (ngSubmit)="onSubmit()">
                <div class="form-group">
                  <label for="customer_name">Full Name</label>
                  <input id="customer_name" type="text" formControlName="customer_name" class="form-input" />
                  @if (checkoutForm.get('customer_name')?.invalid && checkoutForm.get('customer_name')?.touched) {
                    <div class="form-error">
                      @if (checkoutForm.get('customer_name')?.errors?.['required']) {
                        Name is required.
                      } @else if (checkoutForm.get('customer_name')?.errors?.['minlength']) {
                        Name must be at least 2 characters.
                      } @else if (checkoutForm.get('customer_name')?.errors?.['maxlength']) {
                        Name must be at most 100 characters.
                      } @else if (checkoutForm.get('customer_name')?.errors?.['pattern']) {
                        Name must contain only letters and spaces.
                      }
                    </div>
                  }
                </div>

                <div class="form-group">
                  <label for="customer_email">Email Address</label>
                  <input id="customer_email" type="email" formControlName="customer_email" class="form-input" />
                  @if (checkoutForm.get('customer_email')?.invalid && checkoutForm.get('customer_email')?.touched) {
                    <div class="form-error">
                      @if (checkoutForm.get('customer_email')?.errors?.['required']) {
                        Email is required.
                      } @else if (checkoutForm.get('customer_email')?.errors?.['email']) {
                        Please enter a valid email address.
                      }
                    </div>
                  }
                </div>

                @if (submitError) {
                  <div class="submit-error">{{ submitError }}</div>
                }

                <button
                  type="submit"
                  class="btn submit-btn"
                  [disabled]="checkoutForm.invalid || submitting"
                >
                  {{ submitting ? 'Processing...' : 'Place Order' }}
                </button>
              </form>
            </div>
          </div>
        }
      }
    </div>
  `,
  styles: [`
    .checkout-page { padding: 2rem; max-width: 1000px; margin: 0 auto; }
    h1 { color: #1a1a2e; margin-bottom: 1.5rem; }
    .empty-cart { text-align: center; padding: 3rem; }
    .checkout-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    .order-summary { background: #f8f9fa; padding: 1.5rem; border-radius: 8px; }
    .order-summary h2 { margin: 0 0 1rem; color: #1a1a2e; font-size: 1.2rem; }
    .summary-item { display: flex; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid #eee; }
    .summary-total { display: flex; justify-content: space-between; padding-top: 1rem; font-size: 1.2rem; color: #1a1a2e; }
    .checkout-form-container h2 { margin: 0 0 1rem; color: #1a1a2e; font-size: 1.2rem; }
    .form-group { margin-bottom: 1.25rem; }
    .form-group label { display: block; margin-bottom: 0.5rem; font-weight: 500; color: #333; }
    .form-input { width: 100%; padding: 0.6rem; border: 1px solid #ccc; border-radius: 4px; font-size: 1rem; box-sizing: border-box; }
    .form-input:focus { outline: none; border-color: #1a1a2e; }
    .form-error { color: #e74c3c; font-size: 0.85rem; margin-top: 0.25rem; }
    .submit-error { color: #e74c3c; margin-bottom: 1rem; padding: 0.75rem; background: #fce4ec; border-radius: 4px; }
    .btn { padding: 0.6rem 1.2rem; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
    .shop-btn { background: #6c757d; color: #fff; }
    .submit-btn { background: #1a1a2e; color: #e0c068; font-size: 1rem; width: 100%; padding: 0.75rem; }
    .submit-btn:hover:not(:disabled) { background: #2a2a4e; }
    .submit-btn:disabled { background: #ccc; color: #666; cursor: not-allowed; }
  `]
})
export class CheckoutComponent implements OnInit {
  private fb = inject(FormBuilder);
  private cartService = inject(CartService);
  private checkoutService = inject(CheckoutService);
  private router = inject(Router);

  cartItems$ = this.cartService.cartItems$;
  total$ = this.cartService.total$;
  submitting = false;
  submitError: string | null = null;
  customerName = '';

  checkoutForm!: FormGroup;

  ngOnInit(): void {
    this.checkoutForm = this.fb.group({
      customer_name: ['', [
        Validators.required,
        Validators.minLength(2),
        Validators.maxLength(100),
        Validators.pattern(/^[a-zA-Z ]+$/)
      ]],
      customer_email: ['', [Validators.required, Validators.email]]
    });
  }

  onSubmit(): void {
    if (this.checkoutForm.invalid) return;

    this.submitting = true;
    this.submitError = null;

    let currentItems: CartItem[] = [];
    this.cartItems$.subscribe(items => currentItems = items).unsubscribe();

    const payload = {
      customer_name: this.checkoutForm.value.customer_name,
      customer_email: this.checkoutForm.value.customer_email,
      items: currentItems.map(item => ({
        product_id: item.product.id,
        quantity: item.quantity
      }))
    };

    this.customerName = this.checkoutForm.value.customer_name;

    this.checkoutService.checkout(payload).subscribe({
      next: () => {
        this.cartService.clearCart();
        this.router.navigate(['/checkout/success'], {
          queryParams: { name: this.customerName }
        });
      },
      error: err => {
        this.submitError = err.error?.detail || 'Something went wrong. Please try again.';
        this.submitting = false;
      }
    });
  }
}
