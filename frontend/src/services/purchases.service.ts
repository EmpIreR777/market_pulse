import { apiClient } from '@/lib/api-client';
import type {
  PurchaseCreate,
  PurchaseList,
  PurchaseResponse,
} from '@/types/purchase';

export const purchasesService = {
  list: (from?: string | null, to?: string | null, page = 1, pageSize = 50) =>
    apiClient
      .get<PurchaseList>('/purchases', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),

  create: (payload: PurchaseCreate) =>
    apiClient.post<PurchaseResponse>('/purchases', payload).then((r) => r.data),
};
