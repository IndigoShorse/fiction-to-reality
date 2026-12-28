# Frontend

Фронтенд проекта на Nuxt. Страницы доступны по адресам `/`, `/lab/`, `/lib/` и `/lib/dvoe-menya/`.

```sh
npm ci
npm run dev
```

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
