# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Development Commands

### Installation and Setup
```bash
# Install dependencies
uv sync

# Test connection to Wikidata APIs
uv run python test_connection.py

# Run full MCP client test
uv run python test_mcp_client.py

# Test with MCP Inspector
npx @modelcontextprotocol/inspector uv run mcp-wikidata
```

### Running the Server
```bash
# Run the MCP server directly
uv run mcp-wikidata

# Run with debug logging
uv run mcp-wikidata --log-level DEBUG

# Use the portable wrapper script
./run_mcp_wikidata.sh
```

### Development and Testing
```bash
# Run linting and formatting
uv run black mcp_wikidata/
uv run isort mcp_wikidata/
uv run flake8 mcp_wikidata/
uv run mypy mcp_wikidata/

# Run tests
uv run pytest

# Run tests with coverage
uv run coverage run -m pytest
uv run coverage report
```

## Architecture Overview

This is a **Model Context Protocol (MCP) server** that provides LLMs with access to Wikidata through 5 core tools:

### Core Components

**`mcp_wikidata/server.py`** - Main MCP server implementation using the `mcp` Python SDK. Handles tool registration and MCP protocol communication via stdio.

**`mcp_wikidata/tools.py`** - Defines the 5 MCP tools with JSON schemas:
- `search_entities` - Text search for Wikidata entities
- `get_entity` - Retrieve detailed entity information
- `sparql_query` - Execute custom SPARQL queries  
- `get_relations` - Get entity relationships
- `find_by_property` - Search by property-value pairs

**`mcp_wikidata/wikidata_client.py`** - HTTP client for Wikidata APIs using `httpx`:
- Wikibase API for entity search/retrieval
- SPARQL Query Service for complex queries
- Rate limiting, caching, and error handling

**`mcp_wikidata/config.py`** - Configuration management using Pydantic:
- Environment variable support via `.env` files
- Configurable rate limits, timeouts, cache TTL
- Default endpoints for Wikibase API and SPARQL

### Key Design Patterns

- **Async/await throughout** - All API calls are asynchronous for performance
- **Rate limiting** - Semaphore-based rate limiting to respect Wikidata's limits  
- **Error handling** - Tools return error messages as TextContent on exceptions
- **Simplified entity format** - Optional simplified JSON format for better readability
- **Multi-language support** - Language codes supported across all tools

### Claude Desktop Integration

The server is designed for Claude Desktop integration with wrapper scripts that handle:
- Automatic `uv` detection across different installation paths
- Argument filtering for MCP Inspector compatibility
- Environment variable configuration
- Cross-platform support (bash and Python launchers)

Use `run_mcp_wikidata.sh` (recommended) or `mcp_wikidata_launcher.py` for robust Claude Desktop integration rather than calling `uv` directly.

### Configuration

Environment variables (optional `.env` file):
- `WIKIDATA_USER_AGENT` - Custom User-Agent string
- `WIKIDATA_RATE_LIMIT` - Requests per minute (default: 60)
- `WIKIDATA_TIMEOUT` - Request timeout seconds (default: 30)
- `WIKIDATA_CACHE_TTL` - Cache TTL seconds (default: 3600)
- `WIKIDATA_MAX_RESULTS` - Max results per query (default: 50)
- `WIKIDATA_DEFAULT_LANGUAGE` - Default language code (default: en)