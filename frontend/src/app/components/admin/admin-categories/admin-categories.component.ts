import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { CategoryService } from '../../../services/category.service';
import { ProductService } from '../../../services/product.service';
import { CategoryResponse } from '../../../models/category.model';
import { ProductResponse } from '../../../models/product.model';

@Component({
  selector: 'app-admin-categories',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="admin-categories">
      <div class="header-row">
        <h2>Categories</h2>
        <button class="btn add-btn" (click)="showForm = !showForm">
          {{ showForm ? 'Cancel' : 'Add Category' }}
        </button>
      </div>

      @if (showForm) {
        <div class="form-panel">
          <h3>{{ editingId ? 'Edit Category' : 'Add New Category' }}</h3>
          <form [formGroup]="categoryForm" (ngSubmit)="onSubmit()">
            <div class="form-group">
              <label>Name</label>
              <input formControlName="name" class="form-input" />
            </div>
            <div class="form-group">
              <label>Description</label>
              <textarea formControlName="description" class="form-input" rows="2"></textarea>
            </div>
            @if (formError) {
              <div class="submit-error">{{ formError }}</div>
            }
            <button type="submit" class="btn submit-btn" [disabled]="categoryForm.invalid">
              {{ editingId ? 'Update' : 'Create' }}
            </button>
          </form>
        </div>
      }

      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Description</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          @for (cat of categories; track cat.id) {
            <tr>
              <td>{{ cat.id }}</td>
              <td>{{ cat.name }}</td>
              <td>{{ cat.description || '-' }}</td>
              <td class="actions-cell">
                <button class="btn edit-btn" (click)="editCategory(cat)">Edit</button>
                <button class="btn delete-btn" (click)="deleteCategory(cat)">Delete</button>
              </td>
            </tr>
          }
        </tbody>
      </table>
    </div>
  `,
  styles: [`
    .admin-categories {}
    .header-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
    h2 { color: #1a1a2e; margin: 0; }
    .form-panel { background: #f8f9fa; padding: 1.5rem; border-radius: 8px; margin-bottom: 1.5rem; }
    .form-panel h3 { margin: 0 0 1rem; }
    .form-group { margin-bottom: 1rem; }
    .form-group label { display: block; font-weight: 500; margin-bottom: 0.25rem; font-size: 0.9rem; }
    .form-input { width: 100%; padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; font-size: 0.9rem; box-sizing: border-box; }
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
export class AdminCategoriesComponent implements OnInit {
  private fb = inject(FormBuilder);
  private categoryService = inject(CategoryService);
  private productService = inject(ProductService);

  categories: CategoryResponse[] = [];
  products: ProductResponse[] = [];
  showForm = false;
  editingId: number | null = null;
  formError: string | null = null;

  categoryForm!: FormGroup;

  ngOnInit(): void {
    this.categoryForm = this.fb.group({
      name: ['', [Validators.required]],
      description: [''],
    });
    this.loadCategories();
    this.productService.getProducts().subscribe({
      next: products => this.products = products,
    });
  }

  loadCategories(): void {
    this.categoryService.getCategories().subscribe({
      next: cats => this.categories = cats,
    });
  }

  editCategory(cat: CategoryResponse): void {
    this.editingId = cat.id;
    this.showForm = true;
    this.formError = null;
    this.categoryForm.patchValue({
      name: cat.name,
      description: cat.description || '',
    });
  }

  deleteCategory(cat: CategoryResponse): void {
    const hasProducts = this.products.some(p => p.category_id === cat.id);
    if (hasProducts) {
      alert(`Cannot delete "${cat.name}" because it has products assigned to it. Remove or reassign the products first.`);
      return;
    }
    if (!confirm(`Delete category "${cat.name}"?`)) return;
    this.categoryService.deleteCategory(cat.id).subscribe({
      next: () => this.loadCategories(),
      error: err => alert(err.error?.detail || 'Failed to delete category.'),
    });
  }

  onSubmit(): void {
    if (this.categoryForm.invalid) return;
    this.formError = null;
    const data = this.categoryForm.value;

    if (this.editingId) {
      this.categoryService.updateCategory(this.editingId, data).subscribe({
        next: () => { this.resetForm(); this.loadCategories(); },
        error: err => this.formError = err.error?.detail || 'Update failed.',
      });
    } else {
      this.categoryService.createCategory(data).subscribe({
        next: () => { this.resetForm(); this.loadCategories(); },
        error: err => this.formError = err.error?.detail || 'Create failed.',
      });
    }
  }

  private resetForm(): void {
    this.showForm = false;
    this.editingId = null;
    this.categoryForm.reset();
  }
}
