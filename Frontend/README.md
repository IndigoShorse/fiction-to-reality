# Frontend

Фронтенд проекта на Nuxt. Страницы доступны по адресам `/`, `/lab/`, `/lib/` и `/lib/dvoe-menya/`.

```sh
npm ci
npm run dev
```

Для локального входа запустите API из каталога `Backend` в отдельном терминале:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
New-Item -ItemType Directory -Force data
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.commands.create_admin
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Перед запуском скопируйте `Backend/.env.example` в `Backend/.env`, задайте случайный `JWT_SECRET_KEY`, `ADMIN_USERNAME` и `ADMIN_PASSWORD`. Команду создания администратора достаточно выполнить один раз. Учётные данные не хранятся во фронтенде. Dev-сервер Nuxt проксирует `/api` на `127.0.0.1:8000`; открывайте сайт через `http://127.0.0.1:3000`. Для локального HTTP используется `AUTH_COOKIE_SECURE=false`; production требует HTTPS и `true`.

При необходимости скопируйте `.env.example` в `.env` и укажите `NUXT_PUBLIC_API_BASE` — базовый адрес API. По умолчанию используется `/api` на том же origin, что и сайт. Общий клиент запросов доступен через `useApi()`.

```ts
const api = useApi()
const result = await api<Result>('/endpoint')
```

Для проверки типов:

```sh
npm run typecheck
```

Для статического хостинга выполните `npm run generate`: результат находится в `.output/public`. Переменная окружения `BASE_URL` задаёт префикс размещения (например, `/fiction-to-reality/` для GitHub Pages).

При статической генерации `NUXT_PUBLIC_API_BASE` задаётся во время сборки; после публикации изменить адрес можно пересборкой сайта.

Главная страница и лаборатория используют Vue-компоненты. Данные лаборатории хранятся в `app/data/lab` и доступны через Pinia-store `useLab`; её шапка и диалог авторизации находятся в отдельном layout. Проект не зависит от каталога `Static`.
