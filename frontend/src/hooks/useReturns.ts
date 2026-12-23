import { useQuery } from '@tanstack/react-query';
import { returnsService } from '@/services/returns.service';

export const RETURNS_QUERY_KEYS = {
  list: (from: string | null | undefined, to: string | null | undefined, page: number) =>
    ['returns', from, to, page] as const,
};

export function useReturns(
  from?: string | null,
  to?: string | null,
  page = 1,
  pageSize = 10,
) {
  return useQuery({
    queryKey: RETURNS_QUERY_KEYS.list(from, to, page),
    queryFn: () => returnsService.list(from, to, page, pageSize),
    staleTime: 1000 * 30,
  });
}
