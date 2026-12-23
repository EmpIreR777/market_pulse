'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { Pagination } from '@/components/ui/Pagination';
import { Spinner } from '@/components/ui/Spinner';
import { useReturns } from '@/hooks/useReturns';
import { useDateFilter } from '@/hooks/useDateFilter';
import { cn, formatDate, formatMoney, formatQuantity } from '@/lib/utils';
import type { ReturnResponse } from '@/types/return';

const PAGE_SIZE = 10;
const COLUMNS = ['Дата возврата', 'ID продажи', 'Площадка', 'Товар', 'Количество, шт.', 'Цена за шт., ₽', 'Причина', 'Внешний ID'];

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

export function ReturnsTable({ className }: { className?: string }) {
  const { from, to } = useDateFilter();
  const [page, setPage] = useState(1);
  const { data, isLoading, isError, refetch } = useReturns(from, to, page, PAGE_SIZE);
  const items: ReturnResponse[] = data?.items ?? [];
  const totalPages = data?.page_size ? Math.ceil(data.total / data.page_size) : 1;

  useEffect(() => {
    setPage(1);
  }, [from, to]);

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="flex items-center justify-between border-b-2 border-ink bg-ink px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">Возвраты</h2>
        <Button variant="ghost" size="sm" onClick={() => void refetch()}>Обновить</Button>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить возвраты
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[1050px] table-fixed text-center text-sm">
          <thead>
            <tr className="border-b-2 border-ink bg-ink text-paper">
              {COLUMNS.map((column) => (
                <th key={column} className="break-words px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  {column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr><td colSpan={COLUMNS.length} className="py-14 text-center"><Spinner /></td></tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={COLUMNS.length} className="py-14 text-center font-bold text-ink/50">
                  Возвратов за выбранный период нет
                </td>
              </tr>
            ) : items.map((item) => (
              <tr key={item.id} className="border-b-2 border-ink/10 hover:bg-paper">
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatDate(item.return_date)}</td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{shortId(item.sale_id)}</td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold uppercase text-ink/75">{item.sale.marketplace}</td>
                <td className="px-3 py-3.5 text-center">
                  <span className="block font-sans text-xs font-bold text-ink">{item.sale.product_name}</span>
                  <span className="mt-1 block font-mono text-[10px] text-ink/50">{shortId(item.sale.product_id)}</span>
                </td>
                <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">{formatQuantity(item.qty)}</td>
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatMoney(item.sale.unit_price)}</td>
                <td className="max-w-[200px] truncate px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{item.reason}</td>
                <td className="max-w-[160px] truncate px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{item.external_id}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {items.length > 0 && (
        <div className="flex items-center justify-between border-t-2 border-ink/10 px-4 py-3">
          <p className="font-mono text-[11px] font-bold uppercase text-ink/60">Страница {page} из {totalPages}</p>
          <Pagination currentPage={page} totalPages={totalPages} onPageChange={setPage} />
        </div>
      )}
    </section>
  );
}
