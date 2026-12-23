export interface PurchaseCreate {
  product_id: string;
  purchase_date: string;
  qty: number;
  price: number;
  external_id: string;
}

export interface PurchaseResponse {
  id: string;
  product_id: string;
  product_name: string;
  purchase_date: string;
  qty: number;
  price: number;
  external_id: string;
  created_at: string;
  updated_at: string;
}

export interface PurchaseList {
  items: PurchaseResponse[];
  total: number;
  page: number;
  page_size: number;
}
