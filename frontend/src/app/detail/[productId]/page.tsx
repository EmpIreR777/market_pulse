'use client';

import { useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/Button';
import { Header } from '@/components/layout/Header';
import { Spinner } from '@/components/ui/Spinner';
import { useDetail } from '@/hooks/useAnalytics';
import { listAllExpenses } from '@/services/expenses.service';
import { formatDate, formatMoney, formatQuantity } from '@/lib/utils';
import type { DetailItem } from '@/types/analytics';
import type { ExpenseResponse } from '@/types/expense';

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

function expensesForSale(expenses: ExpenseResponse[], saleId: string): ExpenseResponse[] {
  return expenses.filter((e) => e.sale_id === saleId);
}

export default function DetailPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const productId = (params.productId as string) ?? '';
  const from = searchParams.get('from') || undefined;
  const to = searchParams.get('to') || undefined;

  const { data, isLoading, isError } = useDetail(productId, from, to);
  const items: DetailItem[] = data?.items ?? [];
  const [expenses, setExpenses] = useState<ExpenseResponse[]>([]);
  const [expensesLoading, setExpensesLoading] = useState(false);

  useEffect(() => {
    const loadExpenses = async () => {
      setExpensesLoading(true);
      try {
        const list = await listAllExpenses(from, to);
        setExpenses(list);
      } finally {
        setExpensesLoading(false);
      }
    };
    void loadExpenses();
  }, [from, to]);

  return (
    <main className="mx-auto max-w-7xl px-6 pb-10 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between mb-6">
        <div>
          <Link href="/sales" className="text-sm font-mono text-ink/60 underline underline-offset-2 hover:text-ink">
            ← Назад к продажам
          </Link>
          <h1 className="font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight mt-2">
            Детализация <span className="text-outline">market_pulse</span>
            <span className="text-coral">.</span>
          </h1>
          <p className="max-w-sm border-l-4 border-lime pl-4 text-base font-semibold text-ink/60">
            Продажи товара → расходы → прибыль
          </p>
        </div>
        <div className="flex items-end gap-2">
          <Button variant="ghost" size="sm" onClick={() => void window.print()}>
            Распечатать
          </Button>
        </div>
      </div>

      <div className="rounded-2xl border-2 border-ink bg-white shadow-brutal p-4">
        <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3 mb-4">
          <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
            Товар
          </h2>
          <p className="font-sans text-sm font-bold mt-1">{data?.product_name || shortId(productId)}</p>
          <p className="break-all font-mono text-[10px] text-paper/60 mt-1">{productId}</p>
        </div>

        {isError && (
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold mb-4">
            Не удалось загрузить детализацию
          </p>
        )}

        <div className="overflow-x-auto">
          <table className="w-full min-w-[1100px] table-fixed text-center text-sm">
            <thead>
              <tr className="border-b-2 border-ink bg-ink text-paper">
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Продажа
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Дата
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Количество, шт.
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Цена за шт., ₽
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Выручка, ₽
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Себестоимость, ₽
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Прибыль, ₽
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Расходы, ₽
                </th>
                <th className="px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  Чистая прибыль, ₽
                </th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr>
                  <td colSpan={9} className="py-20 text-center">
                    <Spinner />
                  </td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-20">
                    <div className="flex flex-col items-center gap-3">
                      <span className="-rotate-2 rounded-lg border-2 border-ink bg-sun px-3 py-1 font-mono text-xs font-bold uppercase tracking-wider shadow-brutal-xs">
                        без продаж
                      </span>
                      <p className="font-bold text-ink/50">Продаж товара за период нет</p>
                    </div>
                  </td>
                </tr>
              ) : (
                items.map((item) => {
                  const saleExpenses = expensesForSale(expenses, item.sale_id);
                  const expensesSum = saleExpenses.reduce(
                    (sum, e) => sum + e.commission + e.logistics + e.advertising,
                    0,
                  );
                  const netProfit = item.profit - expensesSum;
                  return (
                    <tr
                      key={item.sale_id}
                      className="border-b-2 border-ink/10 hover:bg-paper"
                    >
                      <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                        {shortId(item.sale_id)}
                      </td>
                      <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                        {item.sale_date ? formatDate(item.sale_date) : '—'}
                      </td>
                      <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                        {formatQuantity(item.qty)}
                      </td>
                      <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                        {formatMoney(item.unit_price)}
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
                      <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                        {formatMoney(expensesSum)}
                      </td>
                      <td className={`px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap ${netProfit < 0 ? 'text-coral' : ''}`}>
                        {formatMoney(netProfit)}
                      </td>
                    </tr>
                  );
                })
              )}
              <tr className="border-t-2 border-ink bg-ink text-paper">
                <td className="px-4 py-3.5 font-mono text-xs font-bold uppercase" colSpan={4}>
                  Итого
                </td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                  {formatMoney(items.reduce((sum, i) => sum + i.revenue, 0))}
                </td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                  {formatMoney(items.reduce((sum, i) => sum + i.cost, 0))}
                </td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                  {formatMoney(items.reduce((sum, i) => sum + i.profit, 0))}
                </td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                  {formatMoney(
                    expenses.reduce((sum, e) => sum + e.commission + e.logistics + e.advertising, 0)
                  )}
                </td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                  {formatMoney(
                    items.reduce((sum, i) => sum + i.profit, 0) -
                    expenses.reduce((sum, e) => sum + e.commission + e.logistics + e.advertising, 0)
                  )}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {expensesLoading && !isLoading && items.length > 0 && (
          <p className="text-center py-2 text-ink/60 font-mono text-sm">Загрузка расходов…</p>
        )}
      </div>
    </main>
  );
}
