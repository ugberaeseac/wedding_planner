# Wedding Planner AI

A Python multi-agent wedding planning assistant built with **LangChain,
LangGraph, Google Gemini, and MCP**.

A root agent coordinates specialist agents for flight search, venue
discovery, catering, and playlist generation. It maintains wedding
details in a custom state, proposes a budget breakdown, and consolidates
specialist results.

## Technology stack

-   **Language:** Python
-   **Agent framework:** LangChain
-   **Orchestration and state:** LangGraph
-   **Language model:** Google Gemini
-   **MCP integration:** LangChain MCP Adapters
-   **Web search:** Tavily
-   **Database:** SQLite
-   **Environment and dependency management:** uv
-   **Configuration:** python-dotenv

## Architecture

The root agent does not expose every specialist as a separate top-level
graph. It calls tools that invoke the specialist agents and return their
results.

``` mermaid
flowchart TD
    U[User] --> R[Root / Supervisor Agent]

    R --> T1[search_flights tool]
    R --> T2[search_venues tool]
    R --> T3[search_venue_caterers tool]
    R --> T4[search_playlists tool]

    T1 --> A1[Travel Agent]
    T2 --> A2[Venue Agent]
    T3 --> A3[Chef Agent]
    T4 --> A4[Playlist Agent]

    A1 --> K[Kiwi MCP Server]
    A2 --> W[Web Search]
    A3 --> TV[Tavily]
    A4 --> DB[(SQLite Database)]

    T5[update_state tool] <--> R
    T6[allocate_budget tool] <--> R
    R <--> S[(WeddingState)]

    T1 --> R
    T2 --> R
    T3 --> R
    T4 --> R
```

### Components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Root agent                          Collects requirements, coordinates
                                      specialists, manages the overall
                                      plan and produces the final
                                      summary.

  Travel agent                        Searches for flight options using
                                      the Kiwi MCP server.

  Venue agent                         Searches for venues using the
                                      wedding location and guest count.

  Chef agent                          Searches for caterers and supports
                                      menu and food-quantity planning.

  Playlist agent                      Queries the SQLite music database
                                      and calculates playlist duration
                                      and cost.

  `WeddingState`                      Stores wedding details,
                                      preferences, recommendations, and
                                      budget information.

  `update_state`                      Updates the root agent's wedding
                                      state with new information.

  `allocate_budget`                   Validates a proposed allocation
                                      against the total wedding budget.
  -----------------------------------------------------------------------

## Repository structure

The project uses a `src` layout. The following is the expected
high-level structure; check the repository for the exact filenames.

``` text
wedding-planner/
├── src/
│   └── wedding_planner/
│       ├── agent.py
│       ├── state.py
│       ├── prompt.py
│       ├── sub_agents/
│       │   ├── travel_agent.py
│       │   ├── venue_agent.py
│       │   ├── chef_agent.py
│       │   └── playlist_agent.py
│       ├── tools/
│       │   ├── root_agent_tools.py
│       │   └── chef_agent_tools.py
│       └── mcp_servers/
│           └── travel_mcp.py
├── langgraph.json
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Requirements

-   Python 3.12
-   [uv](https://docs.astral.sh/uv/)
-   Google AI Studio API key for Gemini
-   Tavily API key
-   LangSmith account and API key to use LangSmith Studio

The Kiwi MCP server is accessed remotely; no local Kiwi server
installation is required.

## 1. Clone and install

``` bash
git clone https://github.com/ugberaeseac/wedding_planner.git
cd wedding-planner

uv sync
```

If the LangGraph CLI is not already listed as a project dependency,
install it:

``` bash
uv add "langgraph-cli[inmem]"
```

## 2. Configure environment variables

Copy the example file and edit it:

``` bash
cp .env.example .env
```

Set the keys used by this project:

``` dotenv
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key

LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_AGENT_ID=wedding-planner
LANGSMITH_AGENT_ENVIRONMENT=local
LANGSMITH_TRACING=true
```

Notes:

-   `GOOGLE_API_KEY` is used by the Google Gemini chat model.
-   `TAVILY_API_KEY` is used by the catering/web-search tool.
-   `LANGSMITH_API_KEY` is required to connect the local development
    server to LangSmith Studio.
-   `LANGSMITH_AGENT_ID`, `LANGSMITH_AGENT_ENVIRONMENT`, and
    `LANGSMITH_TRACING` configure LangSmith agent addressing and
    tracing.
-   `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` are present in the wider
    example environment template but are not required by this project's
    Gemini-based execution path unless you enable code that uses those
    providers.
-   Do not commit `.env` or real API keys.

## 3. Run from the terminal

The project defines this console script in `pyproject.toml`:

``` toml
[project.scripts]
wedding_planner = "wedding_planner.agent:main"
```

Run it with:

``` bash
uv run wedding_planner
```

You can also run the module directly:

``` bash
uv run python -m wedding_planner.agent
```

This runs the application's `main()` function. It is useful for testing
the agent from the terminal.

## 4. Run in LangSmith Studio

LangSmith Studio is the visual interface for running and debugging an
agent served by the local LangGraph development server.

### 4.1 Expose the root agent as a graph

The LangGraph CLI needs an importable graph object (or a supported graph
factory) in your code. For example, the module referenced by
`langgraph.json` must expose the compiled root agent.

Your current `agent.py` should therefore expose the root agent in a way
the CLI can import. Do not point `langgraph.json` at `main()`; `main()`
is the terminal runner, not the graph.

### 4.2 Configure `langgraph.json`

Create `langgraph.json` in the repository root. If your `agent.py`
exposes a module-level object named `root_agent`, use:

``` json
{
  "dependencies": ["."],
  "graphs": {
    "wedding-planner": "./src/wedding_planner/agent.py:root_agent"
  },
  "env": ".env"
}
```

The graph key (`wedding-planner`) is the assistant ID used by Studio.
The path after the colon must match the actual exported object name in
`agent.py`.

### 4.3 Start the local Agent Server

From the repository root:

``` bash
uv run langgraph dev
```

The development server starts locally and prints the Studio URL. Open
the URL shown in the terminal. The default local API address is:

``` text
http://127.0.0.1:2024
```

If your browser or network cannot connect to localhost, try:

``` bash
uv run langgraph dev --tunnel
```

### 4.4 Use Studio

In Studio:

1.  Open the local server connection shown by the CLI.
2.  Select the `wedding-planner` assistant.
3.  Start a new thread.
4.  Send a wedding-planning request.
5.  Inspect messages, tool calls, state changes, and specialist results
    in the execution trace.

Example request:

> We are Mr and Mrs Tobi. We live in Lagos and want a wedding on
> December 27, 2026, in Abuja for 200 guests. We prefer pop music and
> Nigerian and continental dishes. Our total wedding budget is ₦10
> million.

**Studio note:** The graph entrypoint must be importable by the
LangGraph CLI. If the current terminal runner constructs the root agent
inside `async def graph()` and only exposes it after calling that
function, adjust the module to expose the graph in the form expected by
`langgraph.json`. Keep the terminal `main()` entrypoint separate from
the graph export.

## Budget behaviour

The user's budget is the **total wedding budget**, not the budget for an
individual specialist.

The root agent proposes allocations for relevant categories, such as
venue, catering, drinks, decoration, photography, entertainment, attire,
logistics, and contingency. The `allocate_budget` tool validates the
proposed allocation. The root agent then stores valid budget information
in `WeddingState`, delegates the relevant category allocations, and
compares specialist estimates with the initial targets.

An allocation is a planning target, not a confirmed vendor quotation.
Costs that have not been researched should be reported as unknown or
unestimated, not treated as zero.

## Limitations

-   The application provides recommendations; it does not book flights,
    venues, or vendors.
-   External search results and prices must be verified with the
    provider.
-   The accuracy of budget estimates depends on the information returned
    by the specialists.
-   `InMemorySaver` is in-memory checkpointing for the direct
    application workflow; it is not durable storage across process
    restarts.

## Development

Run the test suite, if present, with:

``` bash
uv run pytest
```

Format and lint commands depend on the tools configured in
`pyproject.toml`.

## References

-   [LangChain
    documentation](https://docs.langchain.com/oss/python/langchain/overview)
-   [LangGraph
    documentation](https://docs.langchain.com/oss/python/langgraph/overview)
-   [LangSmith Studio: local
    setup](https://docs.langchain.com/oss/python/langchain/studio)
-   [LangGraph CLI](https://docs.langchain.com/langsmith/cli)
-   [uv documentation](https://docs.astral.sh/uv/)
