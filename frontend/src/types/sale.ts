export interface SaleCreate {
  product_id: string;
  marketplace: string;
  sale_date: string;
  qty: number;
  unit_price: number;
  external_id: string;
}

export interface SaleResponse {
  id: string;
  product_id: string;
  product_name: string;
  marketplace: string;
  sale_date: string;
  qty: number;
  unit_price: number;
  external_id: string;
  created_at: string;
  updated_at: string;
}

export interface SaleList {
  items: SaleResponse[];
  total: number;
  page: number;
  page_size: number;
}
