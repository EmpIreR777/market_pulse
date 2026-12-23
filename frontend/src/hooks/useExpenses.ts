import { useMutation, useQuery } from '@tanstack/react-query';
import { expensesService } from '@/services/expenses.service';
import type { ExpenseCreate } from '@/types/expense';
import { useInvalidateAnalytics } from './useAnalytics';

export const EXPENSES_QUERY_KEYS = {
  list: (from: string | null | undefined, to: string | null | undefined, page: number) =>
    ['expenses', from, to, page] as const,
};

export function useExpenses(
  from?: string | null,
  to?: string | null,
  page = 1,
  pageSize = 10,
) {
  return useQuery({
    queryKey: EXPENSES_QUERY_KEYS.list(from, to, page),
    queryFn: () => expensesService.list(from, to, page, pageSize),
    staleTime: 1000 * 30,
  });
}

export function useCreateExpense() {
  const invalidate = useInvalidateAnalytics();
  return useMutation({
    mutationFn: (payload: ExpenseCreate) => expensesService.create(payload),
    onSuccess: invalidate,
  });
}
