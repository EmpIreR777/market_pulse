# AGENT.md — Frontend (Meeting Analyzer / here_listen)

Правила разработки **фронтенда** (Vue 3). Backend-контекст здесь не нужен — он в `backend/AGENT.md`.

---

## 0. Жёсткие правила

1. **Никаких git-операций (commit, push, merge, MR) без явного разрешения пользователя.**
   - На каждый эпик — новая ветка от `develop`; коммиты задач — только после разрешения; MR — создаёт пользователь.
2. Отметки `[x]` в `PLAN.md` и `docs/plans/*` — только после подтверждения пользователя.
3. **Дизайн-система (нео-брутализм) не меняется** — новый функционал оформляется в текущем стиле (раздел 7). Любые стилистические изменения — только с разрешения.
4. Код чистый, читаемый, без дублирования (DRY). Один и тот же класс/логика дважды = вынести.
5. Новые зависимости — только из подтверждённого стека или с разрешения.

## 1. Стек frontend (только он)

Vue 3 (Composition API) · Vite · TypeScript · Tailwind CSS 4 · Pinia · vue-router · axios · clsx · echarts · ESLint + Prettier.

Управление: `npm run dev`, `npm run build`, линт — по конфигуру проекта.

## 2. Структура

```
frontend/src/
├── main.ts              # createApp, router, pinia
├── App.vue
├── router/              # маршруты + guards
├── stores/              # Pinia: auth, meetings, analytics
├── services/            # API-модули поверх axios (auth.service.ts, meeting.service.ts, ...)
├── composables/         # useAuth, useMeetingProgress, ...
├── lib/                 # api-client.ts (axios instance), utils.ts (cn, formatDate, formatSize)
├── components/
│   ├── ui/              # общие: Button, Badge, Modal, Spinner, Toast, ConfirmDialog
│   ├── layout/          # Header, ...
│   └── features/        # доменные: meetings/, analytics/, ...
├── views/               # страницы по роутам: LoginView, DashboardView, UploadView, ...
└── styles/globals.css   # @theme дизайн-системы (СОХРАНИТЬ)
```

## 3. Vue 3 — best practices

### Компоненты
- `<script setup lang="ts">` — единственный стиль написания. Никаких Options API и `Vue.extend`.
- Именование: компоненты `PascalCase` (`MeetingCard.vue`); импорт — по алиасу `@/`.
- Один компонент — одна ответственность; шаблон читаемый (≤ ~150 строк), логика — в composable.
- Пропсы — `defineProps<{...}>()` с типами; мутабельные пропсы запрещены (никаких `defineProps` с объектными значениями по умолчанию без `withDefaults`).
- События — `defineEmits<{...}>()`; имена событий `kebab-case` в шаблоне.
- `v-model` — только на контрольных компонентах, через `defineModel` (Vue 3.4+) или modelValue/update:modelValue.
- Контент в слоты — через `<slot>`, не через `children`-пропсы.

### Реактивность
- `ref()` — по умолчанию; `reactive()` — только для объектов, которые никогда не переприсваиваются.
- `computed` — производные значения; `watch` — реакция на изменение с побочным эффектом; `watchEffect` — когда зависимости очевидны.
- Никакого `toRaw`/`markRaw` без необходимости; реактивные объекты не разворачивать в простые переменные.
- Деструктуризация реактивных объектов — только через `toRefs()`.

### Жизненный цикл и эффекты
- `onMounted` — только для side-effects DOM/сети; данные для рендера — в composable/store до монтирования, когда возможно.
- Каждый `watch`/таймер/подписка (WebSocket, setInterval) — с очисткой в `onUnmounted`.
- Логика переиспользуемая — в `src/composables/use*.ts`, не в компонентах.

### Состояние (Pinia)
- Сторы в `src/stores/`, `defineStore` с setup-функцией.
- Хранить только общее состояние: сессия/токены (auth), фильтры/список (meetings), данные графиков (analytics).
- Локальное состояние страницы (открытая модалка, введённый текст) — в компоненте/composable, не в сторе.
- Токены — в localStorage, восстановление — при старте приложения.
- Стор не делает запросы напрямую мимо services без нужды; бизнес-действия — service → store.

### Роутинг (vue-router)
- Все страницы — `src/views/`; layout именованные маршруты не требуют, но мета — обязательно: `meta: { requiresAuth: true, role: 'admin' }`.
- `router.beforeEach`: нет токена → `/login`; роль не подходит → `/` (или 403-view).
- Параметры — `useRoute().params`, реактивно через `computed`.

### Сетевой слой
- Единственный axios instance — `src/lib/api-client.ts` (baseURL нормализуется к `/api/v1`).
- Interceptor запроса: `Authorization: Bearer <access>`; interceptor ответа: 401 → refresh → повтор запроса, иначе logout + редирект.
- Ошибки — типизированные: сервис бросает нормализованную ошибку, view показывает её в Toast/форме.
- Все вызовы API — только через `src/services/*`; компоненты не вызывают axios напрямую.

### TypeScript
- Никаких `any` без комментария причины; интерфейсы ответов API — в `src/types/`.
- `strict` режим Vite/TS не ослаблять.

### Комментарии и документация
- **Не заваливать файл шапкой-комментарием и простынями JSDoc/docstring на каждый компонент, проп и метод.** Комментарий пишется только там, где он осмыслен.
- Комментарий объясняет **«почему»** (не «что» — это видно из кода): неочевидное поведение, обходной путь, бизнес-правило, причина костыля.
- Лучше один ёмкий, при необходимости чуть более длинный комментарий «почему», чем десять строк очевидного «что». Не дублировать комментарием то, что уже сказано именем пропса/функции/переменной.
- Имя типа и пропа часто самодостаточно (самодокументируемый код) — тогда docstring не нужен. Короткий JSDoc — только если назначение неочевидно из имени.
- Язык комментариев — единообразно по проекту.

## 4. Tailwind CSS 4

- Конфигурация — в CSS: `@import "tailwindcss"` + `@theme {...}` в `src/styles/globals.css`. Никакого `tailwind.config.js` (v4).
- Классы — прямо в шаблоне; повторяющуюся группу классов — в переменную модуля (`const baseCard = '...cn(...)'`) или в общий компонент.
- `cn()` (clsx) — для условных классов и мержа `className`.
- Производные классы и нестандартные значения — через `[...]`-синтаксис, не через inline-стили.
- Inline-стили — только для динамики, которую нельзя выразить классами (поворот стикера из данных и т.п.).
- Пользовательские утилиты — через `@utility` (пример: `text-outline`).

## 5. WebSocket и реалтайм

- `src/composables/useMeetingProgress.ts`: подключение `ws(s)://.../ws/meetings/{id}?token=...`.
- Сообщения обновляют `stage`, `progress`, `message`, `error`; финальные (`done`/`failed`/`cancelled`) — закрытие сокета.
- Fallback: не подключился за 3 с → polling `GET /meetings/{id}/status` каждые 10 с; после восстановления WS — polling останавливается.
- Обязательная очистка подписки/таймеров в `onUnmounted`.
- Прогресс — везде один и тот же компонент `ProgressBar.vue`, не копировать разметку.

## 6. ДИЗАЙН-СИСТЕМА — СОХРАНЯТЬ КАК ЕСТЬ (нео-брутализм)

Текущий стиль (переносится в Vue **без стилистических изменений**):

- **Палитра** (`@theme`): `--color-paper #fff9ee`, `--color-paper-deep #f4ebd9`, `--color-ink #17130e`, `--color-lime #c6f24e`, `--color-coral #ff6b5e`, `--color-sky #74a9ff`, `--color-sun #ffd43b`, `--color-bubble #ff8fd8`, `--color-grape #b78cff`.
- **Тени:** `shadow-brutal-xs` (2px), `shadow-brutal-sm` (3px), `shadow-brutal` (5px), `shadow-brutal-lg` (8px) — offset в цвет ink.
- **Шрифты:** Manrope (`--font-sans`), Unbounded (`--font-display`), JetBrains Mono (`--font-mono`); переменные `--font-manrope`, `--font-unbounded`, `--font-jetbrains` (Google Fonts, latin+cyrillic).
- **Анимации:** `animate-marquee`, `animate-pop`, `animate-dot-bounce`; утилита `text-outline`.
- **Body:** фон paper с radial-gradient точками (22px), `::selection` — lime, скроллбар ink/paper-deep.

**Эталонные паттерны (классы переносить 1-в-1 из текущих компонентов):**
- Кнопка (`ui/Button.vue`): `inline-flex items-center justify-center gap-2 rounded-full border-2 border-ink font-bold uppercase tracking-wide transition-all duration-100` + варианты `bg-lime text-ink` / `bg-white` / `bg-coral` / ghost + press-effect `hover:-translate-x-0.5 hover:-translate-y-0.5 hover:shadow-brutal-sm active:translate-none active:shadow-none`; размеры `px-3.5 py-1.5 text-xs` / `px-5 py-2.5 text-sm`; `loading` → инлайн-SVG спиннер; `disabled:opacity-40`.
- Бейдж (`ui/Badge.vue`): `inline-flex items-center rounded-full border-2 border-ink px-2.5 py-0.5 text-[11px] font-bold uppercase tracking-wide shadow-brutal-xs`; варианты default=white, success=lime, warning=sun, danger=coral, info=sky.
- Панель/карточка: `rounded-2xl border-2 border-ink bg-white shadow-brutal`; hover `-translate-y-1 shadow-brutal-lg`.
- Модалка (`ui/Modal.vue`): backdrop `absolute inset-0 bg-ink/50`; панель `animate-pop rounded-2xl border-2 border-ink bg-paper shadow-brutal-lg`; шапка `border-b-2 border-ink px-6 py-4`; закрытие по Esc и клику на backdrop.
- Таблица: контейнер-панель; `thead tr border-b-2 border-ink bg-ink text-paper`; ячейки `px-4 py-3 font-mono text-[11px] font-bold uppercase tracking-[0.15em]`; hover строк — `bg-paper`.
- Hero-заголовок: `font-display text-3xl font-extrabold uppercase leading-[1.05] tracking-tight` + акцент `text-outline` + точка `text-coral`.
- Лоадер (`ui/Spinner.vue`): три точки dot-bounce lime/sun/coral `size-2.5 rounded-[4px] border-2 border-ink`, задержки через `[animation-delay:...]`.
- Инпут: `rounded-xl border-2 border-ink bg-white px-3.5 py-2.5 text-sm font-medium outline-none transition-all duration-100 placeholder:text-ink/30 focus:shadow-brutal-xs`; лейбл `font-mono text-[11px] font-bold uppercase tracking-wider text-ink/60`.
- Ошибка: `rounded-xl border-2 border-ink bg-coral/30 px-4 py-3 text-sm font-bold`.
- Стикер: `rounded-md border-2 border-ink bg-white px-2 py-0.5 font-mono text-[10px] font-bold uppercase shadow-brutal-xs` + поворот (`-rotate-2`, `rotate-2`).
- Nav-пилюля: `rounded-full border-2 border-transparent px-4 py-1.5 text-sm font-bold hover:border-ink hover:bg-lime hover:shadow-brutal-xs`.
- Drag & drop-зона: `rounded-xl border-2 border-dashed border-ink/50 bg-paper-deep/50 hover:border-ink hover:bg-lime/25`.
- Контейнер страницы: `mx-auto max-w-7xl px-6`; footer — `border-t-2 border-ink font-mono text-[10px] uppercase tracking-[0.25em] text-ink/50`.
- Иконки — inline SVG (currentColor), никаких эмодзи вместо иконок.

**Запрещено:** менять палитру, тени, шрифты, радиусы; заменять brutal-тени на мягкие/градиенты/blur; вводить новые «красивые» цвета вне палитры; Material/Bootstrap-подходы. Всё новое — в этих же паттернах.

## 7. Доступность и качество

- Интерактивные элементы — `type="button"` по умолчанию, фокус-стили (`focus-visible:ring-2 ring-ink`).
- Модалки — `role="dialog"`, `aria-modal`, `aria-label` у иконочных кнопок; лоадер — `role="status"`.
- Изображения/декоративный SVG — `aria-hidden`.
- Пустые состояния, ошибки, loading — всегда (не «пустая таблица»).

## 8. Чек-лист перед завершением задачи

- [ ] `<script setup lang="ts">`, без `any`, типы в `src/types/`.
- [ ] Логика в composables/services/stores, компоненты презентационные.
- [ ] Сайд-эффекты (WS, таймеры) чистятся в `onUnmounted`.
- [ ] Роут-guard: авторизация и роли проверяются.
- [ ] Стили соответствуют разделу 6 (палитра/тени/шрифты не тронуты, новые элементы — в паттернах).
- [ ] `npm run build` проходит, ошибок консоли нет.
- [ ] `[x]` в плане — только после подтверждения пользователя.
- [ ] Git: ветка от `develop`, коммит — только с разрешения, MR — создаёт пользователь.

