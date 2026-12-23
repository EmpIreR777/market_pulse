export interface AnalyticsSummary {
  revenue: number;
  cost: number;
  expenses: number;
  profit: number;
  margin: number;
}

export interface ProductAnalytics {
  product_id: string;
  revenue: number;
  cost: number;
  profit: number;
  margin: number;
}

export interface MarketplaceAnalytics {
  marketplace: string;
  revenue: number;
  cost: number;
  profit: number;
  margin: number;
}

export interface InventoryItem {
  product_id: string;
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
  items: DetailItem[];
}
