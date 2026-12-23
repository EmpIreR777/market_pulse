'use client';

import { useState, type FormEvent } from 'react';
import { Button } from '@/components/ui/Button';
import { cn } from '@/lib/utils';

interface DateFilterProps {
  from: string | null;
  to: string | null;
  onChange: (from: string | null, to: string | null) => void;
  className?: string;
}

export function DateFilter({ from, to, onChange, className }: DateFilterProps) {
  const [fromValue, setFromValue] = useState(from ?? '');
  const [toValue, setToValue] = useState(to ?? '');
  const [dirty, setDirty] = useState(false);

  const handleChange = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setDirty(true);
    onChange(fromValue || null, toValue || null);
  };

  const handleReset = () => {
    setFromValue('');
    setToValue('');
    setDirty(false);
    onChange(null, null);
  };

  const active = dirty && (fromValue !== '' || toValue !== '');

  return (
    <div className={cn('mt-8', className)}>
      <form onSubmit={handleChange} className="inline-flex items-center gap-3">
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
          {active ? 'Применить' : 'Показать'}
        </Button>
        {active && (
          <Button variant="ghost" size="sm" onClick={handleReset}>
            Сбросить
          </Button>
        )}
      </form>
    </div>
  );
}
