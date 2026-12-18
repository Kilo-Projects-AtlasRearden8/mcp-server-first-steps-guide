# MCP First Steps

A beginner's manual for building your first Model Context Protocol (MCP) server — stdio vs HTTP, tools/resources/prompts, local testing, debugging, and publishing.

Written by **Asdale Dynamics, LLC** — a small Indiana company founded by Dylan Asdale, a registered nurse turned AI author. Dylan writes about AI "like a friend would": plain English, step by step, never condescending. You can find more of his work in *The Massive AI Manual* and on his hub site, dylanasdale.github.io.

This is a learning project, not production infrastructure. Everything here is local-first: no secrets, no API keys, no cloud accounts, and nothing that requires `pip install`. You can finish it on a laptop in airplane mode.

## What you'll build

A tiny MCP server called `book-chapters-mcp` that exposes a miniature book database:

- **Tool:** `get_chapter` — look up a chapter's title and content by id.
- **Resource:** `book://chapters` — read the list of all chapters.
- **Prompt:** `summarize_chapter` — a template that asks the assistant to summarize a chapter.

The server speaks JSON-RPC 2.0 over stdio (standard input/output) using only the Python standard library. Alongside it is a test suite that drives the server like a real MCP client would.

## Usage

### 1. Run the server

```
python3 mcp_stdio_server.py
```

The server waits for messages on stdin and writes JSON-RPC responses to stdout. Nothing except protocol messages ever goes to stdout; debug logs go to stderr.

### 2. Send it an initialize message

Every MCP conversation starts with `initialize`. Pipe this into the server — you should get exactly one JSON line back:

```
echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
  "params":{"protocolVersion":"2025-06-18","capabilities":{},
  "clientInfo":{"name":"my-client","version":"1.0.0"}}}' \
  | python3 mcp_stdio_server.py
```

### 3. Exercise every capability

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

Each command returns exactly one line of valid JSON.

### 4. Run the automated tests

```
python3 -m pytest
```

Expected: `12 passed`. All tests run offline with no network and no external packages.

## Read the manual

The step-by-step guide walks you through why we start with stdio, how HTTP differs, what tools/resources/prompts are for, how to test locally, how to debug the common "Failed to connect" error, and how to publish when you're ready.

- Markdown: start with `docs/01-intro.md`, then follow the links through `docs/06-publishing.md`.
- HTML: open `site/index.html` in any browser.

## Who this is for

People who find the official MCP docs too abstract — small-business owners, authors, healthcare workers, hobbyists, and anyone who knows a little Python and wants to make their data useful to an AI assistant. You don't need a computer science degree. You need curiosity and about an afternoon.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See `LICENSE`.
