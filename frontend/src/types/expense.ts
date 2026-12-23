export interface ExpenseCreate {
  sale_id: string;
  marketplace: string;
  product_id: string;
  commission: number;
  logistics: number;
  advertising: number;
  external_id: string;
}

export interface ExpenseResponse {
  id: string;
  sale_id: string;
  marketplace: string;
  product_id: string;
  product_name: string;
  commission: number;
  logistics: number;
  advertising: number;
  external_id: string;
  created_at: string;
}

export interface ExpenseList {
  items: ExpenseResponse[];
  total: number;
  page: number;
  page_size: number;
}
