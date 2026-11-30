# PER100 AI Gateway V2 · инструменты ставок

Подключение MCP по адресу `https://ai-test.per100.pro/mcp`. После обновления списка инструментов в ChatGPT подтвердите OAuth-доступ повторно для `markets:read` и `research:read`.

| Метод | Разрешение | Что возвращает |
|---|---|---|
| `prematch_models` | `models:read` | Сохранённые M1/M2/M4 Native и Official по EXP/CONF, периоды Rotation, Team Period 200/300 и численные сценарии состава |
| `markets` | `markets:read` | Котировки со временем получения и областью расчёта. Режимы `prematch`, `halftime`, `current` и NBA `players` |
| `rule_registry` | `research:read` | Rule ID, версия, условия, источник, порог, периоды и исторические показатели до и после фиксации |
| `strategy_scan` | `research:read` | Совпадения из существующих сканеров и LIVE-журналов, с объединением Rule ID одной котировки |
| `tracker` | `research:read` | Одобренные прогнозы Tracker, первоначальные цены, результаты и ROI по рассчитанным позициям |
| `edge_atlas` | `research:read` | Действующие каталог, матрица и лаборатория Edge Atlas |
| `games_search` | `schedule:read` | Расписание NBA, EuroLeague, ACB Liga, NBL, VTB и NCAA |

Методы возвращают `status`, `request_id`, `schema_version`, `filters` и `data`. В постраничной выдаче `pagination.next_offset` содержит начало следующей страницы. Фильтры и их типы описаны в [схеме V2](../openapi/per100-ai-gateway-v2.json).

В `markets` различаются время поставщика `quote_at` и время получения снимка `captured_at`. Основные источники — Fonbet, OddsPortal и Cloudbet. Для BetExplorer поддерживается чтение связанного снимка при наличии пригодной записи. Фильтры `period` и `market` принимают `FT`, `H1`, `Q1` и `TOTAL`, `IT1`, `IT2`, `SPREAD`, `WINNER` и другие опубликованные рынки.

В `strategy_scan` доступны `date_from`, `date_to`, `league`, `bookmaker`, `classification` и `stage`. Один результат относится к конкретному матчу, периоду, направлению и снимку цен. `rule_ids` хранит все совпавшие правила. Для предстоящих NBA и NCAA без готового снимка используются существующие функции сканера на проверенной сохранённой паре прогноза и котировки. Для прошлых дат покрытие следует опубликованным снимкам. `source_coverage` и `current_saved_input_checks` показывают, какие игры проверялись.

`tracker` использует список одобренных прогнозов с сайта. `original_quote` выводит исходную цену из журнала. `performance.roi_pct` рассчитан на одну условную единицу на позицию по записям WIN, LOSS и PUSH. Для необогащённых архивных записей Rule ID или фаза могут отсутствовать.

## Контрольные вызовы

- `prematch_models` для `https://bets.per100.pro/games/nba/2027/0022600317`. Доступны EXP Native и Official, Rotation Q1/Q2/H1 и обе ширины Team Period.
- `prematch_models` для NCAA `https://bets.per100.pro/games/ncaa/2027/401925898`. Доступны H1/H2.
- `rule_registry` с `league="nba", rule_id="FT01"`. Срезы до фиксации, поздний исторический срез и наблюдения после фиксации лежат отдельно.
- `strategy_scan` за 1 декабря 2026 года, NBA, Fonbet. Контроль возвращает 32 уникальных совпадения из опубликованного сканера.
