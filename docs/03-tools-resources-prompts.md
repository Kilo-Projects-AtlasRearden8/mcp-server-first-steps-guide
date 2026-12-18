# 3. Tools, Resources, and Prompts: What Your Server Can Offer

An MCP server offers capabilities in three flavors: **tools**, **resources**, and **prompts**. Think of them as the kitchen's menu:

- A **tool** is something the assistant *does* for you: look up a chapter, add an item to a list, send an email.
- A **resource** is something the assistant *reads*: a file, a chapter, a database row.
- A **prompt** is a template the assistant uses to *ask you* something: "Summarize this chapter," "Draft an email to this customer."

The assistant decides which to use. Your job is to declare what you offer and then implement it when asked.

## Tools: actions the assistant can run

Tools are the most common MCP capability. Each tool has a name, a description (so the assistant knows when to use it), and an input schema (a JSON Schema describing what arguments it takes).

In the example server, there is one tool, `get_chapter`:

```json
{
  "name": "get_chapter",
  "description": "Return the title and content of a book chapter by id.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "chapter_id": { "type": "string", "description": "Chapter id, e.g. ch1" }
    },
    "required": ["chapter_id"],
    "additionalProperties": false
  }
}
```

When the client calls it, it sends `tools/call` with the tool name and arguments:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": { "name": "get_chapter", "arguments": { "chapter_id": "ch1" } }
}
```

Your server replies with content:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      { "type": "text", "text": "Chapter 1 - Getting Started\n\nEvery journey begins with a single line of code." }
    ]
  }
}
```

Tools can do anything Python can do: read files, query spreadsheets, call local APIs, calculate totals. Keep your first tool small. One tool that does one thing well is a perfect first server.

## Resources: read-only data the assistant can read

Resources are like files the assistant can open. Each resource has a URI (like `book://chapters`), a name, an optional description, and a MIME type.

To offer resources, your server handles two methods:

- `resources/list` — return the list of available resources.
- `resources/read` — the client gives you a URI; you return its contents.

Example: `resources/read` for `book://chapters` returns a JSON listing of every chapter id and title:

```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "result": {
    "contents": [
      {
        "uri": "book://chapters",
        "mimeType": "application/json",
        "text": "{\"ch1\": \"Chapter 1 - Getting Started\", \"ch2\": \"Chapter 2 - Tools, Resources, Prompts\", \"ch3\": \"Chapter 3 - Shipping Your Server\"}"
      }
    ]
  }
}
```

Resources are read-only. If the assistant needs to *change* something, use a tool instead. This separation keeps your server's contract clear: tools mutate or compute, resources provide data.

## Prompts: templates the assistant can use

Prompts are pre-written message templates. The assistant can offer a prompt to the user ("Would you like me to summarize this chapter?") and then fill in the blanks.

To offer prompts, handle `prompts/list` (declare your prompts and their arguments) and `prompts/get` (return the filled-in message).

Example: `prompts/get` for `summarize_chapter` with `chapter_id: ch2`:

```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "result": {
    "description": "Chapter summary prompt",
    "messages": [
      {
        "role": "user",
        "content": { "type": "text", "text": "Please summarize chapter ch2 in plain English, in no more than three sentences." }
      }
    ]
  }
}
```

Prompts are where your voice as the author shows through. A prompt can say "explain this like I'm five" or "write this for a nursing journal." The assistant follows your template.

## How to choose

| Capability | Use it when | Example |
|---|---|---|
| Tool | The assistant needs to *do* something or compute something | Look up a chapter by id |
| Resource | The assistant needs to *read* data | Show all chapter titles |
| Prompt | You want a *reusable way of asking* | Summarize a chapter |

Most beginner servers start with one tool, add a resource, then add a prompt. That order matches this manual: tools are the easiest to test by hand, resources come next, prompts last.

## Try it yourself

With the server running, send each message and watch the reply:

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

Each should return exactly one line of valid JSON. If one returns an error, [05-debugging.md](05-debugging.md) walks through the usual suspects.

Now that you know what your server can offer, let's make sure you can trust it: [local testing →](04-local-testing.md)

---

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
