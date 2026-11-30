# PER100 Bets API

A public integration kit for agents using the PER100 Bets match-context API. Request lineups (EXP/CONF), M2/M4 projections, first and last eligible prematch lines, published previews, LIVE markets, halftime checkpoints and historical team splits.

## AI Gateway V2 preview

The staging endpoint serves the new tools and Web Reports on a separate port. Start with the [English documentation](https://bets.per100.pro:8443/ai/docs?lang=en) or [Russian documentation](https://bets.per100.pro:8443/ai/docs?lang=ru).

- [REST OpenAPI](openapi/per100-ai-gateway-v2.json) and [MCP tool declarations](mcp/tools.json)
- [Platform setup and verification status](docs/PLATFORMS.md)
- [Russian integration guide](docs/INTEGRATION_RU.md) and [browser-ready prompts](prompts/browser.md)
- [Node.js example](examples/javascript/gateway.mjs) and [Memphis–Lakers halftime JSON](examples/chatgpt/memphis-lakers-ht.json)

- [English API documentation](https://bets.per100.pro/api-docs?lang=en) · [Документация на русском](https://bets.per100.pro/api-docs?lang=ru)
- [OpenAPI schema](per100-bets-openapi.json) · [API reference (RU)](API_REFERENCE_RU.md)
- [Agent instructions (RU)](GPT_INSTRUCTIONS_RU.txt) · [Python setup (RU)](README_RU.md)

## Run a first request

Create a key in [your Bets account](https://bets.per100.pro/account?lang=en#api-keys). Use Python 3.10+ and keep `per100_agent.py` and `GPT_INSTRUCTIONS_RU.txt` together. The client prompts for the Bets key without showing it. The example uses an archived NBA halftime checkpoint and requires no OpenAI credits.

```powershell
py -3 .\per100_agent.py --game 0022600302 --checkpoint HT --period H2 --json
```

On macOS or Linux, start the same command with `python3 ./per100_agent.py`. Check for Memphis–Lakers at 40:58, a bookmaker total of 207.5 and a model total of 205.0. Omit `--checkpoint HT` for current LIVE context, or use `--wait-ht` to poll for halftime.

## Connect an agent

Import the OpenAPI schema into a client that supports authenticated HTTP tools. Configure your key in its secret settings so requests send `Authorization: Bearer <PER100_BETS_KEY>`. The agent only needs HTTPS access to PER100 Bets.

In ChatGPT, use the Actions authentication settings if your editor supports Actions. Pasting a key into a normal chat does not configure authentication. In a normal chat, upload JSON exported by the Python client and provide the agent instructions.
