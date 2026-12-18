# 2. Stdio vs HTTP: How the Client Reaches Your Server

An MCP client needs two things to talk to your server: a **transport** (how messages travel) and a **protocol** (what the messages say). MCP's protocol is JSON-RPC 2.0 — one JSON object per message. The transport is the pipe those JSON objects flow through.

This manual starts with **stdio** for one reason: it is the easiest transport to test, debug, and understand. You can run your server and type messages into it by hand. HTTP is powerful, but it adds concepts — ports, servers, CORS, headers — that obscure what MCP itself is doing. Learn the protocol first, then add the transport.

## Stdio: standard in, standard out

With stdio, the MCP client starts your server as a child process. The client writes JSON messages to your server's **stdin** (standard input). Your server writes JSON responses to its **stdout** (standard output). Anything your server writes to **stderr** (standard error) is invisible to the client — that is where debug logs go.

This is why so many beginner examples break: they `print()` debug text to stdout. The client reads stdout expecting JSON, gets `Debug: starting up...`, and fails to parse it. The error you see? "Failed to connect." Not very helpful.

Here is the rule that fixes half of all MCP stdio bugs:

> **Never write anything to stdout except JSON-RPC protocol messages. Put logs on stderr.**

The server in this repository (`mcp_stdio_server.py`) follows that rule: `_write()` sends JSON to stdout, `_log()` sends diagnostics to stderr.

You can test a stdio server without any MCP client at all. Pipe a message into it:

```
echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
  "params":{"protocolVersion":"2025-06-18","capabilities":{},
  "clientInfo":{"name":"test","version":"1.0.0"}}}' \
  | python3 mcp_stdio_server.py
```

You should see exactly one line of JSON come back — the initialize response — and nothing else.

## HTTP: when you need it

HTTP (specifically "streamable HTTP" in MCP) lets clients connect to your server over a network, like an ordinary web server. Your server listens on a port, accepts POST requests, and returns JSON responses.

Use HTTP when:

- Your server runs on a different machine than the client.
- You want to expose your MCP server to the internet or a local network.
- The client cannot start a local process (for example, a web-based AI assistant).

HTTP costs complexity. You need a web framework, a port, error handling for broken connections, and usually some kind of process manager so your server restarts if it crashes. For a first MCP server, stdio is enough. Ship stdio first. Add HTTP later if you need it.

## Side by side

| | Stdio | HTTP |
|---|---|---|
| How the client starts your server | Launches it as a child process | Connects to a listening port |
| Where messages go | stdin → stdout | POST requests → responses |
| Easiest way to test | Type messages into stdin | curl or an HTTP client |
| Debug output | Goes to stderr | Goes to logs |
| Best for | Learning, local tools, desktop clients | Networked services, public servers |

Both transports speak the same MCP protocol. The methods (`initialize`, `tools/list`, `tools/call`, and so on) are identical. That is why this manual teaches the protocol through stdio first: once your server works over stdio, moving to HTTP is mostly a packaging change.

## Your first stdio message

Copy the server from the repository, then run this in your terminal:

```
python3 mcp_stdio_server.py
```

In another terminal — or by piping — send it an initialize message:

```
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"my-client","version":"1.0.0"}}}' | python3 mcp_stdio_server.py
```

Expected output (one line):

```json
{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18","capabilities":{"tools":{},"resources":{},"prompts":{}},"serverInfo":{"name":"book-chapters-mcp","version":"1.0.0"}}}
```

If you see that, your server speaks MCP. If you see nothing, or an error, see [05-debugging.md](05-debugging.md).

Next: what can your server actually offer the client? [Tools, resources, and prompts →](03-tools-resources-prompts.md)

---

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
