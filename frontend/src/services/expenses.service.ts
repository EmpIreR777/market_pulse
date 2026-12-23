import { apiClient } from '@/lib/api-client';
import type { ExpenseCreate, ExpenseList, ExpenseResponse } from '@/types/expense';

export const expensesService = {
  list: (from?: string | null, to?: string | null, page = 1, pageSize = 10) =>
    apiClient
      .get<ExpenseList>('/expenses', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),

  create: (payload: ExpenseCreate) =>
    apiClient.post<ExpenseResponse>('/expenses', payload).then((r) => r.data),
};
