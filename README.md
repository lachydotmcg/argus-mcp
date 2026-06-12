# argus-mcp

MCP server wrapper for [Argus](https://github.com/lachydotmcg/argus), exposing Argus as tools that MCP clients such as Claude Code can call directly from a conversation.

This package intentionally lives outside the main Argus repo. Argus keeps doing
the OSINT work; this server is a thin protocol layer.

> Argus is a defensive privacy tool. Use it on yourself, or on a target you are
> explicitly authorized to investigate.

## Tools

- `enumerate_username`: check one username across Argus's curated platform list
  and return the found profiles.
- `run_full_scan`: run username enumeration, optional username variants, Gemini
  grounded web intelligence, optional Google Custom Search, optional HIBP, and a
  structured risk summary.
- `generate_report`: turn a scan result into Argus's existing HTML and JSON
  reports.

Scan tools require `authorized=true`. Set that only when you are scanning your
own footprint or a target you are explicitly allowed to investigate.

## Install

Install this MCP server and Argus into the same Python environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install "git+https://github.com/lachydotmcg/argus.git"
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
pip install "git+https://github.com/lachydotmcg/argus.git"
```

During local development, you can install Argus from a sibling checkout instead:

```powershell
pip install -e ..\argus
```

If you do not want to install Argus into the same environment, set `ARGUS_SOURCE_PATH` to the Argus source checkout.

## Claude Code

Local stdio server:

```bash
claude mcp add \
  --env ARGUS_SOURCE_PATH=/path/to/argus \
  --env GEMINI_API_KEY=your-gemini-key \
  --transport stdio \
  argus \
  -- /path/to/argus-mcp/.venv/bin/python -m argus_mcp.server
```

Windows PowerShell:

```powershell
claude mcp add `
  --env ARGUS_SOURCE_PATH=C:\path\to\argus `
  --env GEMINI_API_KEY=your-gemini-key `
  --transport stdio `
  argus `
  -- C:\path\to\argus-mcp\.venv\Scripts\python.exe -m argus_mcp.server
```

Gemini is optional for `enumerate_username`, but `run_full_scan` needs
`GEMINI_API_KEY` or `GOOGLE_API_KEY` for live web intelligence. For exact dork
operator execution, also set `GOOGLE_CSE_KEY` and `GOOGLE_CSE_CX`. For breach
checks, set `HIBP_API_KEY`.

## Development

```powershell
python -m unittest discover -s tests
python -m compileall src tests
```

The MCP SDK is pinned to stable `mcp` v1.x because the upstream Python SDK docs
currently mark v2 as alpha.
