import { TestBed } from '@angular/core/testing';
import { CartService } from './cart.service';
import { ProductResponse } from '../models/product.model';
import { first } from 'rxjs';

describe('CartService', () => {
  let service: CartService;

  const mockProduct1: ProductResponse = {
    id: 1,
    name: 'Bowie Knife',
    description: 'A great knife',
    price: 1299.99,
    material: 'Damascus Steel',
    image_url: 'assets/images/products/bowie-knife.jpg',
    category_id: 1,
    created_at: '2026-01-01T00:00:00Z',
  };

  const mockProduct2: ProductResponse = {
    id: 2,
    name: 'Katana',
    description: 'A fine sword',
    price: 8999.99,
    material: 'High Carbon Steel',
    image_url: 'assets/images/products/katana.jpg',
    category_id: 3,
    created_at: '2026-01-01T00:00:00Z',
  };

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(CartService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  describe('addToCart', () => {
    it('should add a new item with quantity 1', (done) => {
      service.addToCart(mockProduct1);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items.length).toBe(1);
        expect(items[0].product.id).toBe(1);
        expect(items[0].quantity).toBe(1);
        done();
      });
    });

    it('should increment quantity when product already in cart', (done) => {
      service.addToCart(mockProduct1);
      service.addToCart(mockProduct1);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items.length).toBe(1);
        expect(items[0].quantity).toBe(2);
        done();
      });
    });

    it('should not exceed quantity 99', (done) => {
      service.addToCart(mockProduct1);
      // Set quantity to 99
      service.updateQuantity(1, 99);
      // Try to add again
      service.addToCart(mockProduct1);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items[0].quantity).toBe(99);
        done();
      });
    });
  });

  describe('removeFromCart', () => {
    it('should remove the item with matching productId', (done) => {
      service.addToCart(mockProduct1);
      service.addToCart(mockProduct2);
      service.removeFromCart(1);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items.length).toBe(1);
        expect(items[0].product.id).toBe(2);
        done();
      });
    });
  });

  describe('updateQuantity', () => {
    it('should set quantity to given value', (done) => {
      service.addToCart(mockProduct1);
      service.updateQuantity(1, 5);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items[0].quantity).toBe(5);
        done();
      });
    });

    it('should clamp to minimum 1', (done) => {
      service.addToCart(mockProduct1);
      service.updateQuantity(1, 0);
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items[0].quantity).toBe(1);
        done();
      });
    });
  });

  describe('clearCart', () => {
    it('should result in an empty cartItems$', (done) => {
      service.addToCart(mockProduct1);
      service.addToCart(mockProduct2);
      service.clearCart();
      service.cartItems$.pipe(first()).subscribe(items => {
        expect(items.length).toBe(0);
        done();
      });
    });
  });

  describe('total$', () => {
    it('should emit 0 for an empty cart', (done) => {
      service.total$.pipe(first()).subscribe(total => {
        expect(total).toBe(0);
        done();
      });
    });

    it('should emit correct sum for a two-item cart', (done) => {
      service.addToCart(mockProduct1); // 1299.99 x 1
      service.addToCart(mockProduct2); // 8999.99 x 1
      service.total$.pipe(first()).subscribe(total => {
        expect(total).toBeCloseTo(10299.98, 2);
        done();
      });
    });

    it('should update reactively when an item is added', (done) => {
      service.addToCart(mockProduct1);
      service.total$.pipe(first()).subscribe(total => {
        expect(total).toBeCloseTo(1299.99, 2);
        done();
      });
    });

    it('should update reactively when an item is removed', (done) => {
      service.addToCart(mockProduct1);
      service.addToCart(mockProduct2);
      service.removeFromCart(1);
      service.total$.pipe(first()).subscribe(total => {
        expect(total).toBeCloseTo(8999.99, 2);
        done();
      });
    });
  });
});
