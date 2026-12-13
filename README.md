# mcp-research-tools

A small [Model Context Protocol](https://modelcontextprotocol.io) server that gives Claude three practical, safe tools for working with local research data.

| Tool | What it does |
|------|--------------|
| `search_notes` | Searches `.md`/`.txt` files in a folder; a line matches if it contains every query word |
| `summarize_csv` | Row count plus per-column type, missing values, and min/max/mean or top categories |
| `query_sqlite` | Runs a **read-only** `SELECT` against a SQLite database (writes and multi-statement queries are rejected) |

## Quick start

```bash
git clone https://github.com/<your-username>/mcp-research-tools && cd mcp-research-tools
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Connect to Claude Desktop

1. Copy `claude_desktop_config.example.json` into your Claude Desktop config (Settings → Developer → Edit Config).
2. Replace the two `/ABSOLUTE/PATH/TO/...` values with your real paths.
3. Restart Claude Desktop. The tools appear under the tools/connectors menu.

## Example prompts

- "Search my notes in `~/notes` for 'tractography QC' and summarize what I wrote."
- "Summarize `~/data/cohort.csv`. Which columns have missing values?"
- "In `~/data/study.db`, what is the mean age by group?"

## Design decisions

- **Logic lives in `tools.py`**, with `server.py` as a thin MCP layer, so the tools are unit tested without MCP.
- **`query_sqlite` is defensive:** it accepts only a single `SELECT`/`WITH` statement, opens the database in read-only mode, sets `PRAGMA query_only`, and caps returned rows.
- **No pandas dependency:** CSV summaries use the standard library to keep installs fast.

## Limitations

- `summarize_csv` loads the whole file into memory, so it suits files up to a few hundred MB.
- `search_notes` is plain substring matching, not semantic search. See the companion `paper-rag` project for that.

## License

MIT
