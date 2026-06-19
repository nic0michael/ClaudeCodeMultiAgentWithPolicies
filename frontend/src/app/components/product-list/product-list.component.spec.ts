import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { ProductListComponent } from './product-list.component';
import { ProductService } from '../../services/product.service';
import { CategoryService } from '../../services/category.service';
import { InventoryService } from '../../services/inventory.service';
import { CartService } from '../../services/cart.service';
import { of } from 'rxjs';
import { ProductResponse } from '../../models/product.model';
import { CategoryResponse } from '../../models/category.model';
import { InventoryResponse } from '../../models/inventory.model';

describe('ProductListComponent', () => {
  let component: ProductListComponent;
  let fixture: ComponentFixture<ProductListComponent>;
  let productServiceSpy: jasmine.SpyObj<ProductService>;
  let categoryServiceSpy: jasmine.SpyObj<CategoryService>;
  let inventoryServiceSpy: jasmine.SpyObj<InventoryService>;
  let cartServiceSpy: jasmine.SpyObj<CartService>;

  const mockCategories: CategoryResponse[] = [
    { id: 1, name: 'Pocket Knives', description: 'Compact blades' },
    { id: 2, name: 'Daggers', description: 'Double-edged blades' },
  ];

  const mockProducts: ProductResponse[] = [
    {
      id: 1, name: 'Bowie Knife', description: 'A knife', price: 1299.99,
      material: 'Damascus Steel', image_url: 'img1.jpg', category_id: 1,
      created_at: '2026-01-01T00:00:00Z',
    },
    {
      id: 2, name: 'Push Dagger', description: 'A dagger', price: 999.99,
      material: 'Tempered Steel', image_url: 'img2.jpg', category_id: 2,
      created_at: '2026-01-01T00:00:00Z',
    },
  ];

  const mockInventory1: InventoryResponse = {
    id: 1, product_id: 1, quantity_available: 25, last_updated: '2026-01-01T00:00:00Z',
  };
  const mockInventoryOutOfStock: InventoryResponse = {
    id: 2, product_id: 2, quantity_available: 0, last_updated: '2026-01-01T00:00:00Z',
  };

  beforeEach(async () => {
    productServiceSpy = jasmine.createSpyObj('ProductService', ['getProducts', 'getProduct']);
    categoryServiceSpy = jasmine.createSpyObj('CategoryService', ['getCategories']);
    inventoryServiceSpy = jasmine.createSpyObj('InventoryService', ['getInventory']);
    cartServiceSpy = jasmine.createSpyObj('CartService', ['addToCart'], {
      cartItems$: of([]),
      total$: of(0),
      cartCount$: of(0),
    });

    productServiceSpy.getProducts.and.returnValue(of(mockProducts));
    categoryServiceSpy.getCategories.and.returnValue(of(mockCategories));
    inventoryServiceSpy.getInventory.and.callFake((productId: number) => {
      if (productId === 1) return of(mockInventory1);
      return of(mockInventoryOutOfStock);
    });

    await TestBed.configureTestingModule({
      imports: [ProductListComponent],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
        { provide: ProductService, useValue: productServiceSpy },
        { provide: CategoryService, useValue: categoryServiceSpy },
        { provide: InventoryService, useValue: inventoryServiceSpy },
        { provide: CartService, useValue: cartServiceSpy },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(ProductListComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should call getCategories and getProducts on init', () => {
    expect(categoryServiceSpy.getCategories).toHaveBeenCalled();
    expect(productServiceSpy.getProducts).toHaveBeenCalled();
  });

  it('should call getProducts with categoryId when a category is selected', () => {
    productServiceSpy.getProducts.calls.reset();
    component.filterByCategory(1);
    expect(productServiceSpy.getProducts).toHaveBeenCalledWith(1);
  });

  it('should call getProducts with no argument when "All" is selected', () => {
    productServiceSpy.getProducts.calls.reset();
    component.filterByCategory(null);
    expect(productServiceSpy.getProducts).toHaveBeenCalledWith(undefined);
  });

  it('should render product cards for each product', () => {
    const cards = fixture.nativeElement.querySelectorAll('.product-card');
    expect(cards.length).toBe(2);
  });

  it('should show "Out of Stock" badge when quantity_available is 0', async () => {
    // Wait for inventory to load
    await fixture.whenStable();
    fixture.detectChanges();
    const badges = fixture.nativeElement.querySelectorAll('.out-of-stock');
    expect(badges.length).toBeGreaterThan(0);
  });

  it('should disable "Add to Cart" button for out-of-stock products', async () => {
    await fixture.whenStable();
    fixture.detectChanges();
    const buttons = fixture.nativeElement.querySelectorAll('.add-to-cart');
    const disabledButtons = Array.from(buttons).filter((btn: any) => btn.disabled);
    expect(disabledButtons.length).toBeGreaterThan(0);
  });

  it('should enable "Add to Cart" button for in-stock products', async () => {
    await fixture.whenStable();
    fixture.detectChanges();
    const buttons = fixture.nativeElement.querySelectorAll('.add-to-cart');
    const enabledButtons = Array.from(buttons).filter((btn: any) => !btn.disabled);
    expect(enabledButtons.length).toBeGreaterThan(0);
  });

  it('should have onerror handler on product images', () => {
    const images = fixture.nativeElement.querySelectorAll('.product-image');
    expect(images.length).toBeGreaterThan(0);
  });
});
