# LLM Data Ops Agent

> Open-source CLI + Python package that uses LLM APIs to auto-generate **dbt tests**, column-level **documentation**, and **schema drift** alerts for Delta Lake, BigQuery, and PostgreSQL tables.

Built to be **provider-agnostic** — works with Gemini (free tier), Claude, or OpenAI via a single `LLM_PROVIDER` env var.

---

## What it does

Point it at a database table. It returns:

1. **Suggested dbt tests** — `unique`, `not_null`, `accepted_values`, and custom column-level tests inferred from the data
2. **Column-level documentation** — plain-English descriptions of each column
3. **Schema drift alerts** — detects added/removed/type-changed columns vs an expected schema, ready to post as PR comments

Ships as:

- A **CLI** (`llm-dataops`) for ad-hoc runs
- A **Python package** (importable in any pipeline)
- A **GitHub Action** that runs on PR diffs and posts review comments *(Phase 2)*
- A **React review UI** for approving suggestions before commit *(Phase 3)*

---

## Why this exists

Data quality is implicit in most data pipelines but rarely explicit. Engineers know they *should* write dbt tests and column docs, but the cost-to-value ratio is bad — so they skip it. This tool flips that: the LLM drafts everything, the engineer just reviews and approves. Cuts data quality from "I'll get to it" to "I just merged the PR."

---

## Quick start

```bash
# Install
pip install llm-data-ops-agent

# Set provider (Gemini is free tier, no credit card)
export LLM_PROVIDER=gemini
export GEMINI_API_KEY=your_key_here

# Run against a DuckDB table (zero-setup demo)
llm-dataops generate-tests \
    --connector duckdb \
    --database ./sample.duckdb \
    --table users

# Output: suggested dbt tests as YAML
```

Output:

```yaml
version: 2
models:
  - name: users
    columns:
      - name: id
        description: "Unique primary key for each user record."
        tests:
          - unique
          - not_null
      - name: email
        description: "User's email address in lowercase format."
        tests:
          - not_null
          - dbt_utils.not_empty_string
      - name: status
        description: "Current account status."
        tests:
          - accepted_values:
              values: ['active', 'inactive', 'pending']
```

---

## Architecture

```mermaid
flowchart LR
    DB[(Database<br/>DuckDB / Postgres / BigQuery / Delta)] --> C[Connector<br/>schema + sample rows]
    C --> G[Generator<br/>dbt_tests / column_docs / schema_drift]
    G --> L[LLM Client<br/>Gemini / Claude / OpenAI]
    L --> G
    G --> O[Pydantic-validated output<br/>YAML / JSON / Markdown]
    O --> CLI[CLI stdout]
    O --> GHA[GitHub Action<br/>PR comment]
    O --> UI[React Review UI]
```

---

## Tech stack

| Layer | Tech |
|---|---|
| Language | Python 3.11+ |
| LLM clients | Gemini API (free tier), Claude API, OpenAI API |
| Data validation | Pydantic v2 |
| CLI | Click |
| Connectors | DuckDB, PostgreSQL, BigQuery, Delta Lake |
| Backend (review UI) | Flask |
| Frontend (review UI) | React 18 + Vite |
| Testing | pytest |
| CI/CD | GitHub Actions |
| Packaging | hatch, published to PyPI |

---

## Repository structure

```
.
├── src/llm_data_ops/
│   ├── cli.py                  # Click CLI entry point
│   ├── models.py               # Pydantic models for suggestions
│   ├── llm/                    # Provider-agnostic LLM client
│   │   ├── base.py
│   │   ├── gemini.py           # Phase 1: real impl
│   │   ├── claude.py           # Phase 2: stub
│   │   ├── openai.py           # Phase 2: stub
│   │   └── factory.py          # Provider selection via env var
│   ├── generators/             # LLM-powered generators
│   │   ├── dbt_tests.py        # Phase 1: real
│   │   ├── column_docs.py      # Phase 2: stub
│   │   └── schema_drift.py     # Phase 2: stub
│   └── connectors/             # Data source connectors
│       ├── duckdb.py           # Phase 1: real (zero-setup)
│       ├── postgres.py         # Phase 2: stub
│       └── bigquery.py         # Phase 2: stub
├── tests/                      # pytest suite
├── .github/workflows/ci.yml    # CI: lint + test
├── pyproject.toml
└── README.md
```

---

## Provider-agnostic LLM client

Set the provider via env var:

```bash
# Free tier (recommended for development)
export LLM_PROVIDER=gemini
export GEMINI_API_KEY=...

# OR
export LLM_PROVIDER=claude
export ANTHROPIC_API_KEY=...

# OR
export LLM_PROVIDER=openai
export OPENAI_API_KEY=...
```

The library code never references a specific provider — switching is one env var.

---

## Roadmap

- [x] **Phase 1 — Package + CLI:** dbt tests generator working against DuckDB, Gemini provider, CLI demo, README, tests
- [ ] **Phase 2 — GitHub Action:** GHA wrapper that runs on PR diffs, posts suggested tests/docs as review comments; demoed on a real dbt project
- [ ] **Phase 3 — Review UI:** React app for approving suggestions before commit, PostgreSQL + BigQuery connectors, published to PyPI

---

## License

MIT — see [LICENSE](LICENSE).
