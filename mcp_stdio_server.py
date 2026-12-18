"""MCP First Steps: a minimal Model Context Protocol server over stdio.

A learning implementation with no external dependencies (Python standard
library only). It speaks JSON-RPC 2.0 over stdin/stdout, one message per
line. Nothing except protocol messages is ever written to stdout, so MCP
clients (which read stdout) are never confused by debug output. Use stderr
for logs.

Run it:

    python3 mcp_stdio_server.py

Then send it messages on stdin, for example:

    echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
      "params":{"protocolVersion":"2025-06-18","capabilities":{},
      "clientInfo":{"name":"test","version":"1.0.0"}}}' \
      | python3 mcp_stdio_server.py
"""

from __future__ import annotations

import json
import sys
from typing import Any, Optional

SERVER_NAME = "book-chapters-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2025-06-18"

# Example data: chapters of a book. Fits the manual's author persona.
CHAPTERS: dict[str, dict[str, str]] = {
    "ch1": {
        "title": "Chapter 1 - Getting Started",
        "content": "Every journey begins with a single line of code.",
    },
    "ch2": {
        "title": "Chapter 2 - Tools, Resources, Prompts",
        "content": "MCP servers expose capabilities in three flavors.",
    },
    "ch3": {
        "title": "Chapter 3 - Shipping Your Server",
        "content": "Test locally, then publish.",
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "get_chapter",
        "description": "Return the title and content of a book chapter by id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "chapter_id": {
                    "type": "string",
                    "description": "Chapter id, e.g. ch1",
                }
            },
            "required": ["chapter_id"],
            "additionalProperties": False,
        },
    }
]

RESOURCES: list[dict[str, Any]] = [
    {
        "uri": "book://chapters",
        "name": "All chapters",
        "description": "List of available chapter ids and titles.",
        "mimeType": "application/json",
    }
]

PROMPTS: list[dict[str, Any]] = [
    {
        "name": "summarize_chapter",
        "description": "Write a short summary of a chapter.",
        "arguments": [
            {
                "name": "chapter_id",
                "description": "Chapter id to summarize",
                "required": True,
            }
        ],
    }
]


def _response(request_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _capabilities() -> dict[str, dict[str, object]]:
    return {
        "tools": {},
        "resources": {},
        "prompts": {},
    }


def handle_message(message: Any) -> Optional[dict[str, Any]]:
    """Handle one parsed JSON-RPC message.

    Returns the response dict to write to stdout, or None for notifications,
    which must not receive a response.
    """
    if not isinstance(message, dict):
        return _error(None, -32600, "Invalid Request")

    request_id = message.get("id", None)

    method = message.get("method")
    if not isinstance(method, str):
        return _error(request_id, -32600, "Invalid Request: method missing")

    params = message.get("params")
    if params is None:
        params = {}

    try:
        if method == "initialize":
            return _response(
                request_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": _capabilities(),
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            )

        if method == "initialized":
            # Client notification after initialize: no response allowed.
            return None

        if method == "tools/list":
            return _response(request_id, {"tools": TOOLS})

        if method == "tools/call":
            return _handle_tools_call(request_id, params)

        if method == "resources/list":
            return _response(request_id, {"resources": RESOURCES})

        if method == "resources/read":
            return _handle_resources_read(request_id, params)

        if method == "prompts/list":
            return _response(request_id, {"prompts": PROMPTS})

        if method == "prompts/get":
            return _handle_prompts_get(request_id, params)

        return _error(request_id, -32601, f"Method not found: {method}")
    except Exception as exc:  # noqa: BLE001 - turn bugs into JSON-RPC errors
        return _error(request_id, -32603, f"Internal error: {exc}")


def _handle_tools_call(request_id: Any, params: Any) -> dict[str, Any]:
    if not isinstance(params, dict):
        return _error(request_id, -32602, "Invalid params: expected object")
    name = params.get("name")
    arguments = params.get("arguments")
    if arguments is None:
        arguments = {}
    if name != "get_chapter":
        return _error(request_id, -32602, f"Unknown tool: {name}")
    chapter_id = arguments.get("chapter_id")
    chapter = CHAPTERS.get(chapter_id)
    if chapter is None:
        return _error(request_id, -32602, f"Unknown chapter: {chapter_id}")
    text = f"{chapter['title']}\n\n{chapter['content']}"
    return _response(request_id, {"content": [{"type": "text", "text": text}]})


def _handle_resources_read(request_id: Any, params: Any) -> dict[str, Any]:
    if not isinstance(params, dict):
        return _error(request_id, -32602, "Invalid params: expected object")
    uri = params.get("uri")
    if uri == "book://chapters":
        listing = {cid: ch["title"] for cid, ch in CHAPTERS.items()}
        return _response(
            request_id,
            {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": json.dumps(listing),
                    }
                ]
            },
        )
    return _error(request_id, -32602, f"Unknown resource: {uri}")


def _handle_prompts_get(request_id: Any, params: Any) -> dict[str, Any]:
    if not isinstance(params, dict):
        return _error(request_id, -32602, "Invalid params: expected object")
    name = params.get("name")
    arguments = params.get("arguments")
    if arguments is None:
        arguments = {}
    if name != "summarize_chapter":
        return _error(request_id, -32602, f"Unknown prompt: {name}")
    chapter_id = arguments.get("chapter_id", "ch1")
    text = (
        f"Please summarize chapter {chapter_id} in plain English, "
        "in no more than three sentences."
    )
    return _response(
        request_id,
        {
            "description": "Chapter summary prompt",
            "messages": [
                {"role": "user", "content": {"type": "text", "text": text}}
            ],
        },
    )


def _write(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def _log(message: str) -> None:
    sys.stderr.write(f"[mcp-stdio-server] {message}\n")
    sys.stderr.flush()


def run() -> None:
    """Read JSON-RPC messages from stdin and write responses to stdout."""
    _log("server starting")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            _write(_error(None, -32700, "Parse error"))
            continue
        response = handle_message(message)
        if response is not None:
            _write(response)
    _log("server stopping")


if __name__ == "__main__":
    run()
