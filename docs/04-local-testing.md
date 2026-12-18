# 4. Local Testing: Prove Your Server Works Before Anyone Else Uses It

The most common way an MCP server breaks in public is that nobody tested it in private. This section shows how to test your server locally, by hand and automatically, without installing the `mcp` package or connecting to any cloud service.

## Test 1: The echo test (no code required)

You can test a stdio server with nothing but your terminal. Pipe an initialize message into it:

```
echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
  "params":{"protocolVersion":"2025-06-18","capabilities":{},
  "clientInfo":{"name":"test","version":"1.0.0"}}}' \
  | python3 mcp_stdio_server.py
```

What to look for:

- Exactly one line comes back on stdout.
- It parses as JSON.
- The `result.serverInfo.name` matches your server's name.
- Nothing else appears on stdout. If you see debug printouts, that is a bug — move them to stderr (see [05-debugging.md](05-debugging.md)).

## Test 2: Exercise every capability

Send each method and check the reply:

| Method | What it proves |
|---|---|
| `initialize` | The handshake works |
| `tools/list` | The server declares its tools |
| `tools/call` | The server runs a tool and returns content |
| `resources/list` | The server declares its resources |
| `resources/read` | The server returns resource data |
| `prompts/list` | The server declares its prompts |
| `prompts/get` | The server returns a filled-in prompt |

Copy the examples from [03-tools-resources-prompts.md](03-tools-resources-prompts.md) and run them one by one. Every reply should be one line of valid JSON with `"id"` matching the request you sent.

## Test 3: Automated tests you can run anytime

Manual testing is fine while you develop, but you will change code and forget to re-check everything. That is why this repository includes `tests/test_mcp_server.py`. It starts your server as a subprocess, sends JSON-RPC messages, and checks the responses — the same conversation a real MCP client would have.

Run it:

```
python3 -m pytest
```

Expected result:

```
12 passed in 0.09s
```

All tests run offline. No network, no API keys, no `pip install`. If a test fails, pytest tells you exactly which message and which assertion failed.

The test suite covers:

- initialize returns protocol version, capabilities, and server info
- tools/list returns `get_chapter`
- tools/call returns chapter content
- unknown tool and unknown chapter return errors
- resources/list and resources/read work
- unknown resource URI returns an error
- prompts/list and prompts/get work
- unknown methods return -32601
- notifications (`initialized`) get no response
- A full stdio round trip produces exactly one stdout line

## Test 4: Bad input, good errors

A good MCP server fails nicely. Try these and confirm you get JSON-RPC errors, not crashes:

- Garbage text instead of JSON → parse error (-32700)
- A method that does not exist → method not found (-32601)
- A tool call with missing arguments → invalid params (-32602)

Your server should answer each with a single JSON line containing `"error"`, then keep running for the next message.

## When you are ready for a real client

If you have Claude Desktop or another MCP host, you can point it at your stdio server through its MCP configuration. The configuration tells the client to run `python3 /path/to/mcp_stdio_server.py` as a command. Until then, the echo tests and pytest suite are enough to prove your server works.

Once your tests pass, you are ready to debug the mistakes that still happen: [debugging →](05-debugging.md)

---

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
