'use client';

import { useEffect, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Pagination } from '@/components/ui/Pagination';
import { Spinner } from '@/components/ui/Spinner';
import { useProducts } from '@/hooks/useAnalytics';
import { useDateFilter } from '@/hooks/useDateFilter';
import { cn } from '@/lib/utils';
import { formatMoney, formatPercent } from '@/lib/utils';
import type { ProductAnalytics } from '@/types/analytics';

type ProductColumn = 'product' | 'revenue' | 'cost' | 'profit' | 'margin';

const COLUMNS: ProductColumn[] = [
  'product',
  'revenue',
  'cost',
  'profit',
  'margin',
];

const COLUMN_LABELS: Record<ProductColumn, string> = {
  product: 'Товар',
  revenue: 'Выручка, ₽',
  cost: 'Себестоимость, ₽',
  profit: 'Прибыль, ₽',
  margin: 'Маржа, %',
};

const PAGE_SIZE = 10;

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

export function ProductAnalytics({ className }: { className?: string }) {
  const { from, to } = useDateFilter();
  const [page, setPage] = useState(1);
  const { data, isLoading, isError, refetch } = useProducts(from, to, page, PAGE_SIZE);
  const items: ProductAnalytics[] = data?.items ?? [];
  const totalPages = data?.page_size ? Math.ceil(data.total / data.page_size) : 1;

  useEffect(() => {
    setPage(1);
  }, [from, to]);

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
          Аналитика по товарам
        </h2>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить аналитику по товарам
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[700px] table-fixed text-center text-sm">
          <thead>
            <tr className="border-b-2 border-ink bg-ink text-paper">
              {COLUMNS.map((col) => (
                <th key={col} className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  {COLUMN_LABELS[col]}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={COLUMNS.length} className="py-14 text-center">
                  <Spinner />
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={COLUMNS.length} className="py-14">
                  <div className="flex flex-col items-center gap-3">
                    <span className="-rotate-2 rounded-lg border-2 border-ink bg-sun px-3 py-1 font-mono text-xs font-bold uppercase tracking-wider shadow-brutal-xs">
                      без данных
                    </span>
                    <p className="font-bold text-ink/50">Продаж по выбранному периоду нет</p>
                  </div>
                </td>
              </tr>
            ) : (
              items.map((item) => (
                <tr key={item.product_id} className="border-b-2 border-ink/10 hover:bg-paper">
                  <td className="px-3 py-3.5 text-center">
                    <span className="block font-sans text-xs font-bold text-ink">{item.product_name}</span>
                    <span className="mt-1 block font-mono text-[10px] text-ink/50">{shortId(item.product_id)}</span>
                  </td>
                  <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.revenue)}
                  </td>
                  <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.cost)}
                  </td>
                  <td className={`px-3 py-3.5 font-mono text-xs font-bold whitespace-nowrap ${item.profit < 0 ? 'text-coral' : ''}`}>
                    {formatMoney(item.profit)}
                  </td>
                  <td className="px-3 py-3.5">
                    <Badge
                      variant={item.margin >= 0 ? 'success' : 'danger'}
                      className="whitespace-nowrap"
                    >
                      {formatPercent(item.margin)}
                    </Badge>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {!isLoading && data && data.total > 0 && (
        <div className="border-t-2 border-ink/10 px-4 py-3 flex items-center justify-between">
          <p className="font-mono text-[11px] font-bold uppercase text-ink/60">
            Страница {page} из {totalPages}
          </p>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" onClick={() => void refetch()}>
              Обновить
            </Button>
            <Pagination currentPage={page} totalPages={totalPages} onPageChange={setPage} />
          </div>
        </div>
      )}
    </section>
  );
}
