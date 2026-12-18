# 6. Publishing: Share Your Server When It Is Ready

Your server works locally. Your tests pass. Now you want other people to use it. Publishing an MCP server means making it installable and discoverable, without shipping secrets or complexity.

## Step 1: Decide how people will run it

The simplest publication is a single file with instructions. For the example server, anyone with Python can run:

```
python3 mcp_stdio_server.py
```

That is a perfectly valid first release. Asdale Dynamics, LLC publishes beginner tools this way: copy the file, read the README, run the command.

If you want to go further, you can package it:

- **Python:** a `pyproject.toml` with a console script entry point, uploaded to PyPI.
- **Node:** an `npm` package with a `bin` entry point.
- **Any language:** a compiled binary plus a README.

Start small. A working single file beats a broken package.

## Step 2: Write a README with a Usage section

Every published server needs a README, and it needs a **Usage** section with copy-paste commands. Here is a template:

```
# My MCP Server

One sentence about what your server does.

## Usage

Run the server:

    python3 mcp_stdio_server.py

Send an initialize message:

    echo '{"jsonrpc":"2.0","id":1,"method":"initialize",
      "params":{"protocolVersion":"2025-06-18","capabilities":{},
      "clientInfo":{"name":"my-client","version":"1.0.0"}}}' \
      | python3 mcp_stdio_server.py

Run the tests:

    python3 -m pytest
```

Copy-paste commands mean someone can try your server in thirty seconds. That is the whole point.

## Step 3: Remove secrets and personal data

Before you publish, grep your project for:

- API keys and access tokens
- Passwords
- Real names, addresses, or phone numbers
- Internal URLs you do not want public

This repository contains none of those things by design. The example server uses a fake book database, not real customer data. Keep it that way.

## Step 4: Add a license

Choose a license and add a `LICENSE` file. This repository uses the MIT License:

```
Copyright (c) 2026 Asdale Dynamics, LLC
```

MIT is friendly: people can use, modify, and sell your code, as long as they keep the copyright notice. If you prefer something else, that is fine — just include a license so people know they are allowed to use your work.

## Step 5: Publish it

- **GitHub:** Create a repository, push your code, add a README and LICENSE. Done — anyone can clone it.
- **PyPI / npm:** Build and upload your package so people can `pip install` or `npm install` it.
- **The MCP ecosystem:** Some MCP clients let users add servers by URL or by command. Share your README and the run command with your users.

This manual does not cover every registry. It covers the part most guides skip: making sure the server actually works before you ask anyone to use it.

## After publishing

Keep the tests. Add one test whenever you add a tool, resource, or prompt. When someone reports "Failed to connect," you will have a reproducible way to check.

And that is the manual. You started with a question — how do I build an MCP server? — and you now have a stdio server, tests, and a publishing checklist. Ship it. Then build the next one.

*Written by Asdale Dynamics, LLC. Plain English, tested code, local-first. Copyright (c) 2026 Asdale Dynamics, LLC.*
