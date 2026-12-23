'use client';

import { useState, type FormEvent } from 'react';
import Link from 'next/link';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { Spinner } from '@/components/ui/Spinner';
import { Pagination } from '@/components/ui/Pagination';
import { useSales, useCreateSale } from '@/hooks/useSales';
import { useDateFilter } from '@/hooks/useDateFilter';
import { cn } from '@/lib/utils';
import { formatDate, formatMoney, formatQuantity } from '@/lib/utils';
import type { SaleResponse } from '@/types/sale';

const COLUMNS = ['Дата', 'Площадка', 'ID продажи', 'Товар', 'Количество, шт.', 'Цена за шт., ₽', 'Выручка, ₽', 'Внешний ID', 'Действия'];

const INITIAL_FORM = {
  product_id: '',
  marketplace: '',
  sale_date: '',
  qty: '',
  unit_price: '',
  external_id: '',
};

function shortId(id: string): string {
  return `${id.slice(0, 8)}…`;
}

interface SalesTableProps {
  className?: string;
}

export function SalesTable({ className }: SalesTableProps) {
  const { from, to } = useDateFilter();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ ...INITIAL_FORM });
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const PAGE_SIZE = 50;
  const { data, isLoading, isError, refetch } = useSales(from, to, page, PAGE_SIZE);
  const { mutate: createSale, isPending: isCreating } = useCreateSale();

  const items: SaleResponse[] = data?.items ?? [];
  const totalPages = data?.page_size ? Math.ceil(data.total / data.page_size) : 1;

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    if (
      !form.product_id.trim() ||
      !form.marketplace.trim() ||
      !form.sale_date ||
      !form.qty.trim() ||
      !form.unit_price.trim() ||
      !form.external_id.trim()
    ) {
      setError('Заполните все поля');
      return;
    }
    const qty = Number(form.qty);
    const unitPrice = Number(form.unit_price);
    if (!Number.isFinite(qty) || qty <= 0 || !Number.isFinite(unitPrice) || unitPrice <= 0) {
      setError('Кол-во и цена должны быть больше нуля');
      return;
    }
    try {
      await createSale({
        product_id: form.product_id.trim(),
        marketplace: form.marketplace.trim(),
        sale_date: `${form.sale_date}T00:00:00`,
        qty,
        unit_price: unitPrice,
        external_id: form.external_id.trim(),
      });
      setForm({ ...INITIAL_FORM });
      setOpen(false);
      setPage(1);
      void refetch();
    } catch (err: unknown) {
      setError(
        typeof err === 'object' && err !== null && 'response' in err
          ? String((err as { response?: { data?: { detail?: string } } }).response?.data?.detail ?? 'Не удалось создать продажу')
          : 'Не удалось создать продажу',
      );
    }
  };

  return (
    <section className={cn('overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal', className)}>
      <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3 flex items-center justify-between">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
          Продажи
        </h2>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={() => void refetch()}>
            Обновить
          </Button>
          <Button onClick={() => setOpen(true)}>Добавить продажу</Button>
        </div>
      </div>

      {isError && (
        <div className="px-4 pt-3">
          <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
            Не удалось загрузить продажи
          </p>
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[1200px] table-fixed text-center text-sm">
          <thead>
            <tr className="border-b-2 border-ink bg-ink text-paper">
              {COLUMNS.map((col) => (
                <th key={col} className="break-words px-3 py-3 text-center font-mono text-[11px] font-bold uppercase tracking-[0.1em]">
                  {col}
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
                    <p className="font-bold text-ink/50">Продаж пока нет</p>
                  </div>
                </td>
              </tr>
            ) : (
              items.map((item) => (
                <tr key={item.id} className="border-b-2 border-ink/10 hover:bg-paper">
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatDate(item.sale_date)}
                  </td>
                  <td className="px-3 py-3.5 font-mono text-xs font-bold text-ink/75 uppercase tracking-[0.1em]">
                    {item.marketplace}
                  </td>
                  <td className="break-all px-3 py-3.5 font-mono text-xs font-bold text-ink/75">
                    {item.id}
                  </td>
                  <td className="px-3 py-3.5 text-center">
                    <span className="block font-sans text-xs font-bold text-ink">{item.product_name}</span>
                    <span className="mt-1 block font-mono text-[10px] text-ink/50">{shortId(item.product_id)}</span>
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatQuantity(item.qty)}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.unit_price)}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 whitespace-nowrap">
                    {formatMoney(item.qty * item.unit_price)}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-xs font-bold text-ink/75 truncate max-w-[140px]">
                    {item.external_id}
                  </td>
                  <td className="px-4 py-3.5">
                    <Link
                      href={
                        from || to
                          ? `/detail/${item.product_id}?${new URLSearchParams({
                              ...(from ? { from } : {}),
                              ...(to ? { to } : {}),
                            }).toString()}`
                          : `/detail/${item.product_id}`
                      }
                    >
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        title="Детализация продажи"
                      >
                        Детализация
                      </Button>
                    </Link>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {items.length > 0 && (
        <div className="border-t-2 border-ink/10 px-4 py-3 flex items-center justify-between">
          <p className="font-mono text-[11px] font-bold uppercase text-ink/60">
            Страница {page} из {totalPages}
          </p>
          <Pagination currentPage={page} totalPages={totalPages} onPageChange={setPage} />
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Новая продажа" className="max-w-md">
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          {error && (
            <p className="rounded-xl border-2 border-ink bg-coral/30 px-3 py-2 text-sm font-bold">
              {error}
            </p>
          )}
          <div className="flex flex-col gap-1.5">
            <label htmlFor="sale-product" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              ID товара
            </label>
            <input
                id="sale-product"
                type="text"
                value={form.product_id}
                onChange={(e) => setForm({ ...form, product_id: e.target.value })}
                placeholder="например 11111111-1111-1111-1111-111111111111"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
          </div>
          <div className="flex flex-col gap-1.5">
            <label htmlFor="sale-marketplace" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              Площадка
            </label>
            <input
                id="sale-marketplace"
                type="text"
                value={form.marketplace}
                onChange={(e) => setForm({ ...form, marketplace: e.target.value })}
                placeholder="ozon или wb"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
          </div>
          <div className="flex flex-col gap-1.5">
            <label htmlFor="sale-date" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              Дата продажи
            </label>
            <input
                id="sale-date"
                type="date"
                value={form.sale_date}
                onChange={(e) => setForm({ ...form, sale_date: e.target.value })}
                placeholder="ГГГГ-ММ-ДД"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="flex flex-col gap-1.5">
              <label htmlFor="sale-qty" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
                Количество, шт.
              </label>
              <input
                id="sale-qty"
                type="number"
                min="1"
                value={form.qty}
                onChange={(e) => setForm({ ...form, qty: e.target.value })}
                placeholder="например 2"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="sale-unit-price" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
                Цена за шт., ₽
              </label>
              <input
                id="sale-unit-price"
                type="number"
                min="1"
                value={form.unit_price}
                onChange={(e) => setForm({ ...form, unit_price: e.target.value })}
                placeholder="например 1500"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
            </div>
          </div>
          <div className="flex flex-col gap-1.5">
            <label htmlFor="sale-external" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              Внешний ID
            </label>
            <input
                id="sale-external"
                type="text"
                value={form.external_id}
                onChange={(e) => setForm({ ...form, external_id: e.target.value })}
                placeholder="например SAL-001"
                className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs"
              />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button type="button" variant="secondary" onClick={() => setOpen(false)}>
              Отмена
            </Button>
            <Button type="submit" loading={isCreating}>
              Создать продажу
            </Button>
          </div>
        </form>
      </Modal>
    </section>
  );
}
