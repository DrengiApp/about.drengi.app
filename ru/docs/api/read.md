---
order: 61
title: От ключа до выписки
section: Разработчикам
nav: Чтение и синхронизация
description: "Примеры запросов к API v1 с curl и jq. Остатки, сводка, выписка, постраничная загрузка журнала и лента изменений."
redirect_from: /ru/api/read/
---

Для примеров понадобятся Bash, [curl](https://curl.se/docs/manpage.html), jq и [ключ](/ru/docs/api/) уровня `ledger`. Запись включать не нужно. Схему OpenAPI можно получить без ключа по адресу `/api/v1/openapi.json`.

* На странице
{:toc}

## Подключение {#connect}

Вставь вместо `https://drengi.example.com` адрес своей установки без последнего слеша. Выполняй примеры в одной сессии Bash. Когда появится приглашение, вставь ключ и нажми Enter. В терминале ключ не отобразится.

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

Запроси сведения о подключении.

```bash
root=$(drengi_api "$origin/api/v1")
jq '{member, role, key, permissions, budgets}' <<< "$root"
```

Сверь бюджет и автора. `role` — роль участника, `permissions` — фактические права ключа. Передавай ключ только в [заголовке Authorization](https://datatracker.ietf.org/doc/html/rfc6750#section-2.1) на свой сервер по HTTPS. Исключи этот заголовок из журналов и не включай трассировку Bash.

## Что можно прочитать {#links}

```bash
book_url=$(jq -er '.links.budget' <<< "$root")
book=$(drengi_api "$book_url")
jq '{id, name, mainAsset, timezone, links, actions}' <<< "$book"

drengi_link() {
  jq -er --arg name "$1" '.links[$name]' <<< "$book"
}
```

В 0.5.0 в корне API, списке бюджетов и карточке бюджета поле `id` содержит [текущий ID бюджета](/ru/docs/budget/#login). Администратор может его изменить. Поле `login` убрали.

Например, после смены `studio` на `workshop` запрос к `/api/v1/budgets/studio` вернёт `"id": "workshop"`. В `links`, `actions` и заголовке `Location` появится новый ID. Старые адреса продолжают работать для чтения и записи без перенаправления. Ключи и их права сохраняются.

Иди по `links` из ответа. Сервер оставляет в нём ссылки, доступные этому ключу. В `actions` — методы и адреса для [записи](/ru/docs/api/write/).

| Ссылки | Что получишь |
|---|---|
| `accounts`, `assets` | Счета и папки, валюты и точность сумм |
| `instruments` | Инструменты из общего каталога, которые можно добавить в валюты бюджета |
| `categories`, `sources`, `tags` | Статьи расходов, источники доходов и теги |
| `balances`, `rates` | Остатки и курсы |
| `summary`, `transactions`, `authors` | Сводка по валютам, операции целиком и авторы |
| `changes`, `updates` | История изменений с начала или с текущей ревизии |

Сводка API включает и [исключительные операции](/ru/docs/ui/reports/#exceptional). Для сравнения с интерфейсом включи их в отчёте.

## Остатки и выписка за март {#statement}

```bash
period='from=2026-03-01&to=2026-03-31&timezone=Europe%2FBerlin'
drengi_api "$(drengi_link balances)?date=2026-03-31&timezone=Europe%2FBerlin" |
  jq '.items'
drengi_api "$(drengi_link summary)?$period" | jq '.items'

accounts=$(drengi_api "$(drengi_link accounts)")
statement=$(jq -er 'first(.items[] | select(.kind=="account")).links.statement' <<< "$accounts")
drengi_api "$statement?$period" | jq '{totals, items, next: .links.next}'
```

В примере берём первый счёт из списка. В выписке `runningMinor` — остаток после движения, `totals` — итоги всего периода. У операции в журнале `lines` содержит все позиции, `matched` показывает, какие подошли под фильтр.

Суммы и идентификаторы приходят строками. При `scale=2` списание 12,50 € выглядит как `"minor":"-1250"` и `"amount":"-12.50"`. Для расчёта бери целое `minor` и точность из `assets`. Валюту определяй по `assetId`.

Период включает обе даты, `from` и `to`. По умолчанию действует пояс участника, при выборе «По устройству» — UTC. Для остатка на точную секунду вместо `date` задай `through=2026-03-31T12:00:00Z`.

Начальные остатки можно запросить отдельно через `transactions?type=opening`. У них `occurredAt` равен `null`, фильтр по датам на них не действует. В `balances` и в `totals[].initialMinor` выписки они уже учтены. В списке движений и оборотах их нет.

## Страницы и изменения {#sync}

Для журнала, выписки и изменений `limit` задаёт от 1 до 100 записей, по умолчанию 50. Бери готовый `links.next`, пока не получишь `null`. При `409 snapshot_changed` начни выборку заново.

Чтобы не пропустить правку задним числом, синхронизируйся по изменениям.

1. Сохрани `links.updates` бюджета до первой загрузки справочников и операций. Загрузи все страницы.
2. Открой сохранённую ссылку. Для операций с действием `create` или `edit` загрузи запись по `links.transaction` и замени её целиком. Для `void` удали локальную запись по `transactionId`. Если покупку уже отменили, старая ссылка вернёт `404`.
3. Если изменился справочник, перечитай его. При `remove` поле `resourceId` указывает на удалённый элемент, при [`merge`](/ru/docs/api/catalog/#merge) — на убранный дубль. В `targetId` будет тот, который остался. После объединения валют перечитай и счета, после смены основной валюты — сам бюджет.
4. Сохраняй `nextAfter` только после обработки всей страницы. Пока есть `links.next`, переходи дальше. В конце запомни `links.poll` для следующего опроса. Внешние курсы, состав участников и личные настройки проверяй отдельно.

Закончил работу в терминале? Выполни `unset DRENGI_TOKEN`.
