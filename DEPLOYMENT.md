# Развёртывание фронтенда и API на VPS

## Первый запуск

На сервере (под `root` или пользователем с `sudo`) установите Docker:

```bash
apt update
apt install -y ca-certificates curl git
curl -fsSL https://get.docker.com | sh
```

Клонируйте репозиторий в фиксированное место. Если он приватный, добавьте на сервере отдельный GitHub deploy key с правом **Read-only**:

```bash
git clone git@github.com:OWNER/REPOSITORY.git /opt/fiction-to-reality
cd /opt/fiction-to-reality
cp .env.example .env
nano .env
docker compose up -d --build
curl http://127.0.0.1:8000/health
```

Пароль в `.env` должен быть длинным случайным значением и совпадать в `POSTGRES_PASSWORD` и `DATABASE_URL`. Замените `JWT_SECRET_KEY` отдельным случайным значением длиной не менее 32 символов (например, результатом `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Значение из примера отклоняется. Файл не попадает в Git. API применяет миграции Alembic при запуске контейнера.

Чтобы создать администратора, задайте `ADMIN_USERNAME` и `ADMIN_PASSWORD` в `.env`, затем выполните:

```bash
docker compose run --rm api python -m app.commands.create_admin
```

Команда не меняет существующего пользователя с тем же username. После создания администратора удалите эти две переменные из `.env`, если они больше не нужны. API не создаёт администратора при запуске.

Для авторизации используются `JWT_ACCESS_TTL_MINUTES`, `AUTH_SESSION_TTL_DAYS` и `AUTH_COOKIE_SECURE`. В production оставьте `AUTH_COOKIE_SECURE=true` и настройте HTTPS; для локальной разработки по HTTP используйте `false`. До настройки HTTPS не используйте реальные пароли. Ограничение входа учитывает адрес клиента и username; за Caddy без настройки доверия к прокси адресом может быть адрес самого Caddy.

## API авторизации

При одинаковом origin сначала вызовите `GET /api/auth/csrf`: ответ содержит `csrf_token`, а браузер получает cookie `f2r_csrf`. Для каждого POST передавайте тот же токен в заголовке `X-CSRF-Token`; сервер также проверяет заголовок `Origin` и схему HTTP/HTTPS. Все POST принимают JSON, кроме обновления и выхода, которым тело не требуется.

- `POST /api/auth/login` — `{ "username": "...", "password": "..." }`, возвращает профиль и устанавливает `HttpOnly` cookie доступа и обновления.
- `GET /api/auth/me` — возвращает `id`, `username`, `role` для действующей сессии.
- `POST /api/auth/refresh` — обновляет пару токенов. Повторное использование старого refresh-токена отзывает всю сессию.
- `POST /api/auth/logout` — отзывает сессию и очищает cookie.

Username нормализуется без учёта регистра; он должен содержать от 3 до 64 букв, цифр, символов `_` или `-`. Пароль должен содержать от 8 до 128 символов. Восстановление доступа без email пока не реализовано.

Публичная регистрация пока отключена; её код сохранён в `app/api/v1/auth.py` для дальнейшей работы.

## Скрипт, который вызывает GitHub Actions

Создайте `/opt/fiction-to-reality/deploy.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd /opt/fiction-to-reality
git fetch origin main
git reset --hard origin/main
docker compose up -d --build --remove-orphans
docker image prune -f
curl --fail --silent http://127.0.0.1:8000/health
```

И сделайте его исполняемым:

```bash
chmod 700 /opt/fiction-to-reality/deploy.sh
```

## Secrets для workflow

В GitHub: **Settings → Secrets and variables → Actions** добавьте:

| Secret | Значение |
| --- | --- |
| `DEPLOY_HOST` | IP VPS, например `176.12.66.29` |
| `DEPLOY_PORT` | SSH-порт VPS: `2222` |
| `DEPLOY_USER` | Пользователь на VPS (`root` на первом этапе или отдельный deploy-пользователь) |
| `DEPLOY_SSH_PRIVATE_KEY` | Приватный ключ, которым Actions войдёт на VPS |
| `DEPLOY_KNOWN_HOSTS` | Результат `ssh-keyscan -H -p 2222 176.12.66.29`, проверенный по fingerprint VPS |

Единый workflow `.github/workflows/deploy-vps.yml` запускается вручную или при push в `main`, затрагивающем `Backend/`, `Frontend/`, Compose, Caddy или сам workflow. Он вызывает указанный выше скрипт на сервере; `docker compose up -d --build` пересобирает API и образ Caddy с фронтендом. Для уже установленного сервера проверьте, что `/opt/fiction-to-reality/deploy.sh` содержит эту команду и имеет права на выполнение. Workflow не выводит секреты в логи.

Отдельного workflow для GitHub Pages больше нет. Если в настройках репозитория Pages настроен на публикацию из ветки, отключите этот источник отдельно.

> API намеренно не открыто извне: Compose привязывает порт `8000` к `127.0.0.1`. Caddy публикует порты `80` и `443` и проксирует запросы к API внутри Docker-сети.

## Caddy и HTTPS

В `Caddyfile` указано имя VPS `egorich4sp.fvds.ru`. Оно должно указывать на публичный IP сервера; порты TCP `80` и `443` должны быть доступны извне. После деплоя проверьте:

```bash
curl -I https://egorich4sp.fvds.ru/
curl -f https://egorich4sp.fvds.ru/api/health
docker compose logs --tail=100 caddy
```

Caddy автоматически запросит сертификат и будет его продлевать; проверка имени зависит от доступности сервера и настроек DNS и центра сертификации. При смене домена обновите `Caddyfile` и DNS до деплоя.

## Доступ к PostgreSQL из pgAdmin через SSH

PostgreSQL опубликован только на `127.0.0.1:5432` VPS. Не открывайте порт `5432` в UFW или firewall хостинга.

На вашем ПК откройте отдельное окно PowerShell и оставьте его запущенным:

```powershell
ssh -N -L 5433:127.0.0.1:5432 -p 2222 root@176.12.66.29
```

В pgAdmin зарегистрируйте сервер со следующими параметрами:

| Поле | Значение |
| --- | --- |
| Host name/address | `127.0.0.1` |
| Port | `5433` |
| Maintenance database | `f2r` |
| Username | значение `POSTGRES_USER` из `.env` |
| Password | значение `POSTGRES_PASSWORD` из `.env` |

Закрытие окна PowerShell закрывает туннель. Если SSH использует другого пользователя, замените `root` в команде на него.
