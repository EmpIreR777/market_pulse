'use client';

import { useState, type FormEvent } from 'react';
import { Button } from '@/components/ui/Button';
import { useDateFilter } from '@/hooks/useDateFilter';
import { cn } from '@/lib/utils';
import { analyticsService } from '@/services/analytics.service';

interface DateFilterProps {
  className?: string;
  showReportDownload?: boolean;
}

export function DateFilter({
  className,
  showReportDownload = false,
}: DateFilterProps) {
  const { from, to, setDateFilter, clearDateFilter, hasActiveFilter } =
    useDateFilter();
  const [fromValue, setFromValue] = useState(from ?? '');
  const [toValue, setToValue] = useState(to ?? '');
  const [isDownloading, setIsDownloading] = useState(false);
  const [downloadError, setDownloadError] = useState<string | null>(null);

  const handleChange = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setDateFilter(fromValue || null, toValue || null);
  };

  const handleReset = () => {
    setFromValue('');
    setToValue('');
    clearDateFilter();
  };

  const handleDownload = async () => {
    setDownloadError(null);
    setIsDownloading(true);
    try {
      const report = await analyticsService.exportReport(from, to);
      const url = URL.createObjectURL(report);
      const link = document.createElement('a');
      link.href = url;
      link.download = `market_pulse_${from ?? 'all'}_${to ?? 'all'}.xlsx`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch {
      setDownloadError('Не удалось скачать отчёт. Попробуйте ещё раз.');
    } finally {
      setIsDownloading(false);
    }
  };

  return (
    <div className={cn('mt-8', className)}>
      <form onSubmit={handleChange} className="flex flex-wrap items-center gap-3">
        <label htmlFor="date-from" className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60 shrink-0">
          Период
        </label>
        <input
          id="date-from"
          type="date"
          value={fromValue}
          onChange={(e) => setFromValue(e.target.value)}
          className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs min-w-[150px]"
        />
        <span className="font-mono text-[11px] font-bold text-ink/60 shrink-0">—</span>
        <input
          id="date-to"
          type="date"
          value={toValue}
          onChange={(e) => setToValue(e.target.value)}
          className="rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs min-w-[150px]"
        />
        <Button type="submit" size="sm">
          Применить
        </Button>
        {hasActiveFilter && (
          <Button variant="ghost" size="sm" onClick={handleReset}>
            Сбросить
          </Button>
        )}
        {showReportDownload && (
          <div className="inline-flex shrink-0 items-center gap-3">
            <span className="font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60">
              Скачать отчёт в
            </span>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              loading={isDownloading}
              onClick={handleDownload}
              aria-label="Скачать Excel-отчёт за выбранный период"
            >
              <svg viewBox="0 0 24 24" className="size-4" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                <path d="M12 3v12m0 0 4-4m-4 4-4-4M5 17v4h14v-4" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              Excel
            </Button>
          </div>
        )}
      </form>
      {showReportDownload && downloadError && (
        <p role="alert" className="mt-3 rounded-xl border-2 border-ink bg-coral/30 px-4 py-3 text-sm font-bold">
          {downloadError}
        </p>
      )}
    </div>
  );
}
