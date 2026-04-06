# Архитектура проекта: CS2 Grenades Site

Аналог csnades.gg — платформа для просмотра и создания раскидок гранат CS2.

**Стек:** Django + Django REST Framework + PostgreSQL + Next.js/React

---

## 1. Структура базы данных

> **Примечание:** Django сам создаст таблицы с префиксом `<appname>_`. Поля `id`, `created_at` (`auto_now_add`), `updated_at` (`auto_now`) добавляются автоматически через модели.

### Таблицы

#### `users` (CustomUser — наследуемся от AbstractUser)
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `username` | VARCHAR(50) UNIQUE | Логин пользователя |
| `email` | VARCHAR(255) UNIQUE | Email |
| `password` | VARCHAR(255) | Хэш пароля (Django PBKDF2 / bcrypt) |
| `avatar` | ImageField (upload_to='avatars/') | Аватар пользователя |
| `role` | ENUM('user', 'moderator', 'admin') | Роль (через Group/Permission или custom field) |
| `is_active` | BOOLEAN | Активен ли пользователь |
| `date_joined` | TIMESTAMP | Дата регистрации (авто) |

#### `maps`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `name` | VARCHAR(50) UNIQUE | Название карты (dust2, mirage, inferno...) |
| `display_name` | VARCHAR(50) | Отображаемое название (Dust II, Mirage...) |
| `image` | ImageField | Изображение карты |
| `is_active` | BOOLEAN | Активна ли карта в пуле |
| `created_at` | TIMESTAMP | Дата добавления (авто) |

#### `grenade_types`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `name` | VARCHAR(50) UNIQUE | Тип гранаты (smoke, flash, molly, he, decoy) |
| `icon` | ImageField | Иконка гранаты |
| `display_name` | VARCHAR(50) | Отображаемое название |

#### `lineups`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `map` | UUID (FK -> maps.id) | Карта |
| `grenade_type` | UUID (FK -> grenade_types.id) | Тип гранаты |
| `author` | UUID (FK -> users.id) | Автор раскидки |
| `title` | VARCHAR(200) | Заголовок (напр. "Smoke A-site from CT spawn") |
| `description` | TextField | Описание |
| `side` | ENUM('ct', 't') | Сторона |
| `video_url` | VARCHAR(500) | URL видео (YouTube embed) |
| `thumbnail` | ImageField | Превью |
| `tags` | ArrayField / ManyToMany | Теги (a-site, b-site, mid...) |
| `difficulty` | ENUM('easy', 'medium', 'hard') | Сложность выполнения |
| `is_approved` | BOOLEAN | Одобрено модератором |
| `views_count` | IntegerField DEFAULT 0 | Количество просмотров |
| `created_at` | TIMESTAMP | Дата создания (авто) |
| `updated_at` | TIMESTAMP | Дата обновления (авто) |

#### `lineup_ratings`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `lineup` | UUID (FK -> lineups.id) | Раскидка |
| `user` | UUID (FK -> users.id) | Пользователь |
| `vote` | SmallIntegerField (+1 или -1) | Голос |
| `created_at` | TIMESTAMP | Дата голосования (авто) |
| **UniqueConstraint** | `(lineup, user)` | Один голос на раскидку |

#### `comments`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `lineup` | UUID (FK -> lineups.id) | Раскидка |
| `user` | UUID (FK -> users.id) | Автор комментария |
| `parent` | UUID (FK -> comments.id, null=True) | ID родительского комментария (для ответов) |
| `content` | TextField | Текст комментария |
| `created_at` | TIMESTAMP | Дата создания (авто) |
| `updated_at` | TIMESTAMP | Дата обновления (авто) |

#### `favorites`
| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | UUID (PK, default=uuid7) | Уникальный идентификатор |
| `user` | UUID (FK -> users.id) | Пользователь |
| `lineup` | UUID (FK -> lineups.id) | Раскидка |
| `created_at` | TIMESTAMP | Дата добавления (авто) |
| **UniqueConstraint** | `(user, lineup)` | |

---

### ER-диаграмма (связи)

```
users 1──N lineups
users 1──N comments
users 1──N lineup_ratings
users 1──N favorites

maps 1──N lineups
grenade_types 1──N lineups

lineups 1──N lineup_ratings
lineups 1──N comments
lineups N──M favorites (через favorites)

comments 1──N comments (self-referencing для ответов)
```

---

## 2. API Endpoints (Django REST Framework)

> Базовый URL: `/api/v1/`
> Используем ViewSets + DefaultRouter для стандартных CRUD операций.

### Auth (djoser или simplejwt)
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| POST | `/api/v1/auth/users/` | Регистрация | Публичный |
| POST | `/api/v1/auth/jwt/create/` | Вход (возвращает access + refresh token) | Публичный |
| POST | `/api/v1/auth/jwt/refresh/` | Обновить access token | Публичный |
| POST | `/api/v1/auth/users/logout/` | Выход | Авторизованный |
| GET | `/api/v1/auth/users/me/` | Текущий пользователь | Авторизованный |
| PUT | `/api/v1/auth/users/me/` | Обновить профиль | Авторизованный |

### Maps
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/maps/` | Список всех карт | Публичный |
| GET | `/api/v1/maps/{map_id}/` | Детали карты | Публичный |

### Grenade Types
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/grenade-types/` | Список типов гранат | Публичный |

### Lineups (ViewSet с кастомными action)
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/lineups/` | Список раскидок (с фильтрацией, пагинацией) | Публичный |
| GET | `/api/v1/lineups/{lineup_id}/` | Детали раскидки | Публичный |
| POST | `/api/v1/lineups/` | Создание раскидки | Авторизованный |
| PUT | `/api/v1/lineups/{lineup_id}/` | Обновление раскидки | Автор (или модератор) |
| DELETE | `/api/v1/lineups/{lineup_id}/` | Удаление раскидки | Автор (или модератор/админ) |
| GET | `/api/v1/lineups/popular/` | Популярные раскидки | Публичный |
| GET | `/api/v1/lineups/recent/` | Последние раскидки | Публичный |

#### Query параметры для GET `/api/v1/lineups/`:
- `map` — фильтр по карте (slug/id)
- `grenade_type` — фильтр по типу гранаты
- `side` — фильтр по стороне (ct/t)
- `difficulty` — фильтр по сложности
- `tags` — фильтр по тегам
- `search` — текстовый поиск по title/description (SearchFilter)
- `ordering` — сортировка (rating, views, created_at)
- `page` — страница (пагинация PageNumberPagination)

### Ratings
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| POST | `/api/v1/lineups/{lineup_id}/rate/` | Голосовать (+1/-1) | Авторизованный |
| GET | `/api/v1/lineups/{lineup_id}/rating/` | Получить рейтинг и свой голос | Публичный / Авторизованный |

### Comments
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/lineups/{lineup_id}/comments/` | Комментарии к раскидке (древовидные) | Публичный |
| POST | `/api/v1/lineups/{lineup_id}/comments/` | Добавить комментарий | Авторизованный |
| PUT | `/api/v1/comments/{comment_id}/` | Редактировать комментарий | Автор |
| DELETE | `/api/v1/comments/{comment_id}/` | Удалить комментарий | Автор / Модератор |

### Favorites
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| POST | `/api/v1/lineups/{lineup_id}/favorite/` | Добавить в избранное | Авторизованный |
| DELETE | `/api/v1/lineups/{lineup_id}/favorite/` | Убрать из избранного | Авторизованный |
| GET | `/api/v1/users/me/favorites/` | Избранные раскидки пользователя | Авторизованный |

### Users
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/users/{user_id}/` | Профиль пользователя | Публичный |
| GET | `/api/v1/users/{user_id}/lineups/` | Раскидки пользователя | Публичный |

### Admin (модерация — можно использовать Django Admin или отдельные endpoints)
| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/v1/admin/lineups/pending/` | Раскидки на модерации | Модератор+ |
| PUT | `/api/v1/admin/lineups/{lineup_id}/approve/` | Одобрить раскидку | Модератор+ |
| PUT | `/api/v1/admin/lineups/{lineup_id}/reject/` | Отклонить раскидку | Модератор+ |

> **Django Admin** — готовая админка уже включена. Можно использовать для модерации без написания API.

---

## 3. Структура папок — Backend (Django + DRF)

```
backend/
├── config/                         # Django project (settings, urls, wsgi, asgi)
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py                 # Базовые настройки
│   │   ├── local.py                # Локальные настройки (dev)
│   │   └── production.py           # Продакшн настройки
│   ├── urls.py                     # Главный URL роутинг
│   ├── wsgi.py
│   └── asgi.py
│
├── apps/                           # Django приложения
│   ├── __init__.py
│   │
│   ├── accounts/                   # Пользователи и аутентификация
│   │   ├── __init__.py
│   │   ├── models.py               # CustomUser
│   │   ├── serializers.py          # Pydantic-подобные схемы (DRF serializers)
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py
│   │   ├── permissions.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       └── test_views.py
│   │
│   ├── maps/                       # Карты
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py
│   │   └── tests/
│   │
│   ├── grenades/                   # Типы гранат
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests/
│   │
│   ├── lineups/                    # Раскидки (основное приложение)
│   │   ├── __init__.py
│   │   ├── models.py               # Lineup, LineupRating, Comment, Favorite
│   │   ├── serializers.py
│   │   ├── views.py                # LineupViewSet + кастомные action
│   │   ├── urls.py
│   │   ├── services.py             # Бизнес-логика (рейтинг, фильтрация)
│   │   ├── filters.py              # django-filter фильтры
│   │   ├── permissions.py          # IsAuthorOrReadOnly, IsModerator
│   │   └── tests/
│   │
│   └── core/                       # Общие утилиты
│       ├── __init__.py
│       ├── models.py               # Абстрактные базовые модели (TimeStampedModel)
│       ├── exceptions.py           # Кастомные исключения
│       ├── pagination.py           # Кастомная пагинация
│       └── utils.py                # Утилиты (youtube URL helper и т.д.)
│
├── media/                          # Загруженные файлы (аватары, превью)
│   ├── avatars/
│   ├── map_images/
│   └── thumbnails/
│
├── static/                         # Статические файлы (для админки)
│
├── requirements/
│   ├── base.txt                    # Базовые зависимости
│   ├── local.txt                   # + dev зависимости
│   └── production.txt              # + prod зависимости
│
├── manage.py
├── .env                            # Переменные окружения
├── .env.example                    # Пример переменных
├── Dockerfile
├── docker-compose.yml              # Django + PostgreSQL
└── pytest.ini                      # Настройки pytest
```

---

## 4. Структура папок — Frontend (Next.js)

```
frontend/
├── public/
│   ├── images/
│   │   ├── maps/                   # Изображения карт
│   │   └── grenade-icons/          # Иконки гранат
│   └── favicon.ico
│
├── src/
│   ├── app/                        # Next.js App Router
│   │   ├── layout.tsx              # Корневой layout
│   │   ├── page.tsx                # Главная страница
│   │   ├── globals.css             # Глобальные стили
│   │   │
│   │   ├── (main)/                 # Route group — основные страницы
│   │   │   ├── maps/
│   │   │   │   └── page.tsx        # Список карт
│   │   │   │
│   │   │   ├── maps/[mapName]/
│   │   │   │   └── page.tsx        # Страница карты (сетка раскидок)
│   │   │   │
│   │   │   ├── lineup/[id]/
│   │   │   │   └── page.tsx        # Детальная страница раскидки
│   │   │   │
│   │   │   ├── popular/
│   │   │   │   └── page.tsx        # Популярные раскидки
│   │   │   │
│   │   │   └── search/
│   │   │       └── page.tsx        # Результаты поиска
│   │   │
│   │   ├── auth/
│   │   │   ├── login/
│   │   │   │   └── page.tsx        # Страница входа
│   │   │   └── register/
│   │   │       └── page.tsx        # Страница регистрации
│   │   │
│   │   ├── user/[id]/
│   │   │   └── page.tsx            # Профиль пользователя
│   │   │
│   │   ├── create/
│   │   │   └── page.tsx            # Создание раскидки
│   │   │
│   │   ├── favorites/
│   │   │   └── page.tsx            # Избранное
│   │   │
│   │   └── api/                    # (опционально) Next.js API routes
│   │
│   ├── components/                 # React компоненты
│   │   ├── ui/                     # UI-компоненты (кнопки, модалки, инпуты)
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Modal.tsx
│   │   │   ├── Select.tsx
│   │   │   ├── Tag.tsx
│   │   │   └── Pagination.tsx
│   │   │
│   │   ├── layout/                 # Компоненты layouts
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Container.tsx
│   │   │
│   │   ├── lineup/                 # Компоненты раскидок
│   │   │   ├── LineupCard.tsx          # Карточка раскидки
│   │   │   ├── LineupGrid.tsx          # Сетка раскидок
│   │   │   ├── LineupDetail.tsx        # Детальный просмотр
│   │   │   ├── VideoPlayer.tsx         # YouTube embed плеер
│   │   │   ├── LineupFilters.tsx       # Фильтры (карта, тип, сторона)
│   │   │   └── LineupForm.tsx          # Форма создания/редактирования
│   │   │
│   │   ├── map/                    # Компоненты карт
│   │   │   ├── MapCard.tsx
│   │   │   ├── MapGrid.tsx
│   │   │   └── MapSelector.tsx
│   │   │
│   │   ├── comment/                # Компоненты комментариев
│   │   │   ├── CommentList.tsx
│   │   │   ├── CommentItem.tsx
│   │   │   └── CommentForm.tsx
│   │   │
│   │   ├── rating/                 # Компоненты рейтинга
│   │   │   └── RatingButtons.tsx
│   │   │
│   │   └── auth/                   # Компоненты авторизации
│   │       ├── LoginForm.tsx
│   │       └── RegisterForm.tsx
│   │
│   ├── lib/                        # Утилиты и конфигурация
│   │   ├── api.ts                  # API клиент (fetch/axios)
│   │   ├── constants.ts            # Константы
│   │   └── utils.ts                # Общие утилиты
│   │
│   ├── hooks/                      # Кастомные хуки
│   │   ├── useAuth.ts              # Хук авторизации
│   │   ├── useLineups.ts           # Хук для работы с раскидками
│   │   ├── useFilters.ts           # Хук фильтров
│   │   └── useDebounce.ts          # Хук debounce
│   │
│   ├── store/                      # State management (Zustand)
│   │   ├── authStore.ts            # Store авторизации
│   │   └── filterStore.ts          # Store фильтров
│   │
│   ├── types/                      # TypeScript типы
│   │   ├── index.ts                # Экспорт всех типов
│   │   ├── user.ts
│   │   ├── map.ts
│   │   ├── lineup.ts
│   │   ├── comment.ts
│   │   └── api.ts
│   │
│   └── styles/                     # Дополнительные стили
│       └── variables.css           # CSS переменные
│
├── .env.local                      # Локальные переменные
├── .env.example                    # Пример переменных
├── next.config.js                  # Next.js конфигурация
├── tsconfig.json                   # TypeScript конфигурация
├── tailwind.config.js              # Tailwind CSS (рекомендуется)
├── postcss.config.js
├── package.json
├── Dockerfile
└── docker-compose.yml
```

---

## 5. Фичи

### MVP (Минимально жизнеспособный продукт)

#### Backend (Django)
- [ ] Регистрация / авторизация (djoser + simplejwt)
- [ ] CRUD раскидок (создание, чтение, обновление, удаление)
- [ ] Фильтрация по картам, типам гранат, стороне
- [ ] Пагинация списка раскидок
- [ ] Система рейтинга (+1/-1)
- [ ] Комментарии (без вложенности, плоский список)
- [ ] Избранное
- [ ] Просмотр YouTube видео (embed)
- [ ] Django Admin для модерации (одобрять/отклонять раскидки)

#### Frontend (Next.js)
- [ ] Главная страница с выбором карт
- [ ] Страница карты с сеткой раскидок
- [ ] Фильтры (тип гранаты, сторона, сложность)
- [ ] Детальная страница раскидки с YouTube плеером
- [ ] Страницы входа / регистрации
- [ ] Профиль пользователя с его раскидками
- [ ] Избранное
- [ ] Комментарии под раскидками
- [ ] Рейтинг (+1/-1)
- [ ] Адаптивный дизайн (mobile-first)
- [ ] Тёмная тема (по умолчанию)

---

### Будущие версии (Post-MVP)

#### Фаза 2
- [ ] Вложенные комментарии (древовидные)
- [ ] Поиск по названию/описанию/тегам
- [ ] Теги для раскидок (a-site, b-site, mid, execute, retake...)
- [ ] Сортировка (по рейтингу, просмотрам, дате)
- [ ] Счётчик просмотров
- [ ] Профиль пользователя с аватаром
- [ ] Страница "Популярные раскидки"

#### Фаза 3
- [ ] Загрузка своего видео (не только YouTube)
- [ ] Позиция прицела на карте (crosshair placement overlay)
- [ ] Интерактивная карта с точками приземления гранат
- [ ] Плейлисты / коллекции раскидок (напр. "Execute A Mirage")
- [ ] Подписки на авторов
- [ ] Уведомления (email / in-app)
- [ ] Статистика пользователя (кол-во раскидок, средний рейтинг)

#### Фаза 4
- [ ] Мультиязычность (i18n)
- [ ] API для мобильных приложений
- [ ] Интеграция с Steam ID
- [ ] Импорт/экспорт раскидок
- [ ] Система достижений/бейджей
- [ ] Тренды / аналитика (самые популярные карты/гранаты)
- [ ] Командные аккаунты (для командных раскидок)

#### Фаза 5
- [ ] 3D превью позиций на карте (Three.js)
- [ ] Генерация раскидок с помощью AI
- [ ] Мобильное приложение (React Native)
- [ ] Интеграция с CS2 API (real-time данные)
- [ ] Стриминговые функции (совместный просмотр)

---

## Дополнительные рекомендации

### Технологии Backend
- **Django** 5.x
- **Django REST Framework** — API
- **djoser** — регистрация/аутентификация
- **djangorestframework-simplejwt** — JWT токены
- **django-filter** — фильтрация
- **Pillow** — обработка изображений
- **pytest-django** — тестирование
- ** psycopg2-binary** — PostgreSQL драйвер
- **django-cors-headers** — CORS для фронтенда

### Технологии Frontend
- **Next.js** 14+ (App Router)
- **TypeScript**
- **Tailwind CSS** + shadcn/ui компоненты
- **Zustand** — state management
- **React Hook Form** + Zod — формы и валидация
- **Axios** — API клиент
- **TanStack Query** — кэширование API запросов

### Инфраструктура
- **Docker Compose** для локальной разработки (postgres + django + frontend)
- **CI/CD:** GitHub Actions (тесты, линтинг, деплой)
- **Хостинг:** VPS (backend) + Vercel (frontend)
- **S3-хранилище** для изображений/аватаров (AWS S3, MinIO, Cloudflare R2)

### Безопасность
- Rate limiting на API (djangorestframework-ratelimit)
- CORS настройки (разрешить только свой домен)
- Валидация всех входных данных
- Защита от XSS (sanitize комментариев)
- HTTPS обязательно
- Хранение паролей: Django PBKDF2 (по умолчанию)
