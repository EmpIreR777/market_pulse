# Frontend — market_pulse / EXPIM

Фронтенд дашборда управленческой аналитики EXPIM: KPI, аналитика по товарам и площадкам, остатки, закупки, продажи, фильтр по периоду, детализация, добавление поступления/продажи.

## Стек

- Next.js (App Router) + React 18 + TypeScript
- Tailwind CSS 4
- @tanstack/react-query (серверное состояние)
- axios, clsx

Без Vue 3, Vite, Pinia, vue-router.

## Дизайн-система

Нео-брутализм (сохраняется как есть): палитра, тени, шрифты (Manrope, Unbounded, JetBrains Mono), радиусы, паттерны компонентов.

## Структура

```
frontend/
├── src/
│   ├── app/           # Next.js App Router (страницы: purchases, sales, inventory, expenses, returns, detail)
│   ├── components/    # ui (Button, Badge, Modal, Spinner), layout, features
│   ├── hooks/         # React-хуки
│   ├── lib/           # api-client.ts, utils.ts
│   ├── providers/     # QueryProvider
│   ├── services/      # API-сервисы поверх axios
│   └── types/         # TypeScript типы
├── Dockerfile         # node:20-alpine, Next.js standalone
├── package.json
├── next.config.ts
├── tsconfig.json
├── postcss.config.mjs
└── README.md
```

## Переменные окружения

| Переменная | По умолчанию |
|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` |

## Запуск

Локально:
```bash
npm ci
npm run dev
```

Сборка:
```bash
npm run build
```

Docker:
```bash
make up          # db + api + web
make down
make clean
```

После `make up` фронтенд: `http://localhost:3000`.

API-клиент (`src/lib/api-client.ts`) нормализует `baseURL` к `/api/v1`. Все вызовы идут через `src/services/*`.
