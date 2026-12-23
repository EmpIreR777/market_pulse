'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

interface NavItem {
  href: string;
  label: string;
}

const NAV_ITEMS: NavItem[] = [
  { href: '/', label: 'Дашборд' },
  { href: '/purchases', label: 'Поступления' },
  { href: '/sales', label: 'Продажи' },
  { href: '/expenses', label: 'Расходы' },
  { href: '/returns', label: 'Возвраты' },
  { href: '/inventory', label: 'Остатки' },
];

export function Header() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-40 border-b-2 border-ink bg-paper/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-7xl flex-col items-start gap-3 px-6 py-3 lg:flex-row lg:items-center lg:justify-between">
        {/* Логотип */}
        <Link href="/" className="group flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-xl border-2 border-ink bg-ink shadow-brutal-xs transition-transform duration-150 group-hover:-rotate-6">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="size-5 text-lime"
              aria-hidden="true"
            >
              <path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6l7-3z" />
              <path d="M9.2 12.2l2 2 3.6-4" />
            </svg>
          </div>
          <div>
            <div className="font-display text-base font-extrabold tracking-tight">
              Market<span className="text-coral">_pulse</span>
            </div>
            <div className="font-mono text-[10px] uppercase tracking-[0.22em] text-ink/50">
              EXPIM дашборд
            </div>
          </div>
        </Link>

        <nav className="-translate-x-1 flex w-full flex-wrap items-center gap-1 py-1 lg:mr-2 lg:w-auto lg:flex-nowrap">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`shrink-0 rounded-full border-2 px-3 py-1.5 text-sm font-bold transition-all duration-100 ${
                  isActive
                    ? 'border-ink bg-lime shadow-brutal-xs'
                    : 'border-transparent hover:border-ink hover:bg-sun hover:shadow-brutal-xs'
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
