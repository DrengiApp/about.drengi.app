---
order: 61
title: Как получить выписку и сверить остаток
section: Разработчикам
nav: Чтение и синхронизация
description: "Примеры запросов к API v1 с curl и jq. Остатки, сводка, выписка, постраничная загрузка журнала и лента изменений."
redirect_from: /ru/api/read/
---

Возьмём выписку за март, посмотрим остаток после каждого платежа и проверим, сходится ли он с остатком на конец месяца. Потом разберём, [как узнавать об исправленных записях](#sync), даже если март уже закончился.

Понадобятся Bash, [curl](https://curl.se/docs/manpage.html), jq, хотя бы один счёт и [ключ](/ru/docs/api/) уровня `ledger` без записи. Схема этой установки доступна без ключа по `/api/v1/openapi.json`. [OpenAPI в исходниках](https://github.com/DrengiApp/drengi/blob/master/contracts/openapi.json).

* На странице
{:toc}

## Подключение {#connect}

Выполняй примеры в одной сессии Bash. Подставь свой адрес без последнего слеша. **Проверь адрес до ввода ключа.** Для сервера используй HTTPS. Выключи трассировку Bash, исключи заголовок `Authorization` из журналов. Вставь ключ по запросу и нажми Enter. Ввод скрыт.

```bash
origin=https://drengi.example.com

drengi_api() {
  case "$1" in
    "$origin"/api/v1|"$origin"/api/v1/*) ;;
    *) return 2 ;;
  esac
  printf 'Authorization: Bearer %s\n' "$DRENGI_TOKEN" |
    curl -q --silent --show-error --fail-with-body --header @- "$@"
}

read -r -s -p 'API-ключ ' DRENGI_TOKEN && printf '\n'
```

Сначала проверь, к чему дали доступ.

```bash
root=$(drengi_api "$origin/api/v1")
jq '{member, role, key, permissions, budgets}' <<< "$root"
```

В `budgets` должен быть нужный бюджет, в `member` — ожидаемый автор. Роль участника видна в `role`. Возможности программы проверяй по `permissions`. Даже администратор может выпустить ключ только для чтения.

## Как получить адреса запросов {#links}

```bash
book_url=$(jq -er '.links.budget' <<< "$root")
book=$(drengi_api "$book_url")
jq '{id, name, mainAsset, timezone, links, actions}' <<< "$book"

drengi_link() {
  jq -er --arg name "$1" '.links[$name]' <<< "$book"
}
```

В `links` уже есть доступные ключу адреса, в `actions` — методы и адреса [записи](/ru/docs/api/write/). Если администратор [переименует ID бюджета](/ru/docs/budget/#login), сервер вернёт ссылки с новым ID. Старые адреса продолжат работать.

Для примера возьмём `balances`, `summary` и `accounts`. [Все ссылки из карточки бюджета](https://github.com/DrengiApp/drengi/blob/master/docs/14-api.md#права-и-ссылки).

## Остатки и выписка за март {#statement}

Посмотрим остатки на конец 31 марта, сводку доходов и расходов за месяц и выписку по первому счёту. Чтобы выбрать свой, замени `.kind=="account"` на `.id=="твой_ID"`.

```bash
period='from=2026-03-01&to=2026-03-31&timezone=Europe%2FBerlin'
drengi_api "$(drengi_link balances)?date=2026-03-31&timezone=Europe%2FBerlin" |
  jq '.items'
drengi_api "$(drengi_link summary)?$period" | jq '.items'

accounts=$(drengi_api "$(drengi_link accounts)")
statement=$(jq -er 'first(.items[] | select(.kind=="account")).links.statement' <<< "$accounts")
drengi_api "$statement?$period" | jq '{totals, items, next: .links.next}'
```

**Что сверить.** Открой [выписку](/ru/docs/ui/balances/#statement) в том же поясе. Для того же счёта и валюты сравни `closingMinor` из `totals` с остатком на 31 марта из `balances`. Итоги относятся ко всему периоду, даже если в марте не было движений. В каждой строке `runningMinor` показывает остаток после платежа.

- Ищи валюту по `assetId`, точность по `scale` в `assets`. При `scale=2` списание 12,50 € придёт как `"minor":"-1250"` и `"amount":"-12.50"`. Считай в целых единицах `minor`.
- Начальный остаток уже учтён в `totals[].initialMinor` и в `balances`. Повторно прибавлять его не нужно. Отдельно он виден в `transactions?type=opening`.
- Обе даты входят в период. Без `timezone` действует город участника или сервиса. Для «По умолчанию» и «По устройству» API берёт [пояс бюджета](/ru/docs/ui/#time) или UTC, если пояс не задан.
- Сводка API включает и [исключительные операции](/ru/docs/ui/reports/#exceptional). Для сравнения с интерфейсом включи их в отчёте. Перевод между своими счетами виден в выписках обоих счетов. В расходы попадает только комиссия.

## Как поделиться выборкой {#selection}

Нужен отчёт, который каждый раз открывает расходы за прошлый месяц? Передай `period=last-month` вместо `from` и `to`.

```bash
drengi_api "$(drengi_link transactions)?period=last-month&type=expense&timezone=Europe%2FBerlin" |
  jq -r '.links.web'
```

Скопируй полученный `links.web`. При открытии [период](/ru/docs/ui/journal/#bookmarks) вычислится заново. Для сверки конкретного марта задай обе даты явно. В ссылке нет ключа API, но **видны фильтры и текст поиска**. [Все варианты периода](https://github.com/DrengiApp/drengi/blob/master/docs/14-api.md#относительные-периоды-и-ссылки-на-выборки).

## Как найти платёж по хешу {#external}

В следующей версии `text` будет искать и по адресам [прикреплённых ссылок](/ru/docs/ui/journal/#external), и по их названиям. Замени `a09f3d12` на фрагмент хеша из адреса перевода. Проверь совпадения по полному хешу.

```bash
drengi_api "$(drengi_link transactions)?period=all&text=a09f3d12" |
  jq '.items[] | {web: .links.web, externalLinks}'
```

В `summary` тот же параметр отбирает операции для подсчёта. В выписке счёта он ограничивает строки, сохраняя обороты и остатки за весь период.

## Как показать одну операцию {#web}

Возьми `links.web` самой операции из журнала, карточки или строки выписки. Передай ссылку целиком, включая часть после `#`. Получателю нужны вход и доступ к бюджету. У начального остатка такой ссылки нет.

Фильтр журнала по одной позиции возвращает всю операцию в `lines`. Смотри на `matched`, чтобы понять, какая часть подошла. В `related` есть ссылки на [связанные операции](/ru/docs/api/write/#related) того же бюджета. При `incoming: true` ссылку добавили с другой стороны.

## Чек принят. Расход уже записан? {#receipts}

Перейди по `links.receipt` из [ответа на запись](/ru/docs/api/write/#receipts) или карточки операции. Нужен `ledger`.

- **Есть `transactionId`** — расход уже в журнале. Даже если проверка ещё впереди, второй расход не создавай.
- `pending: true` — распознавание ещё идёт. В `itemCount` видно число позиций, в `issue` — что проверить.
- `completed: true` — пользователь подтвердил разбор. По `links.web` он может открыть сам чек. В ответе нет файлов, текста покупки и QR.

## Сходится ли долг с другой стороной {#settlements}

У [связанного счёта](/ru/docs/ui/settlements/) есть признак `linked: true`. Открой `links.settlement` и сравни `ownMinor` и `peerMinor`. Оба знака уже приведены к твоей стороне. У сумм может различаться точность. Для разницы `differenceMinor` сервер берёт большую из двух.

Если `scope` равен `balances`, обе суммы относятся к моменту `through` из ответа. До первой загрузки `equal` равно `null`. Попросишь другую дату или встречную выписку — получишь HTTP 409.

При обмене историей доступны остатки на дату и `links.peerStatement` с движениями другой стороны. Если снимок изменился, перечитай выписку с начала. [Параметры взаиморасчётов](https://github.com/DrengiApp/drengi/blob/master/docs/14-api.md#взаиморасчёты).

## Как найти записи с архивным временем {#time}

После импорта одна покупка оказалась не в том дне. Найдём записи, у которых на старых часах было 15 января, с 09:00 до 09:01. Правая граница в выборку не входит.

```bash
period='timeBasis=wall&fromAt=2026-01-15T09:00:00&beforeAt=2026-01-15T09:01:00'
drengi_api "$(drengi_link transactions)?$period&recordedZone=archive&timeDetails=true" |
  jq '{timeCounts, items, next: .links.next}'
```

`timeBasis=wall` сравнивает [часы записи](/ru/docs/ui/time/#filters), `instant` — моменты. Для второго варианта добавь к обеим границам `Z` или смещение. Плюс в адресе кодируй как `%2B`.

В `timeCounts` на первой странице видна разбивка по поясам и смещениям. Сверь `wall` и `occurredAt` в позициях. Если `calculatedOffset` равен `true`, смещение вычислено по архивным часам. [Описание фильтров и полей](https://github.com/DrengiApp/drengi/blob/master/docs/14-api.md#точное-время-в-журнале) · [Как проверить исправление](/ru/docs/api/write/#time).

## Как не пропустить правку задним числом {#sync}

В апреле коллега исправил мартовскую покупку. Если просто запросить операции за апрель, правка потеряется. Используй ленту изменений.

1. **До начала загрузки** сохрани `links.updates` бюджета. Загрузи справочники и все страницы операций.
2. У журнала, выписки и ленты иди по готовому `links.next` до `null`. При `409 snapshot_changed` отбрось незаконченный результат и начни выборку заново.
3. Открой сохранённую ссылку. Для `create` и `edit` перечитай операцию по `links.transaction` и замени её целиком. Для `void` убери её по `transactionId`. После отмены старая ссылка вернёт `404`.
4. Если изменился справочник, обнови его. После [объединения валют](/ru/docs/api/catalog/#merge) перечитай и счета. Курсы, состав участников и личные настройки проверяй отдельно.
5. Сохраняй `nextAfter` только после обработки всей страницы. В конце запомни `links.poll` для следующего опроса. [Подробности синхронизации](https://github.com/DrengiApp/drengi/blob/master/docs/14-api.md#синхронизация).

Закончил работу в терминале? Выполни `unset DRENGI_TOKEN`.
