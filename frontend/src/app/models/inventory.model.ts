export interface InventoryResponse {
  id: number;
  product_id: number;
  quantity_available: number;
  last_updated: string;
}

export interface InventoryUpdate {
  quantity_available: number;
}
