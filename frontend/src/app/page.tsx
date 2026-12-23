'use client';

import { useState } from 'react';
import { Header } from '@/components/layout/Header';
import { KpiCards } from '@/components/features/dashboard/KpiCards';
import { DateFilter } from '@/components/features/dashboard/DateFilter';
import { ProductAnalytics } from '@/components/features/dashboard/ProductAnalytics';
import { MarketplaceAnalytics } from '@/components/features/dashboard/MarketplaceAnalytics';
import { PurchasesTable } from '@/components/features/dashboard/PurchasesTable';
import { SalesTable } from '@/components/features/dashboard/SalesTable';
import { InventoryTable } from '@/components/features/dashboard/InventoryTable';
import { DetailModal } from '@/components/features/dashboard/DetailModal';
import { useSummary, useInventory } from '@/hooks/useAnalytics';

export default function Page() {
  const [from, setFrom] = useState<string | null>(null);
  const [to, setTo] = useState<string | null>(null);
  const [detailProductId, setDetailProductId] = useState<string | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);

  const { data: summary, isLoading: summaryLoading } = useSummary(from, to);
  const { data: inventory, isLoading: inventoryLoading } = useInventory();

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

      <section id="kpi" className="mt-10 scroll-mt-24">
        <KpiCards
          summary={summary ?? null}
          inventoryCost={inventory?.reduce((sum, item) => sum + item.cost, 0) ?? 0}
          loading={summaryLoading || inventoryLoading}
        />
      </section>

      <DateFilter
        from={from}
        to={to}
        onChange={(nextFrom, nextTo) => {
          setFrom(nextFrom);
          setTo(nextTo);
        }}
      />

      <div id="analytics" className="mt-10 scroll-mt-24 grid gap-10 lg:grid-cols-2">
        <ProductAnalytics from={from} to={to} />
        <MarketplaceAnalytics from={from} to={to} />
      </div>

      <section id="transactions" className="mt-10 scroll-mt-24">
        <PurchasesTable from={from} to={to} />
        <SalesTable
          from={from}
          to={to}
          onDetail={(productId) => {
            setDetailProductId(productId);
            setDetailOpen(true);
          }}
        />
        <InventoryTable />
      </section>

      <DetailModal
        open={detailOpen}
        onClose={() => setDetailOpen(false)}
        productId={detailProductId}
        from={from}
        to={to}
      />
    </main>
  );
}
