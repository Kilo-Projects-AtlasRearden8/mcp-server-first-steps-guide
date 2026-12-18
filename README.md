# MCP First Steps

A beginner's manual for building your first Model Context Protocol (MCP) server — stdio vs HTTP, tools/resources/prompts, local testing, debugging, and publishing. Written by Asdale Dynamics, LLC, in plain English ("like a friend would"), tested offline, local-first, no secrets.

This repository contains:

- `mcp_stdio_server.py` — a complete MCP server over stdio, Python standard library only, no `pip install` required.
- `tests/test_mcp_server.py` — 12 automated tests that run the server as a subprocess and check its JSON-RPC responses.
- `docs/` — six Markdown docs (4,190 words total) with working relative links between them.
- `site/` — a static HTML version of the manual (`site/index.html` + `site/style.css`).
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC.

## Usage

Run the server:

```
python3 mcp_stdio_server.py
```

Send it an initialize message (exactly one JSON line should come back):

```
echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
  "params":{"protocolVersion":"2025-06-18","capabilities":{},
  "clientInfo":{"name":"my-client","version":"1.0.0"}}}' \
  | python3 mcp_stdio_server.py
```

Exercise every capability (tools, resources, prompts):

```
# List tools
echo '{"jsonrpc":"2.0","id":100,"method":"tools/list","params":{}}' | python3 mcp_stdio_server.py

# Call a tool
echo '{"jsonrpc":"2.0","id":101,"method":"tools/call","params":{"name":"get_chapter","arguments":{"chapter_id":"ch2"}}}' | python3 mcp_stdio_server.py

# List resources
echo '{"jsonrpc":"2.0","id":102,"method":"resources/list","params":{}}' | python3 mcp_stdio_server.py

# Read a resource
echo '{"jsonrpc":"2.0","id":103,"method":"resources/read","params":{"uri":"book://chapters"}}' | python3 mcp_stdio_server.py

# List prompts
echo '{"jsonrpc":"2.0","id":104,"method":"prompts/list","params":{}}' | python3 mcp_stdio_server.py

# Get a prompt
echo '{"jsonrpc":"2.0","id":105,"method":"prompts/get","params":{"name":"summarize_chapter","arguments":{"chapter_id":"ch3"}}}' | python3 mcp_stdio_server.py
```

Run the automated test suite (offline, no network):

```
python3 -m pytest
```

Read the manual:

- Markdown: start with `docs/01-intro.md`, then follow the links through `docs/06-publishing.md`.
- HTML: open `site/index.html` in any browser.

## What the server does

It exposes a tiny book database with one tool (`get_chapter`), one resource (`book://chapters`), and one prompt (`summarize_chapter`). Every line is written so you can read it and understand it — this is a learning server, not production infrastructure.

## Who this is for

People who find the official MCP docs too abstract: small-business owners, authors, healthcare workers, hobbyists. Written by Dylan Asdale, a registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026).

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See `LICENSE`.
