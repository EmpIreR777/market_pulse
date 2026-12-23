'use client';

import { Button } from '@/components/ui/Button';
import { Spinner } from '@/components/ui/Spinner';
import { useInventory } from '@/hooks/useAnalytics';
import { cn, formatDate, formatMoney, formatQuantity } from '@/lib/utils';
import type { InventoryItem } from '@/types/analytics';

interface InventoryTableProps {
  className?: string;
  asOfDate?: string | null;
}

export function InventoryTable({ className, asOfDate }: InventoryTableProps) {
  const { data, isLoading, isError, refetch } = useInventory(asOfDate);
  const items: InventoryItem[] = data ?? [];
  const totalCost = items.reduce((sum, item) => sum + item.cost, 0);

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
          Остатки и стоимость
        </h2>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить остатки
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[650px] table-fixed text-center text-sm">
          <thead>
            <tr className="border-b-2 border-ink bg-ink text-paper">
              <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                Товар
              </th>
              <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                Остаток, шт.
              </th>
              <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                Стоимость остатка, ₽
              </th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={3} className="py-14 text-center">
                  <Spinner />
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={3} className="py-14">
                  <div className="flex flex-col items-center gap-3">
                    <span className="-rotate-2 rounded-lg border-2 border-ink bg-sun px-3 py-1 font-mono text-xs font-bold uppercase tracking-wider shadow-brutal-xs">
                      без данных
                    </span>
                    <p className="font-bold text-ink/50">Поступлений пока не зарегистрировано</p>
                  </div>
                </td>
              </tr>
            ) : (
              items.map((item) => (
                <tr key={item.product_id} className="border-b-2 border-ink/10 hover:bg-paper">
                  <td className="px-3 py-3.5 text-center">
                    <span className="block font-sans text-xs font-bold text-ink">{item.product_name}</span>
                    <span className="mt-1 block font-mono text-[10px] text-ink/50">{item.product_id.slice(0, 8)}…</span>
                  </td>
                  <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatQuantity(item.qty_remaining)}
                  </td>
                  <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.cost)}
                  </td>
                </tr>
              ))
            )}
            <tr className="border-t-2 border-ink bg-ink text-paper">
              <td className="px-3 py-3.5 font-mono text-xs font-bold uppercase">Итого</td>
              <td className="px-3 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                {formatQuantity(items.reduce((sum, item) => sum + item.qty_remaining, 0))}
              </td>
              <td className="px-3 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                {formatMoney(totalCost)}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      {!isLoading && items.length > 0 && (
        <div className="border-t-2 border-ink/10 px-4 py-3 flex items-center justify-between">
          <p className="font-mono text-[11px] font-bold uppercase text-ink/60">
            {asOfDate
              ? `Остатки на: ${formatDate(`${asOfDate}T23:59:59`)}`
              : `Обновлено: ${formatDate(new Date().toISOString())}`}
          </p>
          <Button variant="ghost" size="sm" onClick={() => void refetch()}>
            Обновить
          </Button>
        </div>
      )}
    </section>
  );
}
