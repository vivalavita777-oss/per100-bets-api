# PER100 AI Gateway V2 · platform compatibility

Production V1 uses `https://bets.per100.pro/mcp`. For V2 MCP OAuth use `https://ai-test.per100.pro/mcp`. V2 browser reports and REST staging are available on `https://bets.per100.pro:8443`.

| Surface | Connection | Result |
|---|---|---|
| Standard browser, no JavaScript and no reader cookie | Open the [demo report](https://bets.per100.pro:8443/ai/reports/demo) or a report URL | VERIFIED |
| External HTTPS client | [OpenAPI JSON](../openapi/per100-ai-gateway-v2.json) and PER100 Bearer header | VERIFIED |
| MCP protocol test client | Streamable HTTP, OAuth 2.1, scoped tools, refresh and revoke | VERIFIED |
| ChatGPT Web · production Basketball MCP V1 | Native OAuth, tool discovery, two authorized PREMATCH and HALFTIME calls for NBA `0022600302` | **VERIFIED** · 1 Dec 2026 |
| Chromium OAuth · AI Gateway V2 staging | On HTTPS 443, tested discovery, consent, PKCE exchange and both game analysis modes using CIMD and a registered public client | VERIFIED · 1 Dec 2026 |
| ChatGPT Web · AI Gateway V2 staging | OAuth at `https://ai-test.per100.pro/mcp`; `game_analysis` PREMATCH/HALFTIME, `games_search`, `directory_search`, `search`, `fetch`, `injury_report`, `player_usage` team ON/OFF, `team_analysis` overview, and `live` checkpoints | **VERIFIED** for the listed scenarios · 1 Dec 2026 |
| Ordinary ChatGPT web chat | Open a shared report link. If the chat cannot reach it, attach Markdown or JSON | PARTIAL |
| Claude web | Customize → Connectors → Custom → Web, then OAuth with “Register automatically” for this staging server | NOT_TESTED |
| Gemini web | Try the Web Report link or upload exported Markdown/JSON | NOT_TESTED |
| Gemini API | Use the function-calling JSON schemas and an application-side REST client | NOT_TESTED |
| DeepSeek web | Try the Web Report link or use exported text. Browser access can vary by surface | NOT_TESTED |
| DeepSeek API | Use function calling with an application-side REST client | NOT_TESTED |
| Codex | Add a remote Streamable HTTP MCP server. For local OAuth, the server allows bounded loopback callbacks | NOT_TESTED |
| Cursor | Add a remote server in Customize. Its documented web and loopback callbacks are accepted by dynamic registration | NOT_TESTED |

On 1 Dec 2026 the production V1 server recorded the OAuth code exchange at 01:01:56 MSK and two authorized analysis requests for the same grant in the 01:03 MSK bucket. The user confirmed the PREMATCH and HALFTIME results in ChatGPT Web. The real ChatGPT Web session and the V2 Chromium replay have separate acceptance statuses.

The user confirmed the listed V2 scenarios in an authenticated ChatGPT Web session, including parity with the Memphis–Lakers V1 reference, and the San Antonio schedule, injury report, EXP and team ON/OFF. V2 historical coverage and individual usage are under separate acceptance.

On the OpenAI web tool the [public mirror](../examples/chatgpt/memphis-lakers-ht.json)
returned the full demo report, including its report ID and the 107.0-point projection.
Opening the mirror verifies report access through the OpenAI web tool.

Official references. [ChatGPT custom MCP](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) · [Claude web connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [Gemini API function calling](https://ai.google.dev/gemini-api/docs/function-calling) · [DeepSeek API tool calls](https://api-docs.deepseek.com/guides/tool_calls/) · [Codex MCP](https://developers.openai.com/codex/mcp) · [Cursor MCP](https://cursor.com/docs/mcp)

## Dedicated OAuth scopes

MCP requests `schedule:read`, `profiles:read`, `models:read`, `history:read`, `live:read`, `markets:read`, or `research:read`. The user signs in to PER100 and approves the requested scopes. Account entitlements are checked on each protected analytic request. Markets and Edge Atlas require their corresponding read scopes. The API key remains a credential for REST. Betting tools passed authenticated Chromium checks. Their ChatGPT Web acceptance remains separate from the verified scenarios above.

V2 on port 443 advertises its [protected resource metadata](https://ai-test.per100.pro/.well-known/oauth-protected-resource/mcp) in the unauthenticated GET response. The metadata points to the [V2 authorization server](https://bets.per100.pro/.well-known/oauth-authorization-server/ai-test-auth), which advertises CIMD, DCR, public-client exchange and PKCE S256. Sign-in and consent open on Bets, where the PER100 account session is available.

## MCP search and fetch

`search` accepts a team name and an optional ISO date. It returns canonical PER100 match URLs and stable IDs. `fetch` accepts one of those IDs and returns the saved prematch document. Use `game_analysis` to request the archived halftime report explicitly.

## NBA pace

The saved M2 prematch `pace` is Pace40, expected possessions per team normalized to 40 minutes. M4 uses expected possessions per team over regulation, which is Pace48 in the NBA. Multiply the unrounded M2 pace by `48/40` for comparison. For Memphis–Lakers `0022600302`, EXP and CONF respectively convert to about 98.6936 and 98.7434 possessions per team. Both display as 98.7 after rounding. Halftime Pace48, 93.0 for this match, is based on the observed possessions and elapsed game time.
