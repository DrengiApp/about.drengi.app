---
order: 50
title: Как установить Дреньги
section: Администратору установки
nav: Устройство и запуск
description: "Требования к компьютеру, устройство приложения, проверка архива GitHub Release и первый запуск в Docker. Чем отличаются локальная установка и сервер."
redirect_from: /ru/install/
---

Хочешь попробовать сам на одном компьютере — начни с локальной установки. Нужен доступ с телефона или из разных домов — [ставь на сервер](/ru/docs/install/server/). Архив один и тот же. Базы у двух установок разные.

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

## Что где работает {#architecture}

По умолчанию Compose запускает пять служб. PHP, Node и PostgreSQL на сам компьютер ставить не потребуется.

| Служба | Задача |
|---|---|
| `app` | Отдаёт интерфейс на Vue 3 и TypeScript. Обрабатывает запросы в PHP 8.5 на Symfony 7.4 и работает с базой через Doctrine DBAL |
| `db` | PostgreSQL 18. Держит все бюджеты установки в томе Docker. Приложение обращается к базе через Unix-сокет. Сетевого порта у базы нет |
| `rates` | Загружает публичные курсы для нужных инструментов. Поставщики получают коды и периоды запросов. Счета и операции остаются в базе |
| `receipts` | Обрабатывает [чеки](/ru/docs/receipts/) и собирает [полные архивы](/ru/docs/budget/backup/#originals). Запускается вместе с `app`, даже при отключённом Telegram |
| `telegram` | Ждёт, пока владелец [включит чат](/ru/docs/install/owner/#chat). Получает сообщения бота и отправляет ответы. [Как отключить службу](/ru/docs/install/maintenance/#telegram) |

Браузер обращается к приложению. На компьютере — напрямую через `127.0.0.1`. На сервере — через HTTPS и обратный прокси. Отчёты берут курсы из местной базы. [Как отключить загрузчик](/ru/docs/install/maintenance/#rates).

## Скачать и проверить архив {#download}

В [выпуске 0.16.0 на GitHub](https://github.com/DrengiApp/drengi/releases/tag/v0.16.0) открой **Assets**. Скачай [архив приложения](https://github.com/DrengiApp/drengi/releases/download/v0.16.0/drengi-server-0.16.0.tar.gz) и [файл SHA256SUMS](https://github.com/DrengiApp/drengi/releases/download/v0.16.0/SHA256SUMS). Положи их рядом в пустой каталог и перейди в него.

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

`setup` соберёт приложение и создаст первый бюджет. `open` откроет в браузере личный файл входа. Адрес приложения по умолчанию — `http://127.0.0.1:43187/`. Можно [ввести первую покупку](/ru/docs/start/) или [перенести старый бюджет](/ru/docs/drebedengi/).

> Файл `~/.local/share/drengi/Drengi.html` открывает твой аккаунт даже после установки пароля. С [двухфакторной защитой](/ru/docs/account/#otp) файл открывает форму входа. Храни его как ключ. Тот, кто может войти под твоим именем в систему или управлять Docker, сможет прочитать данные.

Данные лежат в томе `drengi_ledger`. Для остановки выполни `bin/drengi stop`. Чтобы вернуться, выполни `bin/drengi start`, затем `bin/drengi open`.

## Отдельно для опытов {#sandbox}

```sh
bin/drengi sandbox setup
bin/drengi sandbox open
```

У этой установки порт `43189`, каталог `~/.local/share/drengi-clean` и том `drengi-clean_ledger`. Для её остановки, обновления и резервного копирования оставляй слово `sandbox` в команде. Если в `.env` стоит `COMPOSE_PROJECT_NAME=drengi-clean`, команды без префикса тоже работают с тестовой установкой.

В следующей версии после успешного запуска приложения команда `bin/drengi sandbox update` удалит старые образы песочницы без тега или с единственным тегом вида `drengi-clean:X.Y.Z`. Если образ нужен хотя бы одному контейнеру, даже остановленному, он сохранится. Чтобы оставить сборку для сравнения, перед обновлением [дай ей дополнительный тег](/ru/docs/install/maintenance/#sandbox-images).
