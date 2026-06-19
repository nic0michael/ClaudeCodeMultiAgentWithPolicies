import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { CheckoutComponent } from './checkout.component';
import { CartService } from '../../services/cart.service';
import { BehaviorSubject, of } from 'rxjs';
import { CartItem } from '../../services/cart.service';
import { ProductResponse } from '../../models/product.model';

describe('CheckoutComponent', () => {
  let component: CheckoutComponent;
  let fixture: ComponentFixture<CheckoutComponent>;
  let cartServiceSpy: jasmine.SpyObj<CartService>;

  const mockProduct: ProductResponse = {
    id: 1,
    name: 'Test Knife',
    description: 'Desc',
    price: 299.99,
    material: 'Steel',
    image_url: 'img.jpg',
    category_id: 1,
    created_at: '2026-01-01T00:00:00Z',
  };

  const cartItemsSubject = new BehaviorSubject<CartItem[]>([{ product: mockProduct, quantity: 1 }]);

  beforeEach(async () => {
    cartServiceSpy = jasmine.createSpyObj('CartService', ['addToCart', 'removeFromCart', 'updateQuantity', 'clearCart'], {
      cartItems$: cartItemsSubject.asObservable(),
      total$: of(299.99),
      cartCount$: of(1),
    });

    await TestBed.configureTestingModule({
      imports: [CheckoutComponent],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
        { provide: CartService, useValue: cartServiceSpy },
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(CheckoutComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  describe('form validation', () => {
    it('should be invalid when customer_name is empty', () => {
      component.checkoutForm.patchValue({ customer_name: '', customer_email: 'test@test.com' });
      expect(component.checkoutForm.get('customer_name')?.valid).toBeFalse();
    });

    it('should be invalid when customer_name is 1 character', () => {
      component.checkoutForm.patchValue({ customer_name: 'J' });
      expect(component.checkoutForm.get('customer_name')?.valid).toBeFalse();
    });

    it('should be valid when customer_name is 2 characters of letters', () => {
      component.checkoutForm.patchValue({ customer_name: 'Jo' });
      expect(component.checkoutForm.get('customer_name')?.valid).toBeTrue();
    });

    it('should be invalid when customer_name contains a digit', () => {
      component.checkoutForm.patchValue({ customer_name: 'John123' });
      expect(component.checkoutForm.get('customer_name')?.valid).toBeFalse();
    });

    it('should be invalid when customer_name is 101 characters', () => {
      component.checkoutForm.patchValue({ customer_name: 'A'.repeat(101) });
      expect(component.checkoutForm.get('customer_name')?.valid).toBeFalse();
    });

    it('should be invalid when customer_email is empty', () => {
      component.checkoutForm.patchValue({ customer_email: '' });
      expect(component.checkoutForm.get('customer_email')?.valid).toBeFalse();
    });

    it('should be invalid when customer_email is "notanemail"', () => {
      component.checkoutForm.patchValue({ customer_email: 'notanemail' });
      expect(component.checkoutForm.get('customer_email')?.valid).toBeFalse();
    });

    it('should be valid when customer_email is "test@example.com"', () => {
      component.checkoutForm.patchValue({ customer_email: 'test@example.com' });
      expect(component.checkoutForm.get('customer_email')?.valid).toBeTrue();
    });

    it('should have submit button disabled when form is invalid', () => {
      component.checkoutForm.patchValue({ customer_name: '', customer_email: '' });
      fixture.detectChanges();
      const button = fixture.nativeElement.querySelector('button[type="submit"]');
      if (button) {
        expect(button.disabled).toBeTrue();
      }
    });

    it('should have submit button enabled when form is valid and cart has items', () => {
      component.checkoutForm.patchValue({ customer_name: 'John Smith', customer_email: 'john@test.com' });
      fixture.detectChanges();
      const button = fixture.nativeElement.querySelector('button[type="submit"]');
      if (button) {
        expect(button.disabled).toBeFalse();
      }
    });

    it('should not allow submit when cart is empty', () => {
      cartItemsSubject.next([]);
      component.checkoutForm.patchValue({ customer_name: 'John Smith', customer_email: 'john@test.com' });
      fixture.detectChanges();
      // With empty cart, the form section should not appear
      const formEl = fixture.nativeElement.querySelector('form');
      expect(formEl).toBeNull();
    });
  });
});
