# Financial Assistant

A local LLM-powered application for querying structured financial data through natural language.

The project implements a controlled function-calling architecture that connects a language model to a relational database through predefined business functions, without granting the model direct database access.

## Overview

Financial Assistant provides a conversational interface for retrieving account balances, transaction history, cash flows, portfolio positions and valuations.

The application separates LLM orchestration, business logic and data access to ensure maintainability, testability and controlled execution.

## Architecture

```mermaid
flowchart LR
    A[Streamlit] --> B[LLM Orchestrator]
    B <--> C[Ollama / Qwen3]
    B --> D[Business Tools]
    D --> E[Repository]
    E --> F[(SQLite)]
```

The orchestration layer manages the interaction between the language model and the available business functions. Tool requests are validated before execution, and the retrieved data is returned to the model for response generation.

### Design Principles

- **Separation of concerns:** independent inference, business logic and data access layers.
- **Controlled execution:** explicit tool allowlist and function signature validation.
- **Data isolation:** financial queries scoped to an application-defined client identifier.
- **Local inference:** no external LLM API required.
- **Testability:** isolated unit tests with mocked LLM interactions.
- **Reproducibility:** dependency management and automated quality checks.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Language model | Qwen3 4B |
| Inference engine | Ollama |
| Database | SQLite |
| User interface | Streamlit |
| Dependency management | uv |
| Testing | pytest |
| Linting and formatting | Ruff |
| Static analysis | Mypy |
| CI | GitHub Actions |

## Project Structure

```text
financial-assistant/
├── .github/workflows/
├── data/
├── notebooks/
├── scripts/
├── src/
│   └── financial_assistant/
│       ├── database.py
│       ├── repository.py
│       ├── tools.py
│       ├── sandbox.py
│       └── llm.py
├── tests/
├── app.py
├── pyproject.toml
├── uv.lock
└── README.md
```

| Module | Responsibility |
|---|---|
| `database.py` | Database connection management |
| `repository.py` | Data access and parameterized SQL queries |
| `tools.py` | Financial business functions |
| `llm.py` | Model interaction and tool orchestration |
| `sandbox.py` | Client-scoped database environment |
| `app.py` | Application interface |

## Getting Started

### Prerequisites

- Python 3.11
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/)

### Installation

Install dependencies and download the language model:

```bash
uv sync
ollama pull qwen3:4b
```

Initialize the database if required:

```bash
uv run python scripts/seed_database.py
```

Ensure Ollama is running before starting the application.

### Run

```bash
uv run streamlit run app.py
```

The application is available at `http://localhost:8501`.

## Usage

The orchestration layer can also be used independently of the user interface:

```python
from src.financial_assistant.llm import ask

answer = ask(
    question="Quel est mon solde ?",
    client_id=1,
    model="qwen3:4b",
)

print(answer)
```

### Supported Operations

| Tool | Operation |
|---|---|
| `get_balance` | Account balance |
| `get_transactions` | Transaction history |
| `get_cash_flows` | Cash flow analysis |
| `get_positions` | Portfolio positions |
| `get_portfolio_value` | Portfolio valuation |
| `get_largest_transaction` | Largest transaction |

## Function Calling Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant A as Application
    participant L as LLM
    participant D as Database

    U->>A: Natural language query
    A->>L: Query and tool definitions
    L-->>A: Tool request
    A->>A: Validate tool and arguments
    A->>D: Execute parameterized query
    D-->>A: Structured data
    A->>L: Tool result
    L-->>A: Generated response
    A-->>U: Final answer
```

The orchestration loop supports successive tool calls and enforces a configurable iteration limit.

Financial amounts are stored as integer cents to preserve numerical precision at the database level.

## Security and Limitations

The model operates through an explicit set of authorized functions and cannot execute arbitrary SQL queries through the function-calling interface.

Client identifiers are managed by the application and are not exposed as tool parameters.

The project uses synthetic financial data. It is not intended for production financial services without additional authentication, authorization, argument validation and deterministic monetary response handling.

## Testing and Code Quality

```bash
uv run pytest -v
uv run ruff check .
uv run ruff format --check .
uv run mypy src
```

Unit tests cover data access, business functions, tool execution and LLM orchestration. Model interactions are mocked to ensure deterministic testing without requiring a running inference server.

Continuous integration is managed through GitHub Actions.

## Roadmap

- LLM latency and accuracy benchmarking.
- Streaming response generation.
- Controlled Text-to-SQL implementation.
- Comparative evaluation of function calling and Text-to-SQL approaches.

## Author

AWT
