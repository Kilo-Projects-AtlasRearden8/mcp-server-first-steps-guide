"""Tests for mcp_stdio_server.py. Runs offline with pytest; no network."""

import json
import subprocess
import sys
from pathlib import Path

from mcp_stdio_server import handle_message

ROOT = Path(__file__).resolve().parent.parent

INITIALIZE = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0.0"},
    },
}


def test_initialize_returns_protocol_version_and_server_info():
    response = handle_message(INITIALIZE)
    assert response["jsonrpc"] == "2.0"
    assert response["id"] == 1
    result = response["result"]
    assert result["protocolVersion"] == "2025-06-18"
    assert result["serverInfo"]["name"] == "book-chapters-mcp"
    assert result["serverInfo"]["version"] == "1.0.0"
    assert set(result["capabilities"]) == {"tools", "resources", "prompts"}


def test_tools_list_returns_get_chapter():
    message = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
    response = handle_message(message)
    assert response["id"] == 2
    tools = response["result"]["tools"]
    assert any(tool["name"] == "get_chapter" for tool in tools)


def test_tools_call_get_chapter_returns_text():
    message = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "get_chapter", "arguments": {"chapter_id": "ch1"}},
    }
    response = handle_message(message)
    assert response["id"] == 3
    text = response["result"]["content"][0]["text"]
    assert "Chapter 1" in text
    assert "single line of code" in text


def test_tools_call_unknown_chapter_is_error():
    message = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {"name": "get_chapter", "arguments": {"chapter_id": "nope"}},
    }
    response = handle_message(message)
    assert response["error"]["code"] == -32602


def test_tools_call_unknown_tool_is_error():
    message = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {"name": "no_such_tool", "arguments": {}},
    }
    response = handle_message(message)
    assert response["error"]["code"] == -32602


def test_resources_list_and_read():
    list_message = {"jsonrpc": "2.0", "id": 6, "method": "resources/list", "params": {}}
    list_response = handle_message(list_message)
    assert any(res["uri"] == "book://chapters" for res in list_response["result"]["resources"])

    read_message = {
        "jsonrpc": "2.0",
        "id": 7,
        "method": "resources/read",
        "params": {"uri": "book://chapters"},
    }
    read_response = handle_message(read_message)
    assert read_response["result"]["contents"][0]["uri"] == "book://chapters"


def test_resources_read_unknown_uri_is_error():
    message = {
        "jsonrpc": "2.0",
        "id": 8,
        "method": "resources/read",
        "params": {"uri": "book://nothing"},
    }
    response = handle_message(message)
    assert response["error"]["code"] == -32602


def test_prompts_list_and_get():
    list_message = {"jsonrpc": "2.0", "id": 9, "method": "prompts/list", "params": {}}
    list_response = handle_message(list_message)
    assert any(prompt["name"] == "summarize_chapter" for prompt in list_response["result"]["prompts"])

    get_message = {
        "jsonrpc": "2.0",
        "id": 10,
        "method": "prompts/get",
        "params": {"name": "summarize_chapter", "arguments": {"chapter_id": "ch2"}},
    }
    get_response = handle_message(get_message)
    assert "ch2" in get_response["result"]["messages"][0]["content"]["text"]


def test_unknown_method_error():
    message = {"jsonrpc": "2.0", "id": 11, "method": "does/not/exist", "params": {}}
    response = handle_message(message)
    assert response["error"]["code"] == -32601


def test_invalid_request_error():
    message = {"jsonrpc": "2.0", "id": 12, "params": {}}
    response = handle_message(message)
    assert response["error"]["code"] == -32600


def test_notification_gets_no_response():
    message = {"jsonrpc": "2.0", "method": "initialized"}
    assert handle_message(message) is None


def test_stdio_round_trip_is_single_json_line():
    init = json.dumps(INITIALIZE, separators=(",", ":"))
    completed = subprocess.run(
        [sys.executable, str(ROOT / "mcp_stdio_server.py")],
        input=init + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert completed.returncode == 0, completed.stderr
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    assert len(lines) == 1, f"expected exactly one stdout line, got: {lines!r}"
    response = json.loads(lines[0])
    assert response["result"]["serverInfo"]["name"] == "book-chapters-mcp"
