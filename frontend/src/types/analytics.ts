export interface AnalyticsSummary {
  revenue: number;
  cost: number;
  expenses: number;
  profit: number;
  margin: number;
}

export interface ProductAnalytics {
  product_id: string;
  product_name: string;
  revenue: number;
  cost: number;
  expenses: number;
  profit: number;
  margin: number;
}

export interface ProductAnalyticsPage {
  items: ProductAnalytics[];
  total: number;
  page: number;
  page_size: number;
}

export interface MarketplaceAnalytics {
  marketplace: string;
  revenue: number;
  cost: number;
  expenses: number;
  profit: number;
  margin: number;
}

export interface InventoryItem {
  product_id: string;
  product_name: string;
  qty_remaining: number;
  cost: number;
}

export interface DetailItem {
  sale_id: string;
  sale_date: string | null;
  qty: number;
  unit_price: number;
  revenue: number;
  cost: number;
  profit: number;
}

export interface DetailResponse {
  product_name: string | null;
  items: DetailItem[];
}
