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
  const toDateTime = (value: string | null | undefined, endOfDay: boolean) => {
    if (!value || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return value;
    const time = endOfDay ? '23:59:59.999999' : '00:00:00';
    const localDateTime = new Date(`${value}T${endOfDay ? '23:59:59' : '00:00:00'}`);
    const offsetMinutes = -localDateTime.getTimezoneOffset();
    const sign = offsetMinutes >= 0 ? '+' : '-';
    const hours = String(Math.floor(Math.abs(offsetMinutes) / 60)).padStart(2, '0');
    const minutes = String(Math.abs(offsetMinutes) % 60).padStart(2, '0');
    return `${value}T${time}${sign}${hours}:${minutes}`;
  };
  return { from: toDateTime(from, false), to: toDateTime(to, true) };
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

  inventory: (to?: string | null) =>
    apiClient
      .get<InventoryItem[]>('/analytics/inventory', {
        params: { to: dateParams(undefined, to).to },
      })
      .then((r) => r.data),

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
