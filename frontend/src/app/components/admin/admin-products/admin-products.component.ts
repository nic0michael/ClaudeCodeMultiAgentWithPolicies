import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ProductService } from '../../../services/product.service';
import { CategoryService } from '../../../services/category.service';
import { ProductResponse } from '../../../models/product.model';
import { CategoryResponse } from '../../../models/category.model';
import { ZarCurrencyPipe } from '../../../pipes/zar-currency.pipe';

@Component({
  selector: 'app-admin-products',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, ZarCurrencyPipe],
  template: `
    <div class="admin-products">
      <div class="header-row">
        <h2>Products</h2>
        <button class="btn add-btn" (click)="showForm = !showForm">
          {{ showForm ? 'Cancel' : 'Add Product' }}
        </button>
      </div>

      @if (showForm) {
        <div class="form-panel">
          <h3>{{ editingId ? 'Edit Product' : 'Add New Product' }}</h3>
          <form [formGroup]="productForm" (ngSubmit)="onSubmit()">
            <div class="form-row">
              <div class="form-group">
                <label>Name (3-200 chars)</label>
                <input formControlName="name" class="form-input" />
                @if (productForm.get('name')?.invalid && productForm.get('name')?.touched) {
                  <span class="form-error">Name is required (3-200 characters).</span>
                }
              </div>
              <div class="form-group">
                <label>Category</label>
                <select formControlName="category_id" class="form-input">
                  <option value="">Select a category</option>
                  @for (cat of categories; track cat.id) {
                    <option [value]="cat.id">{{ cat.name }}</option>
                  }
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>Price (ZAR)</label>
                <input type="number" step="0.01" formControlName="price" class="form-input" />
              </div>
              <div class="form-group">
                <label>Material (max 50 chars)</label>
                <input formControlName="material" class="form-input" />
              </div>
            </div>
            <div class="form-group">
              <label>Image URL</label>
              <input formControlName="image_url" class="form-input" placeholder="assets/images/products/filename.jpg" />
            </div>
            <div class="form-group">
              <label>Description (max 1000 chars)</label>
              <textarea formControlName="description" class="form-input" rows="3"></textarea>
            </div>
            @if (formError) {
              <div class="submit-error">{{ formError }}</div>
            }
            <button type="submit" class="btn submit-btn" [disabled]="productForm.invalid">
              {{ editingId ? 'Update' : 'Create' }}
            </button>
          </form>
        </div>
      }

      @if (loading) {
        <p>Loading products...</p>
      }

      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Category</th>
            <th>Price</th>
            <th>Material</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          @for (product of products; track product.id) {
            <tr>
              <td>{{ product.id }}</td>
              <td>{{ product.name }}</td>
              <td>{{ getCategoryName(product.category_id) }}</td>
              <td>{{ product.price | zarCurrency }}</td>
              <td>{{ product.material || '-' }}</td>
              <td class="actions-cell">
                <button class="btn edit-btn" (click)="editProduct(product)">Edit</button>
                <button class="btn delete-btn" (click)="deleteProduct(product)">Delete</button>
              </td>
            </tr>
          }
        </tbody>
      </table>
    </div>
  `,
  styles: [`
    .admin-products { }
    .header-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
    h2 { color: #1a1a2e; margin: 0; }
    .form-panel { background: #f8f9fa; padding: 1.5rem; border-radius: 8px; margin-bottom: 1.5rem; }
    .form-panel h3 { margin: 0 0 1rem; }
    .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
    .form-group { margin-bottom: 1rem; }
    .form-group label { display: block; font-weight: 500; margin-bottom: 0.25rem; font-size: 0.9rem; }
    .form-input { width: 100%; padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; font-size: 0.9rem; box-sizing: border-box; }
    .form-error { color: #e74c3c; font-size: 0.8rem; }
    .submit-error { color: #e74c3c; margin-bottom: 0.75rem; }
    .data-table { width: 100%; border-collapse: collapse; }
    .data-table th { text-align: left; padding: 0.6rem; border-bottom: 2px solid #1a1a2e; font-size: 0.9rem; }
    .data-table td { padding: 0.6rem; border-bottom: 1px solid #eee; font-size: 0.9rem; }
    .actions-cell { white-space: nowrap; }
    .btn { padding: 0.4rem 0.8rem; border: none; border-radius: 4px; cursor: pointer; font-size: 0.85rem; }
    .add-btn { background: #1a1a2e; color: #e0c068; }
    .submit-btn { background: #27ae60; color: #fff; }
    .submit-btn:disabled { background: #ccc; cursor: not-allowed; }
    .edit-btn { background: #3498db; color: #fff; margin-right: 0.5rem; }
    .delete-btn { background: #e74c3c; color: #fff; }
  `]
})
export class AdminProductsComponent implements OnInit {
  private fb = inject(FormBuilder);
  private productService = inject(ProductService);
  private categoryService = inject(CategoryService);

  products: ProductResponse[] = [];
  categories: CategoryResponse[] = [];
  showForm = false;
  editingId: number | null = null;
  loading = false;
  formError: string | null = null;

  productForm!: FormGroup;

  ngOnInit(): void {
    this.productForm = this.fb.group({
      name: ['', [Validators.required, Validators.minLength(3), Validators.maxLength(200)]],
      description: ['', [Validators.maxLength(1000)]],
      price: [null, [Validators.required, Validators.min(0.01), Validators.max(999999.99)]],
      material: ['', [Validators.maxLength(50)]],
      image_url: ['', [Validators.required]],
      category_id: ['', [Validators.required]],
    });
    this.loadCategories();
    this.loadProducts();
  }

  loadCategories(): void {
    this.categoryService.getCategories().subscribe({
      next: cats => this.categories = cats,
    });
  }

  loadProducts(): void {
    this.loading = true;
    this.productService.getProducts().subscribe({
      next: products => { this.products = products; this.loading = false; },
      error: () => this.loading = false,
    });
  }

  getCategoryName(categoryId: number): string {
    return this.categories.find(c => c.id === categoryId)?.name || 'Unknown';
  }

  editProduct(product: ProductResponse): void {
    this.editingId = product.id;
    this.showForm = true;
    this.formError = null;
    this.productForm.patchValue({
      name: product.name,
      description: product.description || '',
      price: product.price,
      material: product.material || '',
      image_url: product.image_url,
      category_id: product.category_id.toString(),
    });
  }

  deleteProduct(product: ProductResponse): void {
    if (!confirm(`Delete "${product.name}"? This cannot be undone.`)) return;
    this.productService.deleteProduct(product.id).subscribe({
      next: () => this.loadProducts(),
      error: err => alert(err.error?.detail || 'Failed to delete product.'),
    });
  }

  onSubmit(): void {
    if (this.productForm.invalid) return;
    this.formError = null;
    const data = {
      ...this.productForm.value,
      category_id: Number(this.productForm.value.category_id),
      price: Number(this.productForm.value.price),
    };

    if (this.editingId) {
      this.productService.updateProduct(this.editingId, data).subscribe({
        next: () => { this.resetForm(); this.loadProducts(); },
        error: err => this.formError = err.error?.detail || 'Update failed.',
      });
    } else {
      this.productService.createProduct(data).subscribe({
        next: () => { this.resetForm(); this.loadProducts(); },
        error: err => this.formError = err.error?.detail || 'Create failed.',
      });
    }
  }

  private resetForm(): void {
    this.showForm = false;
    this.editingId = null;
    this.productForm.reset();
  }
}
