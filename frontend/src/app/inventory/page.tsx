'use client';

import { Header } from '@/components/layout/Header';
import { InventoryTable } from '@/components/features/dashboard/InventoryTable';

export default function Page() {
  return (
    <main className="mx-auto max-w-7xl px-6 pb-10 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight">
            Остатки <span className="text-outline">market_pulse</span>
            <span className="text-coral">.</span>
          </h1>
          <p className="max-w-sm border-l-4 border-lime pl-4 text-base font-semibold text-ink/60">
            Остаточные количества и стоимость лотов на складе
          </p>
        </div>
      </div>

      <section className="mt-10 scroll-mt-24">
        <InventoryTable />
      </section>
    </main>
  );
}
