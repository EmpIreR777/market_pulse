import { apiClient } from '@/lib/api-client';
import type { ExpenseCreate, ExpenseList } from '@/types/expense';

export const expensesService = {
  list: (from?: string | null, to?: string | null, page = 1, pageSize = 100) =>
    apiClient
      .get<ExpenseList>('/expenses', {
        params: { from, to, page, page_size: pageSize },
      })
      .then((r) => r.data),
};
