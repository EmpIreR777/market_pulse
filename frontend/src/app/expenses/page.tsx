'use client';

import { Suspense } from 'react';
import { DateFilter } from '@/components/features/dashboard/DateFilter';
import { ExpensesTable } from '@/components/features/expenses/ExpensesTable';

export const dynamic = 'force-dynamic';

export default function ExpensesPage() {
  return (
    <main className="mx-auto max-w-7xl px-6 pb-10 pt-6">
      <h1 className="font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight">
        Расходы <span className="text-outline">market_pulse</span><span className="text-coral">.</span>
      </h1>
      <p className="mt-2 max-w-sm border-l-4 border-lime pl-4 text-base font-semibold text-ink/60">
        Комиссии, логистика и реклама по продажам
      </p>
      <Suspense fallback={<div className="mt-8 h-10 animate-pulse rounded-xl border-2 border-ink bg-paper-deep" />}>
        <DateFilter />
        <section className="mt-10">
          <ExpensesTable />
        </section>
      </Suspense>
    </main>
  );
}
