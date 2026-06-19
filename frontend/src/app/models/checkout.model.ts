export interface CartItemRequest {
  product_id: number;
  quantity: number;
}

export interface CheckoutRequest {
  customer_name: string;
  customer_email: string;
  items: CartItemRequest[];
}

export interface CheckoutResponse {
  message: string;
  order_id: string;
}
