# Architecture

This document describes how the AI Requirement Analyst system is structured, how components communicate, and how a typical request flows through the stack.

## System Overview

The project follows a **client–server MCP pattern**:

- The **client** hosts an LLM agent (OpenAI Agents SDK) that reasons about user queries.
- The **server** exposes tools over MCP that give the agent read-only access to local requirement documents.
- Communication uses **stdio** (standard input/output), so the server runs as a subprocess of the client with no network port exposed.

This design keeps document access sandboxed behind explicit tool calls and makes the agent auditable—you can see exactly which files were read or searched.

## Component Diagram

```mermaid
flowchart LR
    subgraph Presentation
        CLI["CLI REPL\n(client/client.py)"]
    end

    subgraph AgentLayer["Agent Layer"]
        Instructions["System Instructions\n+ USER_STORY_PROMPT"]
        AgentSDK["OpenAI Agent\n(Requirement Analyst)"]
        Runner["Runner.run()"]
    end

    subgraph MCPLayer["MCP Layer"]
        StdioClient["MCPServerStdio"]
        StdioServer["FastMCP Server\n(server.py)"]
    end

    subgraph ToolLayer["Tool Layer (tools.py)"]
        T1["list_files"]
        T2["read_file"]
        T3["compare_files"]
        T4["search_requirements"]
    end

    subgraph DataLayer["Data Layer"]
        FS["data/ filesystem\n*.md files"]
    end

    subgraph LLM["OpenAI"]
        API["Chat / Responses API"]
    end

    CLI --> AgentSDK
    Instructions --> AgentSDK
    AgentSDK --> Runner
    Runner <--> API
    AgentSDK <--> StdioClient
    StdioClient <-->|"stdio JSON-RPC"| StdioServer
    StdioServer --> T1 & T2 & T3 & T4
    T1 & T2 & T3 & T4 --> FS
```

## Sequence Diagram

A typical user request that requires reading and synthesizing documents:

```mermaid
sequenceDiagram
    actor User
    participant Client as client/client.py
    participant Agent as OpenAI Agent
    participant OpenAI as OpenAI API
    participant MCP as MCP Server (stdio)
    participant Tools as tools.py
    participant Data as data/

    User->>Client: "Write user stories from meeting_notes.md"
    Client->>Agent: Runner.run(query)
    Agent->>OpenAI: LLM request (with tool definitions)
    OpenAI-->>Agent: Call list_files()
    Agent->>MCP: list_files
    MCP->>Tools: list_files()
    Tools->>Data: iterdir data/
    Data-->>Tools: filenames
    Tools-->>MCP: ["meeting_notes.md", ...]
    MCP-->>Agent: tool result

    Agent->>OpenAI: Continue with tool results
    OpenAI-->>Agent: Call read_file("meeting_notes.md")
    Agent->>MCP: read_file
    MCP->>Tools: read_file(filename)
    Tools->>Data: read meeting_notes.md
    Data-->>Tools: file contents
    Tools-->>MCP: text
    MCP-->>Agent: tool result

    Agent->>OpenAI: Synthesize final answer
    OpenAI-->>Agent: Markdown user stories
    Agent-->>Client: RunResult
    Client-->>User: Print final_output
```

## Component Responsibilities

### `client/client.py`

- Loads environment variables and connects to the MCP server via `MCPServerStdio`.
- Configures the agent with business-analyst instructions and the user-story prompt template.
- Runs an interactive loop: read user input → `Runner.run(agent, query)` → print results.

### `server.py`

- Thin entry point that creates a `FastMCP` instance named "Requirement Analyst Server".
- Delegates tool registration to `tools.py` and runs the MCP protocol loop.

### `tools.py`

- Defines four MCP tools bound to the `data/` directory.
- All file I/O is local and synchronous; no database or external storage.
- `compare_files` uses Python's `difflib.unified_diff` for line-by-line diffs.
- `search_requirements` scans `*.md` files case-insensitively and returns matching lines grouped by file.

### `prompts.py`

- Contains `USER_STORY_PROMPT`, a markdown template the agent follows when generating Agile artifacts (Epic, User Story, Acceptance Criteria, Edge Cases, NFRs).

### `data/`

- Sample requirement documents used for development and demos.
- `requirements_v1.md` / `requirements_v2.md` illustrate version drift (e.g. "reset password" vs no password reset).
- `meeting_notes.md` captures informal stakeholder requests.

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| MCP over stdio | No open ports; simple subprocess lifecycle; compatible with MCP inspectors and IDEs |
| FastMCP | Minimal boilerplate for defining and serving tools |
| OpenAI Agents SDK | Built-in MCP server integration and agent orchestration |
| Local `data/` folder | Easy to extend; no external document store required for prototyping |
| Tool-first retrieval | Agent instructions forbid guessing; all facts must come from tool calls |

## Data Flow Summary

```
User query
    → Agent (decides which tools to call)
    → MCP stdio transport
    → Tool handlers (list / read / compare / search)
    → data/*.md
    → Tool results back to Agent
    → LLM synthesis
    → Structured markdown output
```

## Extension Points

- **New tools** — Add functions in `tools.py` and register them with `@mcp.tool()`.
- **New document sources** — Replace or augment `DATA_FOLDER` reads (e.g. S3, Confluence API) behind the same tool interface.
- **Output formats** — Extend `prompts.py` with additional templates (test cases, traceability matrices).
- **Alternative clients** — Any MCP-capable client (Cursor, Claude Desktop, custom scripts) can connect to `server.py` instead of the bundled agent client.
