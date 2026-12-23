'use client';

import { cn } from '@/lib/utils';
import { formatMoney, formatPercent } from '@/lib/utils';
import type { AnalyticsSummary } from '@/types/analytics';

interface KpiCardProps {
  title: string;
  value: string | number;
  accent: 'lime' | 'coral' | 'sky' | 'sun';
  note?: string;
  negative?: boolean;
}

const ACCENT_CLASSES: Record<KpiCardProps['accent'], string> = {
  lime: 'border-t-2 border-lime text-lime',
  coral: 'border-t-2 border-coral text-coral',
  sky: 'border-t-2 border-sky text-sky',
  sun: 'border-t-2 border-sun text-sun',
};

export function KpiCard({ title, value, accent, note, negative }: KpiCardProps) {
  return (
    <div className={cn(
      'rounded-2xl border-2 border-ink bg-white shadow-brutal p-5 flex flex-col',
      ACCENT_CLASSES[accent],
    )}>
      <p className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60 mb-1">
        {title}
      </p>
      <p className={`font-display text-2xl font-bold tracking-tight ${negative ? 'text-coral' : ''}`}>
        {value}
      </p>
      {note && <p className="mt-auto font-mono text-xs text-ink/50">{note}</p>}
    </div>
  );
}

interface KpiCardsProps {
  summary: AnalyticsSummary | null;
  inventoryCost: number;
  loading: boolean;
}

const DASH = '—';

export function KpiCards({ summary, inventoryCost, loading }: KpiCardsProps) {
  const cards: KpiCardProps[] = [
    {
      title: 'Выручка',
      value: loading || !summary ? DASH : formatMoney(summary.revenue),
      accent: 'lime',
      note: 'за выбранный период',
    },
    {
      title: 'Себестоимость',
      value: loading || !summary ? DASH : formatMoney(summary.cost),
      accent: 'sky',
      note: 'стоимость проданных лотов',
    },
    {
      title: 'Расходы',
      value: loading || !summary ? DASH : formatMoney(summary.expenses),
      accent: 'sun',
      note: 'комиссия + логистика + реклама',
    },
    {
      title: 'Прибыль',
      value: loading || !summary ? DASH : formatMoney(summary.profit),
      accent: summary ? (summary.profit >= 0 ? 'lime' : 'coral') : 'sky',
      negative: summary ? summary.profit < 0 : false,
      note: 'выручка − себестоимость − расходы',
    },
    {
      title: 'Маржинальность',
      value: loading || !summary ? DASH : formatPercent(summary.margin),
      accent: summary ? (summary.margin >= 0 ? 'lime' : 'coral') : 'sky',
      negative: summary ? summary.margin < 0 : false,
      note: 'прибыль ÷ выручка × 100',
    },
    {
      title: 'Стоимость остатков',
      value: loading ? DASH : formatMoney(inventoryCost),
      accent: 'sky',
      note: 'остаточная стоимость лотов',
    },
  ];

  return (
    <section className="overflow-hidden rounded-2xl border-2 border-ink bg-white shadow-brutal">
      <div className="border-b-2 border-ink bg-ink text-paper px-4 py-3">
        <h2 className="font-mono text-[11px] font-bold uppercase tracking-[0.15em]">
          Ключевые показатели
        </h2>
      </div>
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3 lg:grid-cols-3 p-5">
        {cards.map((card, i) => (
          <KpiCard key={i} {...card} />
        ))}
      </div>
    </section>
  );
}
