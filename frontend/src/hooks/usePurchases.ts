import { useMutation, useQuery } from '@tanstack/react-query';
import { purchasesService } from '@/services/purchases.service';
import { useInvalidateAnalytics } from './useAnalytics';
import type { PurchaseCreate } from '@/types/purchase';

export const PURCHASES_QUERY_KEYS = {
  list: (from: string | undefined, to: string | undefined) =>
    ['purchases', from, to] as const,
};

export function usePurchases(from?: string | null, to?: string | null) {
  return useQuery({
    queryKey: PURCHASES_QUERY_KEYS.list(from, to),
    queryFn: () => purchasesService.list(from, to),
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
