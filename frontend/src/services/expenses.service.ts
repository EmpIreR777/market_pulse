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

export async function listAllExpenses(
  from?: string | null,
  to?: string | null,
): Promise<ExpenseResponse[]> {
  const items: ExpenseResponse[] = [];
  let page = 1;
  let total = 0;

  do {
    const result = await expensesService.list(from, to, page, 100);
    items.push(...result.items);
    total = result.total;
    page += 1;
    if (result.items.length === 0) break;
  } while (items.length < total);

  return items;
}
