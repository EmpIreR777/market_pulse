import { useMutation, useQuery } from '@tanstack/react-query';
import { salesService } from '@/services/sales.service';
import { useInvalidateAnalytics } from './useAnalytics';
import type { SaleCreate } from '@/types/sale';

export const SALES_QUERY_KEYS = {
  list: (from: string | undefined, to: string | undefined, page: number) =>
    ['sales', from, to, page] as const,
};

export function useSales(
  from?: string | null,
  to?: string | null,
  page = 1,
  pageSize = 50,
) {
  return useQuery({
    queryKey: SALES_QUERY_KEYS.list(from, to, page),
    queryFn: () => salesService.list(from, to, page, pageSize),
    staleTime: 1000 * 30,
  });
}

export function useCreateSale() {
  const invalidate = useInvalidateAnalytics();
  return useMutation({
    mutationFn: (payload: SaleCreate) => salesService.create(payload),
    onSuccess: invalidate,
  });
}
