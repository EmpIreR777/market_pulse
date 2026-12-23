import { useMutation, useQuery } from '@tanstack/react-query';
import { purchasesService } from '@/services/purchases.service';
import { useInvalidateAnalytics } from './useAnalytics';
import type { PurchaseCreate } from '@/types/purchase';

export const PURCHASES_QUERY_KEYS = {
  list: (from: string | undefined, to: string | undefined, page: number) =>
    ['purchases', from, to, page] as const,
};

export function usePurchases(
  from?: string | null,
  to?: string | null,
  page = 1,
  pageSize = 50,
) {
  return useQuery({
    queryKey: PURCHASES_QUERY_KEYS.list(from, to, page),
    queryFn: () => purchasesService.list(from, to, page, pageSize),
    staleTime: 1000 * 30,
  });
}

export function useCreatePurchase() {
  const invalidate = useInvalidateAnalytics();
  return useMutation({
    mutationFn: (payload: PurchaseCreate) => purchasesService.create(payload),
    onSuccess: invalidate,
  });
}
