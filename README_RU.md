# PER100 Bets · подключение AI-агента

Тестовая версия AI Gateway V2 описана в [руководстве по интеграции](docs/INTEGRATION_RU.md). Можно открыть [поиск игр](https://bets.per100.pro:8443/ai/find), [Web Report](https://bets.per100.pro:8443/ai/reports/demo) и [OpenAPI](openapi/per100-ai-gateway-v2.json). Версия API V1 ниже продолжает работать.

Документацию можно читать без входа. Для запроса контекста агенту нужен HTTP-клиент, который передаёт ключ в заголовке `Authorization: Bearer`. Подключение к БД не требуется. [Документация Bets](https://bets.per100.pro/api-docs?lang=ru)

## Запуск на другом компьютере

1. Распакуйте архив и установите Python 3.10 или новее. Откройте PowerShell в распакованной папке. На macOS и Linux замените `py -3` на `python3`.
2. Откройте «API-ключи Bets» в личном кабинете и создайте ключ. При запуске скрипт запросит ключ скрытым вводом. Для автоматического запуска можно передать `PER100_BETS_KEY` через переменную среды процесса. [Личный кабинет Bets](https://bets.per100.pro/account?lang=ru#api-keys)
3. Проверьте архивный перерыв Memphis — Lakers. Скрипт запросит Bets и сам посчитает разницу в очках и попаданиях. Кредиты AI для этой проверки не расходуются.

```powershell
py -3 .\per100_agent.py --game 0022600302 --checkpoint HT --period H2 --away-player 'Luka Doncic'
```

Контрольные значения — счёт **40:58**, тотал Фонбета **207,5**, прогноз **205,0**, фора Memphis **+16,5**, линии попаданий двухочковых **50,5** и трёхочковых **26,5**. Для получения самого контекста добавьте `--json`.

## Кредиты OpenAI API

На OpenAI Platform создайте ключ в проекте организации, на балансе которой лежат кредиты. Запустите тот же скрипт с `--openai`. Он отдельно запросит ключ OpenAI. Для автоматического запуска используйте `OPENAI_API_KEY`. Ключ Bets приходит только на PER100, ключ OpenAI — только в API OpenAI. По умолчанию используется `gpt-6.1-terra`. Выбранную модель можно изменить через `PER100_OPENAI_MODEL`. [Ключи API OpenAI](https://platform.openai.com/api-keys) · [Модели OpenAI](https://developers.openai.com/api/docs/models) · [Чем отличаются балансы](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform)

```powershell
py -3 .\per100_agent.py --game 0022600302 --checkpoint HT --period H2 --away-player 'Luka Doncic' --openai
```

### Текущий матч и автоматическая проверка перерыва

Укажите лигу, сезон и идентификатор из URL карточки матча. Без `--checkpoint` скрипт проверяет текущий LIVE. `--wait-ht` опрашивает Bets каждые 20 секунд до появления сохранённой точки и линии HT, затем один раз вызывает выбранную модель. Он работает, пока компьютер включён и терминал открыт. Стандартное ожидание — до трёх часов, можно задать `--timeout-min 120`. Сохранённая точка остаётся архивной записью, даже если получена спустя секунды после перерыва. Для решения в текущем LIVE дополнительно проверьте свежесть и что рынок открыт.

```powershell
py -3 .\per100_agent.py --league nba --season 2027 --game 0022600317 --wait-ht --period H2 --openai
```

## Проверка роли игрока при потере лидера

```powershell
py -3 .\per100_agent.py --game 0022600317 --away-player 1641705 --lookback 20 --player-roles --openai
```

Для просмотра сырых данных замените `--openai` на `--json`. `1641705` — Victor Wembanyama. Запрос возвращает его официальный статус, игровые выборки партнёров с ним и без него, средний официальный USG% и сохранённые ставки по игрокам при наличии. `lookback=20` — это максимум игр команды перед целевым матчем, а не количество игр без выбранного игрока. Содержимое `teams.away.player_split` относится к владениям в играх, где Вембаньяма выходил. `player_context.teams.away` сравнивает целые матчи. Проверяйте эти выборки отдельно.

## Как подключить к ChatGPT

Для личных аккаунтов ChatGPT создание новых Custom GPT закрыто. При наличии ранее созданного GPT, который всё ещё доступен для редактирования, или рабочего пространства с действующим редактором Actions подключение следующее. [Актуальные правила редактора GPT](https://help.openai.com/en/articles/8554397-creating-and-editing-gpts)

1. Откройте редактор GPT → **Configure** → **Actions** → **Create new action**.
2. Вставьте содержимое `per100-bets-openapi.json`. В **Authentication** выберите **API Key → Bearer** и вставьте само значение ключа Bets без текста `Bearer`. Сохраните GPT с доступом «Только я», если он использует ваш персональный ключ. [Аутентификация GPT Actions](https://developers.openai.com/api/docs/actions/authentication)
3. В **Instructions** вставьте `GPT_INSTRUCTIONS_RU.txt`. В **Preview** попросите разобрать архивный HT по матчу `0022600302`, `nba`, `2027`. В вызове ожидается `format=agent` и `checkpoint=HT`.

В обычном веб-чате ChatGPT вставка ключа в сообщение не настраивает авторизацию. Храните ключ в настройках авторизации инструмента или передавайте скрипту скрытым вводом. Для разбора без подключения инструмента загрузите JSON, полученный командой `--json`, и приложите текст инструкции. Для подключения непосредственно к поддерживаемому ChatGPT через Plugins нужен MCP-сервер. REST-ссылка из этого архива предназначена для HTTP и Actions. [Подключение MCP](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)

## Вариант без облачных кредитов

Используйте обычный запуск скрипта для численной таблицы. Для текстового анализа установите Ollama и скачайте локальную модель, например `ollama pull qwen3:4b`. Оставьте Ollama запущенной на этом же компьютере. [Ollama для Windows](https://ollama.com/download/windows) · [Локальная модель](https://ollama.com/library/qwen3:4b)

```powershell
py -3 .\per100_agent.py --game 0022600302 --checkpoint HT --ollama-model qwen3:4b
```

Gemini API также предлагает бесплатный уровень для части моделей при доступности в регионе. В архиве подключены OpenAI и локальный Ollama. [Тарифы Gemini](https://ai.google.dev/gemini-api/docs/pricing) · [Доступные регионы](https://ai.google.dev/gemini-api/docs/available-regions)

## Файлы комплекта

- `API_REFERENCE_RU.md` описывает поля данных и трактовку показателей.
- `GPT_INSTRUCTIONS_RU.txt` задаёт правила работы агента.
- `per100-bets-openapi.json` импортируется в GPT Actions или другой клиент OpenAPI.
- `per100_agent.py` запрашивает контекст, проверяет сопоставимость и поддерживает ожидание HT.
