import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { analyticsService } from '@/services/analytics.service';
import type { AnalyticsSummary } from '@/types/analytics';

export const ANALYTICS_QUERY_KEYS = {
  summary: (from: string | undefined, to: string | undefined) =>
    ['analytics', 'summary', from, to] as const,
  products: (from: string | undefined, to: string | undefined, page: number) =>
    ['analytics', 'products', from, to, page] as const,
  marketplaces: (from: string | undefined, to: string | undefined) =>
    ['analytics', 'marketplaces', from, to] as const,
  inventory: (to: string | undefined) => ['analytics', 'inventory', to] as const,
  detail: (productId: string, from: string | undefined, to: string | undefined) =>
    ['analytics', 'detail', productId, from, to] as const,
};

export function useSummary(from?: string | null, to?: string | null) {
  return useQuery({
    queryKey: ANALYTICS_QUERY_KEYS.summary(from, to),
    queryFn: () => analyticsService.summary(from, to),
    staleTime: 1000 * 30,
  });
}

export function useProducts(
  from?: string | null,
  to?: string | null,
  page = 1,
  pageSize = 10,
) {
  return useQuery({
    queryKey: ANALYTICS_QUERY_KEYS.products(from, to, page),
    queryFn: () => analyticsService.products(from, to, page, pageSize),
    staleTime: 1000 * 30,
  });
}

export function useMarketplaces(from?: string | null, to?: string | null) {
  return useQuery({
    queryKey: ANALYTICS_QUERY_KEYS.marketplaces(from, to),
    queryFn: () => analyticsService.marketplaces(from, to),
    staleTime: 1000 * 30,
  });
}

export function useInventory(to?: string | null) {
  return useQuery({
    queryKey: ANALYTICS_QUERY_KEYS.inventory(to ?? undefined),
    queryFn: () => analyticsService.inventory(to),
    staleTime: 1000 * 30,
  });
}

export function useDetail(
  productId: string | null,
  from?: string | null,
  to?: string | null,
) {
  return useQuery({
    queryKey: ANALYTICS_QUERY_KEYS.detail(productId ?? '', from, to),
    queryFn: () => analyticsService.detail(productId, from, to),
    enabled: !!productId,
    staleTime: 1000 * 30,
  });
}

export function useInvalidateAnalytics() {
  const queryClient = useQueryClient();
  return () => {
    void queryClient.invalidateQueries({ queryKey: ['analytics'] });
    void queryClient.invalidateQueries({ queryKey: ['purchases'] });
    void queryClient.invalidateQueries({ queryKey: ['sales'] });
    void queryClient.invalidateQueries({ queryKey: ['expenses'] });
  };
}
