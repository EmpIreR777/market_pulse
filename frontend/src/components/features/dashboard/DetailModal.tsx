'use client';

import { useEffect, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { Spinner } from '@/components/ui/Spinner';
import { useDetail } from '@/hooks/useAnalytics';
import { expensesService } from '@/services/expenses.service';
import { formatDate, formatMoney, formatQuantity } from '@/lib/utils';
import type { DetailItem } from '@/types/analytics';
import type { ExpenseResponse } from '@/types/expense';

interface DetailModalProps {
  open: boolean;
  onClose: () => void;
  productId: string | null;
  productName: string | null;
  from?: string | null;
  to?: string | null;
}

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

function expensesForSale(expenses: ExpenseResponse[], saleId: string): ExpenseResponse[] {
  return expenses.filter((e) => e.sale_id === saleId);
}

export function DetailModal({ open, onClose, productId, productName, from, to }: DetailModalProps) {
  const { data, isLoading, isError } = useDetail(productId ?? '', from, to);
  const [expenses, setExpenses] = useState<ExpenseResponse[]>([]);
  const [expensesLoading, setExpensesLoading] = useState(false);

  const items: DetailItem[] = data?.items ?? [];

  const loadExpenses = async () => {
    if (!productId) return;
    setExpensesLoading(true);
    try {
      const list = await expensesService.list(from, to, 1, 100);
      setExpenses(list.items);
    } finally {
      setExpensesLoading(false);
    }
  };

  useEffect(() => {
    if (!open || !productId) return;
    loadExpenses();
  }, [open, productId, from, to]);

  if (!open) return null;

  return (
    <Modal open={open} onClose={onClose} title="Детализация товара" className="max-w-3xl">
      {!productId && (
        <p className="text-ink/60 font-mono text-sm">Выберите товар для детализации</p>
      )}

      {productId && (
        <>
          <div className="mb-4">
            <p className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              Товар
            </p>
            <p className="font-mono text-sm font-bold truncate max-w-xs">
              {productName ?? shortId(productId ?? '')}
            </p>
          </div>

          {isError && (
            <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold mb-4">
              Не удалось загрузить детализацию
            </p>
          )}

          <div className="overflow-x-auto mb-6">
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
                    <td colSpan={9} className="py-14 text-center">
                      <Spinner />
                    </td>
                  </tr>
                ) : items.length === 0 ? (
                  <tr>
                    <td colSpan={9} className="py-14">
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
                    {formatMoney(expenses.reduce((sum, e) => sum + e.commission + e.logistics + e.advertising, 0))}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold whitespace-nowrap">
                    {formatMoney(items.reduce((sum, i) => sum + i.profit, 0) - expenses.reduce((sum, e) => sum + e.commission + e.logistics + e.advertising, 0))}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {expensesLoading && (
            <p className="text-center py-2 text-ink/60 font-mono text-sm">Загрузка расходов…</p>
          )}

          <div className="flex justify-end">
            <Button type="button" onClick={onClose}>
              Закрыть
            </Button>
          </div>
        </>
      )}
    </Modal>
  );
}
