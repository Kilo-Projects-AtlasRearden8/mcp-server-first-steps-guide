# 5. Debugging: What to Do When the Client Says "Failed to Connect"

"Failed to connect" is the least helpful error message in MCP. It tells you something is wrong, but not what. This section lists the most common beginner mistakes, in order from most to least likely, and how to fix each one.

## Mistake 1: Debug output on stdout (most common)

Your server writes `print("Starting up...")` or logging to stdout. The MCP client reads stdout expecting JSON, finds plain text, and fails to parse it.

**Fix:** Only JSON-RPC messages go on stdout. Send all diagnostics to stderr:

```python
import sys

sys.stderr.write("debug: got a message\n")
sys.stdout.write(json.dumps(response) + "\n")
sys.stdout.flush()
```

The server in this repository already separates them: `_write()` for stdout, `_log()` for stderr.

**Quick check:** Run your server with an initialize message piped in. If you see more than one line of stdout, or any line that is not JSON, you found the bug.

## Mistake 2: Forgetting the initialize handshake

An MCP conversation must begin with `initialize`. The client sends it, your server replies with protocol version, capabilities, and server info, and then the client sends an `initialized` notification. If your server answers `tools/list` before `initialize`, some clients will refuse to talk to it.

**Fix:** Implement `initialize` first, exactly as shown in `mcp_stdio_server.py`. Accept `initialized` as a notification and return no response for it.

## Mistake 3: Answering a notification

JSON-RPC notifications have no `id`. Your server must never reply to them — not even with an error. If you do, strict clients may drop the connection.

**Fix:** In `handle_message`, return `None` for notifications and skip the `_write()` call when the result is `None`. The example server does this for `initialized`.

## Mistake 4: stdout and stderr swapped

Some frameworks or `print()` configurations write to the wrong stream. If the client sees your logs as protocol messages, it breaks.

**Fix:** Be explicit. `sys.stdout.write()` for protocol, `sys.stderr.write()` for logs. Test by running the server and confirming stderr carries the logs while stdout carries only JSON.

## Mistake 5: Malformed JSON-RPC

Missing `jsonrpc: "2.0"`, missing `id` on a request, or a response whose `id` does not match the request will confuse clients.

**Fix:** Always echo the request's `id` in the response. Always include `jsonrpc: "2.0"`. The example server builds responses with `_response()` and `_error()`, which handle both fields for you.

## Mistake 6: Crashing on bad input

A client might send garbage. If your server throws an unhandled exception and exits, the client sees a connection drop.

**Fix:** Wrap message handling so exceptions become JSON-RPC internal errors (-32603), and the server keeps reading the next line:

```python
try:
    response = handle_message(message)
except Exception as exc:
    response = _error(request_id, -32603, f"Internal error: {exc}")
```

The example server already wraps `handle_message` this way.

## Mistake 7: The client cannot find your server

When you configure a real MCP client, you give it a command to start your server, like `python3 /home/dylan/mcp-server-first-steps-guide/mcp_stdio_server.py`. If the path is wrong, or Python is not on the client's PATH, the client cannot launch the server.

**Fix:** Test the exact command the client will run, from the directory the client will run it in:

```
python3 /absolute/path/to/mcp_stdio_server.py
```

Then pipe a message into it.

## A debugging workflow

1. Run the server manually and pipe in `initialize`. One JSON line back? Good.
2. Run `python3 -m pytest`. All green? Good.
3. Check stderr for your logs while the tests run.
4. Configure the real client with the exact command and path.
5. Reproduce the failure with one message at a time. Do not guess — send the message and read the reply.

## When nothing works

If you have checked all of the above and the client still will not connect, look at the client's own logs (often under `Help → Developer Tools` or in a `logs` folder). MCP clients usually write a more specific reason there: "invalid JSON," "unknown method," or "process exited with code 1."

Still stuck? Re-read [02-stdio-vs-http.md](02-stdio-vs-http.md) to confirm you are using the right transport, then walk through [03-tools-resources-prompts.md](03-tools-resources-prompts.md) to confirm your capabilities are declared correctly.

You will get there. Every MCP author has stared at "Failed to connect" at least once: [publishing →](06-publishing.md)

---

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
