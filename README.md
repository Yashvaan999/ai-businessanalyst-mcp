# AI Requirement (Business) Analyst (MCP)

An AI-powered business analyst that reads requirement documents through the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) and produces structured Agile outputs such as user stories, acceptance criteria, and test cases.

The agent never guesses document contents—it retrieves information exclusively via MCP tools before answering.

## Features

- **Document discovery** — List and read requirement files from a local `data/` folder
- **Keyword search** — Find requirements across all markdown documents
- **Diff comparison** — Compare two requirement versions and surface changes
- **Structured outputs** — Generate epics, user stories, acceptance criteria, edge cases, and non-functional requirements
- **Interactive CLI** — Chat with the analyst in a REPL-style loop

## Architecture

See [docs/architecture.md](docs/architecture.md) for detailed component and sequence diagrams.

```mermaid
flowchart TB
    subgraph Client["Client (client/client.py)"]
        User([User])
        Agent["OpenAI Agent\n(Requirement Analyst)"]
        Runner["Agent Runner"]
    end

    subgraph Transport["MCP Transport (stdio)"]
        MCPClient["MCPServerStdio"]
    end

    subgraph Server["MCP Server (server.py)"]
        FastMCP["FastMCP\nRequirement Analyst Server"]
        Tools["tools.py"]
    end

    subgraph Storage["Local Storage"]
        Data["data/\n*.md requirement docs"]
    end

    subgraph External["External Services"]
        OpenAI["OpenAI API"]
    end

    User -->|"natural language query"| Agent
    Agent --> Runner
    Runner <-->|"LLM calls"| OpenAI
    Agent <-->|"tool calls"| MCPClient
    MCPClient <-->|"JSON-RPC over stdio"| FastMCP
    FastMCP --> Tools
    Tools -->|"read / search / diff"| Data
```

## Project Structure

```
ai-businessanalyst-mcp/
├── client/
│   ├── client.py          # Interactive agent client (main entry point)
│   └── test_openai.py     # Simple OpenAI API connectivity test
├── data/                  # Requirement documents (markdown)
│   ├── requirements_v1.md
│   ├── requirements_v2.md
│   └── meeting_notes.md
├── docs/
│   └── architecture.md      # Detailed architecture documentation
├── prompts.py             # User story output template
├── server.py              # MCP server entry point
├── tools.py               # MCP tool implementations
├── requirements.txt       # Python dependencies
└── .env                   # API keys (not committed)
```

## Prerequisites

- Python 3.12+
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Installation

```bash
# Clone and enter the project
cd ai-businessanalyst-mcp

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install openai openai-agents
```

## Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-your-key-here
```

The client loads this automatically via `python-dotenv`.

## Usage

Run the interactive client from the project root (so `server.py` and `data/` resolve correctly):

```bash
python client/client.py
```

Type your questions at the `You:` prompt. Type `exit` to quit.

### Example Queries

```
List all requirement documents.

Read requirements_v1.md and summarize the user module.

Compare requirements_v1.md and requirements_v2.md. What changed?

Search for "password" across all requirements.

Based on meeting_notes.md, write user stories for Google authentication and forgot password.
```

## MCP Tools

| Tool | Description |
|------|-------------|
| `list_files()` | Returns filenames of all documents in `data/` |
| `read_file(filename)` | Returns the full text of a requirement document |
| `compare_files(file1, file2)` | Returns a unified diff between two documents |
| `search_requirements(keyword)` | Searches all `*.md` files for lines containing the keyword |

## How It Works

1. **Client starts** — `client/client.py` spawns `server.py` as a child process over stdio.
2. **Agent receives a query** — The OpenAI Agents SDK runs the "Requirement Analyst" agent with MCP tools attached.
3. **Tools fetch data** — The agent calls MCP tools; the server reads from `data/` and returns results.
4. **Structured output** — The agent synthesizes tool results into business-quality markdown following the template in `prompts.py`.

## Adding Requirement Documents

Place markdown files in the `data/` directory. The tools automatically pick them up—no server restart configuration is needed beyond restarting the client session.

## Development

Test OpenAI connectivity independently:

```bash
python client/test_openai.py
```

Run the MCP server directly (for debugging with an MCP inspector):

```bash
python server.py
```

## License

MIT (or your chosen license)
