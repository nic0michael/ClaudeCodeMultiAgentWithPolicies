import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { InventoryResponse, InventoryUpdate } from '../models/inventory.model';

@Injectable({ providedIn: 'root' })
export class InventoryService {
  private http = inject(HttpClient);
  private baseUrl = `${environment.apiBase}/inventory`;

  getInventory(productId: number): Observable<InventoryResponse> {
    return this.http.get<InventoryResponse>(`${this.baseUrl}/${productId}`);
  }

  updateInventory(productId: number, body: InventoryUpdate): Observable<InventoryResponse> {
    return this.http.put<InventoryResponse>(`${this.baseUrl}/${productId}`, body);
  }
}
