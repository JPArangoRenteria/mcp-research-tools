"""MCP server exposing three small tools. Run with: python server.py (stdio transport)."""
from mcp.server.fastmcp import FastMCP

import tools

mcp = FastMCP("research-tools")


@mcp.tool()
def search_notes(query: str, folder: str, max_results: int = 10) -> list[dict]:
    """Search .md/.txt files in a folder. A line matches if it contains every word in the query."""
    return tools.search_notes(query, folder, max_results)


@mcp.tool()
def summarize_csv(path: str) -> dict:
    """Summarize a CSV: row count, and per-column type, missing values, and basic stats."""
    return tools.summarize_csv(path)


@mcp.tool()
def query_sqlite(db_path: str, sql: str, max_rows: int = 100) -> dict:
    """Run a read-only SELECT query against a SQLite database."""
    return tools.query_sqlite(db_path, sql, max_rows)


if __name__ == "__main__":
    mcp.run()
