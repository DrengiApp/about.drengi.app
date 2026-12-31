---
order: 50
title: Как установить Дреньги
section: Администратору установки
nav: Установка
description: "Как выбрать между облаком, локальной копией и сервером. Проверка архива с GitHub, первый запуск в Docker и отдельная песочница."
redirect_from: /ru/install/
---

**Хочешь попробовать без установки?** [Открой облако](https://drengi.app/) и выбери «Продолжить через Telegram». Если тебе прислали приглашение, [начни с него](/ru/docs/budget/#join).

Для своей копии выбери, откуда будешь заходить.

- **С этого компьютера** — [локальный запуск](#local). Дреньги открываются через личный файл.
- **С телефона и других устройств** — [свой сервер с HTTPS](/ru/docs/install/server/). У каждого участника будет свой вход.
- **Хочешь проверить импорт отдельно** — [создай песочницу](#sandbox) на компьютере.

Архив для всех трёх вариантов один. У каждой установки своя база. Чтобы перенести уже начатый бюджет, [сделай копию](/ru/docs/budget/backup/).

## Что понадобится {#requirements}

- **На компьютере** — macOS или Linux, Bash, локальный [Docker с Compose](https://docs.docker.com/compose/install/). В Linux для команды `open` нужен `xdg-open`.
- **На сервере** — Linux, Bash, [Docker Engine](https://docs.docker.com/engine/install/), Compose, curl и отдельный домен с HTTPS.
- **В обоих случаях** — Docker через локальный Unix-сокет, Compose с поддержкой [`up --wait`](https://docs.docker.com/reference/cli/docker/compose/up/) и интернет для первой сборки. Для работы нужен браузер.

Проверь окружение под тем пользователем, от которого будешь запускать Дреньги.

```sh
docker version
docker compose version
docker compose up --help | grep -- --wait
```

## Скачать и проверить архив {#download}

В [выпуске 0.19.1 на GitHub](https://github.com/DrengiApp/drengi/releases/tag/v0.19.1) открой **Assets**. Скачай [архив приложения](https://github.com/DrengiApp/drengi/releases/download/v0.19.1/drengi-server-0.19.1.tar.gz) и [файл SHA256SUMS](https://github.com/DrengiApp/drengi/releases/download/v0.19.1/SHA256SUMS). Положи их рядом в пустой каталог и перейди в него.

В Linux выполни `sha256sum -c SHA256SUMS`, в macOS — `shasum -a 256 -c SHA256SUMS`. Убедись, что проверка архива прошла. Распакуй его в новый каталог.

```sh
mkdir drengi
tar -xzf drengi-server-*.tar.gz -C drengi
cd drengi
bin/drengi version
```

Сверь номер версии с именем архива. Дальше выполняй команды из этого каталога. Для установки на домене переходи сразу к [настройке сервера](/ru/docs/install/server/#proxy).

## Запуск на компьютере {#local}

```sh
bin/drengi setup
bin/drengi open
```

`setup` соберёт приложение и создаст первый бюджет. `open` откроет в браузере личный файл входа. Проверь адрес приложения — по умолчанию `http://127.0.0.1:43187/`. Теперь можно [записать первую покупку](/ru/docs/start/#expense) или [перенести данные](/ru/docs/import/).

> Файл `~/.local/share/drengi/Drengi.html` открывает твой аккаунт даже после установки пароля. С [двухфакторной защитой](/ru/docs/account/#otp) файл открывает форму входа. Храни его как ключ. Данные доступны тому, кто может войти под твоим именем в систему или управлять Docker.

Данные лежат в томе `drengi_ledger`. Для остановки выполни `bin/drengi stop`. Чтобы вернуться, выполни `bin/drengi start`, затем `bin/drengi open`.

## Отдельно для опытов {#sandbox}

```sh
bin/drengi sandbox setup
bin/drengi sandbox open
```

У этой установки порт `43189`, каталог `~/.local/share/drengi-clean` и том `drengi-clean_ledger`. Для её остановки, обновления и резервного копирования оставляй слово `sandbox` в команде. Если в `.env` стоит `COMPOSE_PROJECT_NAME=drengi-clean`, команды без префикса тоже работают с тестовой установкой.

После успешного обновления `bin/drengi sandbox update` удалит старые неиспользуемые образы этой песочницы. Если хочешь сохранить сборку для сравнения, [дай ей дополнительный тег](/ru/docs/install/maintenance/#sandbox-images) до обновления.

## Что запустилось {#architecture}

Браузер обращается к приложению `app`. Бюджеты хранятся в PostgreSQL в томе службы `db`. Саму базу, PHP и Node на компьютер ставить не нужно.

- `receipts` обрабатывает [чеки](/ru/docs/receipts/) и собирает [полные архивы](/ru/docs/budget/backup/#originals).
- `rates` загружает публичные курсы. [Как остановить загрузку](/ru/docs/install/maintenance/#rates).
- `telegram` ждёт, пока владелец [включит чат](/ru/docs/install/owner/#chat).
- На сервере дополнительно работает `debts` для [взаиморасчётов между установками](/ru/docs/install/server/#settlements).

[Обслуживание своей установки](/ru/docs/install/maintenance/) · [Устройство серверной версии](https://github.com/DrengiApp/drengi/blob/master/docs/13-server.md)
