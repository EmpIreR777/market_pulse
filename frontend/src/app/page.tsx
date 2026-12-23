'use client';

import { Suspense, useState } from 'react';
import { Header } from '@/components/layout/Header';
import { KpiCards } from '@/components/features/dashboard/KpiCards';
import { DateFilter } from '@/components/features/dashboard/DateFilter';
import { ProductAnalytics } from '@/components/features/dashboard/ProductAnalytics';
import { MarketplaceAnalytics } from '@/components/features/dashboard/MarketplaceAnalytics';
import { InventoryTable } from '@/components/features/dashboard/InventoryTable';
import { useSummary, useInventory } from '@/hooks/useAnalytics';
import { useDateFilter } from '@/hooks/useDateFilter';

export const dynamic = 'force-dynamic';

function PageContent() {
  const [detailProductId, setDetailProductId] = useState<string | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);
  const { from, to } = useDateFilter();

  const { data: summary, isLoading: summaryLoading } = useSummary(from, to);
  const { data: inventory, isLoading: inventoryLoading } = useInventory(to);

  return (
    <>
      <section id="kpi" className="mt-10 scroll-mt-24">
        <KpiCards
          summary={summary ?? null}
          inventoryCost={inventory?.reduce((sum, item) => sum + item.cost, 0) ?? 0}
          loading={summaryLoading || inventoryLoading}
        />
      </section>

      <Suspense fallback={<div className="mt-8 h-10 animate-pulse bg-paper-deep rounded-xl border-2 border-ink" />}>
        <DateFilter showReportDownload />
      </Suspense>

      <div id="analytics" className="mt-10 scroll-mt-24 flex flex-col gap-10">
        <MarketplaceAnalytics />
        <ProductAnalytics />
      </div>

      <section id="transactions" className="mt-10 scroll-mt-24">
        <InventoryTable asOfDate={to} />
      </section>
    </>
  );
}

export default function Page() {
  return (
    <main className="mx-auto max-w-7xl px-6 pb-10 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight">
            Дашборд <span className="text-outline">market_pulse</span>
            <span className="text-coral">.</span>
          </h1>
          <p className="max-w-sm border-l-4 border-lime pl-4 text-base font-semibold text-ink/60">
            Выручка, себестоимость, расходы, прибыль и остатки по товарам и площадкам
          </p>
        </div>
      </div>

      <Suspense fallback={<div className="mt-10 h-10 animate-pulse bg-paper-deep rounded-xl border-2 border-ink" />}>
        <PageContent />
      </Suspense>
    </main>
  );
}
