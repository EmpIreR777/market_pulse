import { apiClient } from '@/lib/api-client';
import type { ReturnList } from '@/types/return';

export const returnsService = {
  list: (from?: string | null, to?: string | null, page = 1, pageSize = 10) =>
    apiClient
      .get<ReturnList>('/returns', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),
};
