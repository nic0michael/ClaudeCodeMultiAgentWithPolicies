export interface ProductResponse {
  id: number;
  name: string;
  description: string | null;
  price: number;
  material: string | null;
  image_url: string;
  category_id: number;
  created_at: string;
}

export interface ProductCreate {
  name: string;
  description?: string | null;
  price: number;
  material?: string | null;
  image_url: string;
  category_id: number;
}

export interface ProductUpdate {
  name?: string | null;
  description?: string | null;
  price?: number | null;
  material?: string | null;
  image_url?: string | null;
  category_id?: number | null;
}
