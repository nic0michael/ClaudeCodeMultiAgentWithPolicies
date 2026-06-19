import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ProductService } from '../../../services/product.service';
import { InventoryService } from '../../../services/inventory.service';
import { ProductResponse } from '../../../models/product.model';
import { InventoryResponse } from '../../../models/inventory.model';
import { forkJoin } from 'rxjs';

@Component({
  selector: 'app-admin-inventory',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="admin-inventory">
      <h2>Inventory Management</h2>

      @if (loading) {
        <p>Loading inventory...</p>
      }

      <table class="data-table">
        <thead>
          <tr>
            <th>Product</th>
            <th>Current Stock</th>
            <th>New Quantity</th>
            <th>Last Updated</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          @for (row of inventoryRows; track row.product.id) {
            <tr>
              <td>{{ row.product.name }}</td>
              <td>{{ row.inventory?.quantity_available ?? 'N/A' }}</td>
              <td>
                <input
                  type="number"
                  [(ngModel)]="row.newQuantity"
                  min="0"
                  max="9999"
                  class="qty-input"
                />
              </td>
              <td>{{ row.inventory?.last_updated ? (row.inventory!.last_updated | date:'medium') : 'N/A' }}</td>
              <td>
                <button
                  class="btn save-btn"
                  (click)="saveInventory(row)"
                  [disabled]="row.saving"
                >
                  {{ row.saving ? 'Saving...' : 'Save' }}
                </button>
                @if (row.message) {
                  <span class="save-msg" [class.error]="row.isError">{{ row.message }}</span>
                }
              </td>
            </tr>
          }
        </tbody>
      </table>
    </div>
  `,
  styles: [`
    .admin-inventory {}
    h2 { color: #1a1a2e; margin-bottom: 1rem; }
    .data-table { width: 100%; border-collapse: collapse; }
    .data-table th { text-align: left; padding: 0.6rem; border-bottom: 2px solid #1a1a2e; font-size: 0.9rem; }
    .data-table td { padding: 0.6rem; border-bottom: 1px solid #eee; font-size: 0.9rem; vertical-align: middle; }
    .qty-input { width: 80px; padding: 0.4rem; border: 1px solid #ccc; border-radius: 4px; text-align: center; }
    .btn { padding: 0.4rem 0.8rem; border: none; border-radius: 4px; cursor: pointer; font-size: 0.85rem; }
    .save-btn { background: #27ae60; color: #fff; }
    .save-btn:disabled { background: #ccc; cursor: not-allowed; }
    .save-msg { margin-left: 0.5rem; font-size: 0.8rem; color: #27ae60; }
    .save-msg.error { color: #e74c3c; }
  `]
})
export class AdminInventoryComponent implements OnInit {
  private productService = inject(ProductService);
  private inventoryService = inject(InventoryService);

  inventoryRows: InventoryRow[] = [];
  loading = false;

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.loading = true;
    this.productService.getProducts().subscribe({
      next: products => {
        if (products.length === 0) {
          this.loading = false;
          return;
        }
        const inventoryRequests = products.map(p => this.inventoryService.getInventory(p.id));
        forkJoin(inventoryRequests).subscribe({
          next: inventories => {
            this.inventoryRows = products.map((product, i) => ({
              product,
              inventory: inventories[i] || null,
              newQuantity: inventories[i]?.quantity_available ?? 0,
              saving: false,
              message: null,
              isError: false,
            }));
            this.loading = false;
          },
          error: () => {
            this.inventoryRows = products.map(product => ({
              product,
              inventory: null,
              newQuantity: 0,
              saving: false,
              message: null,
              isError: false,
            }));
            this.loading = false;
          }
        });
      },
      error: () => this.loading = false,
    });
  }

  saveInventory(row: InventoryRow): void {
    if (row.newQuantity < 0 || row.newQuantity > 9999) {
      row.message = 'Quantity must be 0-9999';
      row.isError = true;
      return;
    }
    row.saving = true;
    row.message = null;
    this.inventoryService.updateInventory(row.product.id, { quantity_available: row.newQuantity }).subscribe({
      next: inv => {
        row.inventory = inv;
        row.saving = false;
        row.message = 'Saved!';
        row.isError = false;
        setTimeout(() => row.message = null, 2000);
      },
      error: err => {
        row.saving = false;
        row.message = err.error?.detail || 'Failed to save.';
        row.isError = true;
      }
    });
  }
}

interface InventoryRow {
  product: ProductResponse;
  inventory: InventoryResponse | null;
  newQuantity: number;
  saving: boolean;
  message: string | null;
  isError: boolean;
}
