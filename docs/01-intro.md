# 1. Welcome: What MCP Is and Who This Manual Is For

**MCP First Steps** is a beginner's manual for building your first Model Context Protocol (MCP) server. It is written by Asdale Dynamics, LLC — a small Indiana company founded by Dylan Asdale, a registered nurse turned AI author, who writes about AI "like a friend would": plain English, step by step, never condescending.

If you have ever copied an MCP example from the official spec, pasted it into a file, run it, and watched an MCP client say "Failed to connect" with no explanation, this manual is for you. You do not need to be a professional software engineer. You need a little Python, a text editor, and the patience to read one error message at a time.

## What is MCP, really?

MCP stands for Model Context Protocol. Think of it as a waiter in a restaurant.

The customer is an AI assistant — for example, Claude Desktop, or another MCP host. The kitchen is your data or your code: a spreadsheet, a book database, a local folder of notes, a shopping list. MCP is the protocol the waiter uses to take the customer's order, carry it to the kitchen, bring the food back, and check that everyone is happy with the meal.

Before MCP, every AI tool needed its own custom adapter for every data source. With MCP, any MCP client can talk to any MCP server, as long as both speak the same protocol. Your server can expose three things:

- **Tools** — actions the assistant can run (look up a chapter, add a row to a spreadsheet).
- **Resources** — read-only data the assistant can read (a file, a chapter, a list of products).
- **Prompts** — ready-made templates the assistant can use to ask you things ("summarize this chapter").

## Why this manual exists

The official MCP specification is excellent reference material, but it is written for people who already know what a client-server handshake is, what JSON-RPC means, and why stdout must stay clean. It assumes context that beginners do not have yet. The example repositories on GitHub are runnable, but they do not explain which lines are transport boilerplate and which lines are your own business logic.

So people copy-paste. The example breaks. They search Discord and StackOverflow for fragments. They give up, or they ship servers that crash MCP clients.

This manual takes a different path:

1. You start with the simplest possible transport: **stdio** (standard input and output).
2. You build one tiny server that exposes tools, resources, and prompts.
3. You test it locally by typing messages into it yourself.
4. You debug the most common mistakes.
5. Only then do you look at HTTP and publishing.

Everything here is local-first. No secrets, no API keys, no cloud accounts required. You can finish this manual on a laptop in airplane mode.

## What you will build

In this repository you will find `mcp_stdio_server.py`, a complete MCP server written with only the Python standard library — no `pip install` required. It exposes a tiny book database: chapters you can look up with a tool, read as a resource, and summarize with a prompt. It is intentionally small so you can read every line and understand what it does.

Alongside the server is a test suite (`tests/test_mcp_server.py`) that talks to the server the way a real MCP client would. You can run it offline:

```
python3 -m pytest
```

If all tests pass, your server speaks MCP correctly.

## How the manual is organized

- **[02-stdio-vs-http.md](02-stdio-vs-http.md)** — Why we start with stdio, and how HTTP differs.
- **[03-tools-resources-prompts.md](03-tools-resources-prompts.md)** — The three MCP capability types, with examples from the book server.
- **[04-local-testing.md](04-local-testing.md)** — How to test your server locally, by hand and automatically.
- **[05-debugging.md](05-debugging.md)** — The most common errors and how to fix them.
- **[06-publishing.md](06-publishing.md)** — How to share your server with others.

Each page includes copy-paste examples. Try them. Break them. Fix them. That is how you learn.

## Who this is for

This manual was written for people like Dylan Asdale himself: a registered nurse who became an AI author and founder of Asdale Dynamics, LLC. You might be a small-business owner, an author, a healthcare worker, a hobbyist, or anyone who knows a little Python and wants to make their data useful to an AI assistant. You do not need a computer science degree. You need curiosity and about an afternoon.

If you are already comfortable writing production network services, this manual will feel too slow. That is fine — it was not written for you. It was written for the person who finds the docs too abstract and wants a friend to walk them through it, one step at a time.

## Conventions

- Code blocks you can copy and paste look like this.
- File names appear in backticks, like `mcp_stdio_server.py`.
- Links to other pages in this manual are ordinary relative links, so they work whether you read these files in a text editor, on GitHub, or in the static HTML site under `site/`.

Ready? Let's start with the simplest question: how does the client actually reach your server? [Read about stdio vs HTTP →](02-stdio-vs-http.md)

---

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
