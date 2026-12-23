'use client';

import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Spinner } from '@/components/ui/Spinner';
import { useMarketplaces } from '@/hooks/useAnalytics';
import { cn } from '@/lib/utils';
import { formatDate, formatMoney, formatPercent } from '@/lib/utils';
import type { MarketplaceAnalytics } from '@/types/analytics';

interface MarketplaceAnalyticsProps {
  from?: string | null;
  to?: string | null;
  className?: string;
}

export function MarketplaceAnalytics({ from, to, className }: MarketplaceAnalyticsProps) {
  const { data, isLoading, isError, refetch } = useMarketplaces(from, to);
  const items: MarketplaceAnalytics[] = data ?? [];

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
          Аналитика по площадкам
        </h2>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить аналитику по площадкам
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[620px] text-sm">
          <thead>
            <tr className="border-b-2 border-ink bg-ink text-paper">
              <th className="px-4 py-3 text-left font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
                Площадка
              </th>
              <th className="px-4 py-3 text-left font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
                Выручка
              </th>
              <th className="px-4 py-3 text-left font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
                Себестоимость
              </th>
              <th className="px-4 py-3 text-left font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
                Прибыль
              </th>
              <th className="px-4 py-3 text-left font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
                Маржа
              </th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={5} className="py-14 text-center">
                  <Spinner />
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-14">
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
                <tr key={item.marketplace} className="border-b-2 border-ink/10 hover:bg-paper">
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 uppercase tracking-[0.1em]">
                    {item.marketplace}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.revenue)}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.cost)}
                  </td>
                  <td className={`px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap ${item.profit < 0 ? 'text-coral' : ''}`}>
                    {formatMoney(item.profit)}
                  </td>
                  <td className="px-4 py-3.5">
                    <Badge variant={item.margin >= 0 ? 'success' : 'danger'}>
                      {formatPercent(item.margin)}
                    </Badge>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {!isLoading && items.length > 0 && (
        <div className="border-t-2 border-ink/10 px-4 py-3 flex items-center justify-between">
          <p className="font-mono text-[11px] font-bold uppercase text-ink/60">
            Исправлено: {formatDate(new Date().toISOString())}
          </p>
          <Button variant="ghost" size="sm" onClick={() => void refetch()}>
            Обновить
          </Button>
        </div>
      )}
    </section>
  );
}
