# PER100 AI Gateway V2 · platform compatibility

Staging base URL: `https://bets.per100.pro:8443`. Use `/mcp` for MCP and `/api/ai/v2` for REST. The server produces HTML, Markdown, JSON and CSV for browser chats and clients without a connector.

| Surface | Connection | Result |
|---|---|---|
| Standard browser, no JavaScript and no reader cookie | Open the [demo report](https://bets.per100.pro:8443/ai/reports/demo) or a report URL | VERIFIED |
| External HTTPS client | [OpenAPI JSON](../openapi/per100-ai-gateway-v2.json) and PER100 Bearer header | VERIFIED |
| MCP protocol test client | Streamable HTTP, OAuth 2.1, scoped tools, refresh and revoke | VERIFIED |
| ChatGPT web, custom MCP | Plugins → Add custom MCP server → OAuth. Use the ChatGPT published identity when available | NOT_TESTED |
| Ordinary ChatGPT web chat | Open a shared report link. If the chat cannot reach it, attach Markdown or JSON | PARTIAL |
| Claude web | Customize → Connectors → Custom → Web, then OAuth with “Register automatically” for this staging server | NOT_TESTED |
| Gemini web | Try the Web Report link or upload exported Markdown/JSON | NOT_TESTED |
| Gemini API | Use the function-calling JSON schemas and an application-side REST client | NOT_TESTED |
| DeepSeek web | Try the Web Report link or use exported text. Browser access can vary by surface | NOT_TESTED |
| DeepSeek API | Use function calling with an application-side REST client | NOT_TESTED |
| Codex | Add a remote Streamable HTTP MCP server. For local OAuth, the server allows bounded loopback callbacks | NOT_TESTED |
| Cursor | Add a remote server in Customize. Its documented web and loopback callbacks are accepted by dynamic registration | NOT_TESTED |

VERIFIED here means a successful call on the listed surface. The official SDK test does not count as a successful request from a vendor's conversational client. A provider may also restrict connections to nonstandard HTTPS ports. Keep API keys in the HTTP client's secret storage.

On the OpenAI web tool the [public mirror](../examples/chatgpt/memphis-lakers-ht.json)
returned the full demo report, including its report ID and the 107.0-point projection.
Neither that check nor the browser test confirms a separate ordinary ChatGPT session
can access the live staging address on port 8443.

Official references. [ChatGPT custom MCP](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) · [Claude web connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [Gemini API function calling](https://ai.google.dev/gemini-api/docs/function-calling) · [DeepSeek API tool calls](https://api-docs.deepseek.com/guides/tool_calls/) · [Codex MCP](https://developers.openai.com/codex/mcp) · [Cursor MCP](https://cursor.com/docs/mcp)

## Dedicated OAuth scopes

MCP requests `schedule:read`, `profiles:read`, `models:read`, `history:read`, or `live:read`. The user signs in to PER100 and approves the requested scopes. Account entitlements are checked on each protected analytic request. The API key remains a credential for REST. Sportsbook and Edge Atlas calls are REST-only in staging.

## MCP search and fetch

`search` accepts a team name and an optional ISO date. It returns canonical PER100 match URLs and stable IDs. `fetch` accepts one of those IDs and returns the saved prematch document. Use `game_analysis` to request the archived halftime report explicitly.
