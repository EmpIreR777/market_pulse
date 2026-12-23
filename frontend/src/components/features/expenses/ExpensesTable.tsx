'use client';

import { useEffect, useState, type FormEvent } from 'react';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { Pagination } from '@/components/ui/Pagination';
import { Spinner } from '@/components/ui/Spinner';
import { useCreateExpense, useExpenses } from '@/hooks/useExpenses';
import { useDateFilter } from '@/hooks/useDateFilter';
import { cn, formatDate, formatMoney } from '@/lib/utils';
import type { ExpenseResponse } from '@/types/expense';

const PAGE_SIZE = 10;
const INITIAL_FORM = {
  sale_id: '',
  marketplace: '',
  product_id: '',
  commission: '',
  logistics: '',
  advertising: '',
  external_id: '',
};
const COLUMNS = ['Создан', 'ID продажи', 'Площадка', 'Товар', 'Комиссия, ₽', 'Логистика, ₽', 'Реклама, ₽', 'Внешний ID'];

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

export function ExpensesTable({ className }: { className?: string }) {
  const { from, to } = useDateFilter();
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ ...INITIAL_FORM });
  const [error, setError] = useState<string | null>(null);
  const { data, isLoading, isError, refetch } = useExpenses(from, to, page, PAGE_SIZE);
  const { mutateAsync: createExpense, isPending: isCreating } = useCreateExpense();
  const items: ExpenseResponse[] = data?.items ?? [];
  const totalPages = data?.page_size ? Math.ceil(data.total / data.page_size) : 1;

  useEffect(() => {
    setPage(1);
  }, [from, to]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    if (
      !form.sale_id.trim() ||
      !form.marketplace.trim() ||
      !form.product_id.trim() ||
      !form.external_id.trim() ||
      !form.commission.trim() ||
      !form.logistics.trim() ||
      !form.advertising.trim()
    ) {
      setError('Заполните все поля');
      return;
    }

    const amounts = [form.commission, form.logistics, form.advertising].map(Number);
    if (amounts.some((amount) => !Number.isInteger(amount) || amount < 0)) {
      setError('Расходы должны быть целыми числами не меньше нуля');
      return;
    }

    try {
      await createExpense({
        sale_id: form.sale_id.trim(),
        marketplace: form.marketplace.trim(),
        product_id: form.product_id.trim(),
        commission: amounts[0],
        logistics: amounts[1],
        advertising: amounts[2],
        external_id: form.external_id.trim(),
      });
      setForm({ ...INITIAL_FORM });
      setOpen(false);
      setPage(1);
    } catch (cause: unknown) {
      setError(
        typeof cause === 'object' && cause !== null && 'response' in cause
          ? String((cause as { response?: { data?: { detail?: string } } }).response?.data?.detail ?? 'Не удалось создать расход')
          : 'Не удалось создать расход',
      );
    }
  };

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="flex items-center justify-between border-b-2 border-ink bg-ink px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">Расходы</h2>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={() => void refetch()}>Обновить</Button>
          <Button onClick={() => setOpen(true)}>Добавить расход</Button>
        </div>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить расходы
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[1000px] table-fixed text-center text-sm">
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
                  Расходов пока нет
                </td>
              </tr>
            ) : items.map((item) => (
              <tr key={item.id} className="border-b-2 border-ink/10 hover:bg-paper">
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatDate(item.created_at)}</td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{shortId(item.sale_id)}</td>
                <td className="px-4 py-3.5 font-mono text-xs font-bold uppercase text-ink/75">{item.marketplace}</td>
                <td className="px-3 py-3.5 text-center">
                  <span className="block font-sans text-xs font-bold text-ink">{item.product_name}</span>
                  <span className="mt-1 block font-mono text-[10px] text-ink/50">{shortId(item.product_id)}</span>
                </td>
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatMoney(item.commission)}</td>
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatMoney(item.logistics)}</td>
                <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-bold text-ink/75">{formatMoney(item.advertising)}</td>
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

      <Modal open={open} onClose={() => setOpen(false)} title="Новый расход" className="max-w-md">
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          {error && <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">{error}</p>}
          {([
            ['expense-sale', 'ID продажи', 'sale_id', 'например cccccccc-cccc-cccc-cccc-cccccccccccc'],
            ['expense-product', 'ID товара', 'product_id', 'например 11111111-1111-1111-1111-111111111111'],
            ['expense-marketplace', 'Площадка', 'marketplace', 'ozon или wb'],
            ['expense-external', 'Внешний ID', 'external_id', 'например EXP-001'],
          ] as const).map(([id, label, key, placeholder]) => (
            <div key={id} className="flex flex-col gap-1.5">
              <label htmlFor={id} className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">{label}</label>
              <input
                id={id}
                type="text"
                value={form[key]}
                onChange={(event) => setForm({ ...form, [key]: event.target.value })}
                placeholder={placeholder}
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none focus:shadow-brutal-xs"
              />
            </div>
          ))}
          <div className="grid grid-cols-3 gap-3">
            {([
              ['expense-commission', 'Комиссия', 'commission', 'например 300'],
              ['expense-logistics', 'Логистика', 'logistics', 'например 100'],
              ['expense-advertising', 'Реклама', 'advertising', 'например 150'],
            ] as const).map(([id, label, key, placeholder]) => (
              <div key={id} className="flex flex-col gap-1.5">
                <label htmlFor={id} className="font-mono text-[10px] font-bold uppercase tracking-wider text-ink/60">{label}</label>
                <input
                  id={id}
                  type="number"
                  min="0"
                  step="1"
                  value={form[key]}
                  onChange={(event) => setForm({ ...form, [key]: event.target.value })}
                  placeholder={placeholder}
                  className="min-w-0 rounded-xl border-2 border-ink bg-white px-2 py-2.5 text-sm font-medium outline-none focus:shadow-brutal-xs"
                />
              </div>
            ))}
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button type="button" variant="secondary" onClick={() => setOpen(false)}>Отмена</Button>
            <Button type="submit" loading={isCreating}>Создать расход</Button>
          </div>
        </form>
      </Modal>
    </section>
  );
}
