'use client';

import { useCallback, useMemo } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';

interface UseDateFilterReturn {
  from: string | null;
  to: string | null;
  setDateFilter: (from: string | null, to: string | null) => void;
  clearDateFilter: () => void;
  hasActiveFilter: boolean;
}

export function useDateFilter(): UseDateFilterReturn {
  const searchParams = useSearchParams();
  const router = useRouter();

  const from = searchParams.get('from') || null;
  const to = searchParams.get('to') || null;

  const setDateFilter = useCallback(
    (nextFrom: string | null, nextTo: string | null) => {
      const params = new URLSearchParams(searchParams.toString());
      if (nextFrom) params.set('from', nextFrom);
      else params.delete('from');
      if (nextTo) params.set('to', nextTo);
      else params.delete('to');
      void router.push(`?${params.toString()}`);
    },
    [router, searchParams],
  );

  const clearDateFilter = useCallback(() => {
    const params = new URLSearchParams(searchParams.toString());
    params.delete('from');
    params.delete('to');
    void router.push(`?${params.toString()}`);
  }, [router, searchParams]);

  const hasActiveFilter = useMemo(() => from !== null || to !== null, [from, to]);

  return { from, to, setDateFilter, clearDateFilter, hasActiveFilter };
}
