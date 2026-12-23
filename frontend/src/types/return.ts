export interface ReturnedSale {
  id: string;
  product_id: string;
  product_name: string;
  marketplace: string;
  sale_date: string;
  qty: number;
  unit_price: number;
  external_id: string;
}

export interface ReturnResponse {
  id: string;
  sale_id: string;
  return_date: string;
  qty: number;
  reason: string;
  external_id: string;
  created_at: string;
  sale: ReturnedSale;
}

export interface ReturnList {
  items: ReturnResponse[];
  total: number;
  page: number;
  page_size: number;
}
