# [Дреньги](https://about.drengi.app/)

GitHub Pages собирает сайт из `main` с помощью Jekyll. У `/` и `/ru/` одна обложка в `_layouts/home.html`. Русская документация лежит в `ru/docs/`.

Для новой статьи скопируй шапку соседнего Markdown-файла. Задай `title`, краткое `description`, раздел `section` и уникальный номер `order` внутри языка. Для короткой подписи в меню есть `nav`. Меню и переходы между статьями соберутся автоматически. Для ссылок на подзаголовки используй постоянные якоря вида `{#example}`.

Если меняешь адрес статьи, укажи старый путь в `redirect_from`. Для новой статьи это поле убери. Для другого языка добавь каталог с его кодом, подписи в `_data/` и правило `defaults` в `_config.yml` по образцу `ru/docs`.

Для локальной проверки нужны [Jekyll версии GitHub Pages](https://pages.github.com/versions/), `kramdown-parser-gfm`, `jekyll-redirect-from` и Python 3.9+.

```sh
jekyll build --safe --strict_front_matter
python3 _checks/links.py
```
