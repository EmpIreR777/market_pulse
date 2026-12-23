import { apiClient } from '@/lib/api-client';
import type { SaleCreate, SaleList, SaleResponse } from '@/types/sale';

export const salesService = {
  list: (from?: string | null, to?: string | null, page = 1, pageSize = 50) =>
    apiClient
      .get<SaleList>('/sales', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),

  create: (payload: SaleCreate) =>
    apiClient.post<SaleResponse>('/sales', payload).then((r) => r.data),
};
