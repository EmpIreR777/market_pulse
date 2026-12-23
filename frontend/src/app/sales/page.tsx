'use client';

import { Suspense } from 'react';
import { Header } from '@/components/layout/Header';
import { DateFilter } from '@/components/features/dashboard/DateFilter';
import { SalesTable } from '@/components/features/sales/SalesTable';

export const dynamic = 'force-dynamic';

function PageContent() {
  return (
    <section className="mt-10 scroll-mt-24">
      <SalesTable />
    </section>
  );
}

export default function Page() {
  return (
    <main className="mx-auto max-w-7xl px-6 pb-10 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight">
            Продажи <span className="text-outline">market_pulse</span>
            <span className="text-coral">.</span>
          </h1>
          <p className="max-w-sm border-l-4 border-lime pl-4 text-base font-semibold text-ink/60">
            Регистрация продаж по площадкам с детализацией прибыли
          </p>
        </div>
      </div>

      <Suspense fallback={<div className="mt-10 h-10 animate-pulse bg-paper-deep rounded-xl border-2 border-ink" />}>
        <DateFilter />
        <PageContent />
      </Suspense>
    </main>
  );
}
