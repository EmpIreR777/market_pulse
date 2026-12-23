import { apiClient } from '@/lib/api-client';
import type {
  AnalyticsSummary,
  DetailResponse,
  InventoryItem,
  MarketplaceAnalytics,
  ProductAnalytics,
  ProductAnalyticsPage,
} from '@/types/analytics';

function dateParams(from?: string | null, to?: string | null) {
  const endOfDay = to && /^\d{4}-\d{2}-\d{2}$/.test(to)
    ? `${to}T23:59:59.999999`
    : to;
  return { from, to: endOfDay };
}

export const analyticsService = {
  summary: (from?: string | null, to?: string | null) =>
    apiClient
      .get<AnalyticsSummary>('/analytics/summary', { params: dateParams(from, to) })
      .then((r) => r.data),

  products: (from?: string | null, to?: string | null, page = 1, pageSize = 10) =>
    apiClient
      .get<ProductAnalyticsPage>('/analytics/products', {
        params: { ...dateParams(from, to), page, page_size: pageSize },
      })
      .then((r) => r.data),

  marketplaces: (from?: string | null, to?: string | null) =>
    apiClient
      .get<MarketplaceAnalytics[]>('/analytics/marketplaces', {
        params: dateParams(from, to),
      })
      .then((r) => r.data),

  inventory: () =>
    apiClient.get<InventoryItem[]>('/analytics/inventory').then((r) => r.data),

  detail: (productId: string, from?: string | null, to?: string | null) =>
    apiClient
      .get<DetailResponse>('/analytics/detail', {
        params: { product_id: productId, ...dateParams(from, to) },
      })
      .then((r) => r.data),

  exportReport: (from?: string | null, to?: string | null) =>
    apiClient
      .get<Blob>('/reports/export', {
        params: dateParams(from, to),
        responseType: 'blob',
      })
      .then((r) => r.data),
};
