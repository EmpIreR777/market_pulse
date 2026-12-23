# План реализации фронтенда Эпик 6 — market_pulse (отдельные маршруты)

## Контекст и текущее состояние

**Ветка:** `feature/epic-6-frontend` (от `develop`) — уже создана, закоммичен, запушён.

**Что есть сейчас (одна страница `/`):**
- `components/features/dashboard/` — 8 компонентов: `KpiCards`, `DateFilter`, `ProductAnalytics`, `MarketplaceAnalytics`, `PurchasesTable`, `SalesTable`, `InventoryTable`, `DetailModal`.
- `hooks/` — `useAnalytics`, `usePurchases`, `useSales`.
- `services/` — `analytics.service`, `purchases.service`, `sales.service`, `expenses.service`.
- `types/` — `analytics`, `purchase`, `sale`, `expense`.
- `components/ui/` — `Button`, `Badge`, `Modal`, `Spinner`.
- `Header` показывает "FileGuard" (неверное название проекта), навигация — только якоря `#kpi` / `#transactions` на ту же страницу.
- Фильтр дат — локальное состояние `useState` в `page.tsx`, не в URL.

**Бэкенд API (префикс `/api/v1`):**
- `GET /analytics/summary?from=&to=` → `AnalyticsSummary`
- `GET /analytics/products?from=&to=` → `list[ProductAnalytics]`
- `GET /analytics/marketplaces?from=&to=` → `list[MarketplaceAnalytics]`
- `GET /analytics/inventory` → `list[InventoryItem]`
- `GET /analytics/detail?product_id=&from=&to=` → `DetailResponse`
- `GET /purchases?from=&to=&page=&page_size=` → `PurchaseList`
- `POST /purchases` → `PurchaseResponse`
- `GET /sales?from=&to=&page=&page_size=` → `SaleList`
- `POST /sales` → `SaleResponse`
- `GET /expenses?from=&to=&page=&page_size=` → `ExpenseList`
- `POST /expenses` → `ExpenseResponse`

**Бэкенд модели:** `Product` (id, name), `Purchase` (product_id, purchase_date, qty, price, external_id), `Sale` (product_id, marketplace, sale_date, qty, unit_price, external_id), `Expense` (sale_id, marketplace, product_id, commission, logistics, advertising, external_id).

## Решения

1. **Отдельные маршруты (Вариант А):**
   - `/` — Дашборд: KPI + DateFilter + ProductAnalytics + MarketplaceAnalytics + InventoryTable.
   - `/purchases` — Поступления: `PurchasesTable` + форма добавления.
   - `/sales` — Продажи: `SalesTable` + форма добавления + `DetailModal` (по клику "Детализация").
   - `/inventory` — Остатки: `InventoryTable`.

2. **Фильтр дат — URL query-параметры** (`?from=YYYY-MM-DD&to=YYYY-MM-DD`), согласовано с пользователем. Сохраняется при переходах между страницами, копируется в буфер обмена с ссылкой.

3. **Header:** название проекта "market_pulse", навигационные ссылки на 4 маршрута, активная подсветка по текущему пути.

4. **Структура по `frontend/AGENT.md`:** `types → services → hooks → components(ui/layout/features) → app`, все уже на месте.

## Задачи

### 1. Перестроить навигацию (Header)
- Переименовать логотип с "FileGuard" на "market_pulse".
- Заменить якорные ссылки на `<Link>` к `/`, `/purchases`, `/sales`, `/inventory`.
- Добавить активное состояние nav-пилюли по `usePathname()`.
- Тег `<header>` оставить в стиле нео-брутализма (из AGENT.md раздел 5).

### 2. Создать Next.js маршруты (App Router)
- `app/page.tsx` — Дашборд (KPI, фильтр, две таблицы аналитики, остатки).
- `app/purchases/page.tsx` — Поступления.
- `app/sales/page.tsx` — Продажи (+ модалка детализации).
- `app/inventory/page.tsx` — Остатки.
- `app/layout.tsx` — оставить QueryProvider + Header, обновить metadata.

### 3. Перенести DateFilter в URL
- Создать shared хук `useDateFilter()` в `hooks/` — читает/пишет `searchParams` через `useRouter` / `useSearchParams`.
- Дашборд, `/purchases`, `/sales` принимают `from`/`to` из URL и передают в сервисы.
- Кнопка "Сбросить" очищает query-параметры.

### 4. Вынести DetailModal из SalesTable в маршрут /sales
- `DetailModal` остаётся в `components/features/dashboard/`.
- На странице `/sales` кнопка "Детализация" открывает модалку.
- Модалка получает `productId`, `from`, `to` и показывает детализацию продажи → лоты → расходы → прибыль.

### 5. Добавить недостающие типы/хуки/сервисы
- `types/product.ts` — `ProductResponse`, `ProductList` (если понадобится каталог товаров).
- `services/product.service.ts` — `GET /products` (если есть такой эндпоинт; если нет — пропустить).
- Убедиться, что все типы соответствуют схемам бэкенда.

### 6. Обработка ошибок и пустые состояния
- Все таблицы: loading (Spinner), error (блок bg-coral/30), empty (стикер "без данных").
- Формы: валидация полей, отображение ошибок сервера, disable кнопки во время `isPending`.

### 7. Проверка
- `npm run build` — без ошибок TypeScript.
- Дашборд открывается, KPI видны, фильтр по датам работает (URL меняется).
- Добавление поступления/продажи пересчитывает аналитику (invalidateQueries).
- Модалка детализации показывает данные.
- Открыть на порту 3000 (docker compose frontend), сверка с бэкендом :8000.

## Границы и что НЕ входит

- НЕ добавлять новые зависимости (стек зафиксирован в AGENT.md).
- НЕ менять палитру, тени, шрифты, радиусы (нео-брутализм сохраняется).
- НЕ добавлять авторизацию (в бэкенде её нет).
- НЕ добавлять страницу каталога товаров (нет отдельного роутера `/products` в бэкенде, только аналитика по товарам).
- Коммит и пуш — только после явного разрешения пользователя (это уже сделано для текущего состояния, новые изменения тоже нужно закоммитить с разрешения).

## Открытые вопросы (решены при планировании)

- Куда девать `DetailModal` при разделении на маршруты? → На страницу `/sales`, кнопка "Детализация" в строке продажи открывает её.
- Нужна ли пагинация в таблицах? → Бэкенд возвращает пагинацию, но для MVP достаточно `page_size=50/100` без рендера пагинатора. Можно добавить позже.
- Как обрабатывать `from`/`to` в формате даты? → `<input type="date">` возвращает `YYYY-MM-DD`, бэкенд принимает `datetime`. В сервисе добавлять `T00:00:00` для `from` и `T23:59:59` для `to` (или передавать как есть — бэкенд парсит ISO).
