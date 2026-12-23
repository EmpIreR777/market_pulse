import { apiClient } from '@/lib/api-client';
import type {
  AnalyticsSummary,
  DetailResponse,
  InventoryItem,
  MarketplaceAnalytics,
  ProductAnalytics,
  ProductAnalyticsPage,
} from '@/types/analytics';

export const analyticsService = {
  summary: (from?: string | null, to?: string | null) =>
    apiClient
      .get<AnalyticsSummary>('/analytics/summary', { params: { from, to } })
      .then((r) => r.data),

  products: (from?: string | null, to?: string | null, page = 1, pageSize = 10) =>
    apiClient
      .get<ProductAnalyticsPage>('/analytics/products', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),

  marketplaces: (from?: string | null, to?: string | null) =>
    apiClient
      .get<MarketplaceAnalytics[]>('/analytics/marketplaces', {
        params: { from, to },
      })
      .then((r) => r.data),

  inventory: () =>
    apiClient.get<InventoryItem[]>('/analytics/inventory').then((r) => r.data),

  detail: (productId: string, from?: string | null, to?: string | null) =>
    apiClient
      .get<DetailResponse>('/analytics/detail', {
        params: { product_id: productId, from, to },
      })
      .then((r) => r.data),
};
