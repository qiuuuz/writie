# writie Hybrid Mendeley JSON MCP Server

Zero-dependency **Model Context Protocol (MCP)** server (`mcp/mendeley-json-mcp.mjs`) connecting AI coding agents (Antigravity, Claude Code, Cursor) directly to a researcher's **Mendeley JSON library**.

## 1. Mode A — Local Mendeley CSL-JSON (Recommended, Zero API Key!)

1. Open **Mendeley Reference Manager**.
2. Select your collection (or All References) -> **Export** -> **CSL JSON (`*.json`)**.
3. Save the exported file to your project as `references/mendeley-library.json` (or set `MENDELEY_JSON_PATH` in `mcp_config.json`).
4. The MCP server exposes 5 live tools to your AI agent:
   - `mendeley_status`
   - `mendeley_search`
   - `mendeley_get_citation` (`apa7`, `bibtex`, `csl-json`)
   - `mendeley_add_from_doi` (verifies DOI via `https://doi.org/<doi>` and appends to your local CSL-JSON for re-import into Mendeley!)
   - `mendeley_recency_audit` (checks % primary journals & 5/10-year recency)

## 2. Mode B — Optional Mendeley Cloud REST API JSON

To query your Mendeley Cloud account directly (`source: "cloud"`), add your OAuth2 Bearer token from `dev.mendeley.com` into the `env` block of `mcp_config.json`:

```json
{
  "mcpServers": {
    "writie-mendeley-json": {
      "command": "node",
      "args": ["D:/Project-Learn/SKILLS/writie-skills/mcp/mendeley-json-mcp.mjs"],
      "env": {
        "MENDELEY_JSON_PATH": "./references/mendeley-library.json",
        "MENDELEY_ACCESS_TOKEN": "YOUR_MENDELEY_OAUTH_TOKEN"
      }
    }
  }
}
```
