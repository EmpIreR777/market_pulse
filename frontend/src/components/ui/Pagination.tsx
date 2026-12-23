'use client';

import { useCallback, useMemo } from 'react';
import { Button } from './Button';
import { cn } from '@/lib/utils';

interface PaginationProps {
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  className?: string;
}

export function Pagination({
  currentPage,
  totalPages,
  onPageChange,
  className,
}: PaginationProps) {
  const goToPage = useCallback(
    (page: number) => {
      if (page < 1 || page > totalPages) return;
      onPageChange(page);
    },
    [onPageChange, totalPages],
  );

  const pages = useMemo(() => {
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, i) => i + 1);
    }
    const start = Math.max(1, currentPage - 2);
    const end = Math.min(totalPages, currentPage + 2);
    const result: Array<number | string> = [];
    if (start > 1) result.push(1, '...');
    for (let i = start; i <= end; i++) result.push(i);
    if (end < totalPages) result.push('...', totalPages);
    return result;
  }, [currentPage, totalPages]);

  return (
    <nav className={cn('flex items-center gap-2', className)} aria-label="Пагинация">
      <Button
        variant="ghost"
        size="sm"
        disabled={currentPage === 1}
        onClick={() => goToPage(currentPage - 1)}
        aria-label="Предыдущая страница"
      >
        ←
      </Button>
      {pages.map((page) => {
        if (page === '...') {
          return (
            <span key="dots" className="px-2 text-ink/50 font-mono text-xs">
              …
            </span>
          );
        }
        return (
          <Button
            key={page}
            variant={page === currentPage ? 'primary' : 'ghost'}
            size="sm"
            onClick={() => goToPage(page as number)}
            aria-label={`Страница ${page}`}
          >
            {page}
          </Button>
        );
      })}
      <Button
        variant="ghost"
        size="sm"
        disabled={currentPage === totalPages}
        onClick={() => goToPage(currentPage + 1)}
        aria-label="Следующая страница"
      >
        →
      </Button>
    </nav>
  );
}
