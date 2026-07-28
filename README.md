# context-hub

Local-first project memory and context packs for AI-assisted research and writing.

## Idea

When you work on a long-running project (a book, a research program, a piece of
software architecture) across multiple AI assistants (ChatGPT, Perplexity/Comet,
etc.), context gets scattered across chats. context-hub is a small local
"memory service" that stores the canon of your project separately from chat
history, and lets any assistant read/propose changes to it through a simple
HTTP API and a browser extension.

## Structure

- `hub/context_hub.py` -- core storage: projects, collections
  (`doctrine`, `decisions`, `research`, `sessions`), and a lifecycle of
  `raw -> proposed -> accepted -> rejected`.
- `hub/mcp_server.py` -- local HTTP server (`127.0.0.1:8787`) exposing methods
  like `book.propose_change`, `book.accept_change`, `book.add_research`,
  `book.build_context_pack`.
- `extension/` -- a minimal browser extension (Manifest V3) for ChatGPT and
  Perplexity that adds two buttons: save the last assistant reply into the
  project as research, and copy a context pack (accepted doctrine + decisions
  + open questions) to the clipboard.

## Data model

Each project is a folder of JSON files, one per collection. Every item has an
id, status, author, title, body, sources and timestamps. Only accepted items
are considered canon; agents can only propose changes, a human accepts them.

## Running locally

```bash
cd hub
set CONTEXT_HUB_TOKEN=your-secret-token   # optional but recommended
python mcp_server.py
```

Then load the `extension/` folder as an unpacked extension in Chrome/Comet
(`chrome://extensions` -> Developer mode -> Load unpacked).

## Status

Early prototype. Known gaps: no real MCP transport yet (plain HTTP JSON for
now), no CLI review tool, single default project. Contributions and forks are
welcome.

## License

MIT (see LICENSE).
