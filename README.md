# Query Assistant

A Streamlit chat app that translates natural-language questions into SQL, runs them against a MySQL database, and returns a plain-language answer with optional charts.

## Features

- Natural-language Q&A over your database
- Deterministic chart intent parsing without an extra LLM call
- Chart-aware SQL generation with explicit revenue/date rules
- Safe, read-only SQL guardrails
- Sidebar schema browser
- CI-ready test suite with coverage reporting

## Project Structure

```text
.
|-- main.py
|-- src/query_assistant/artifacts/
|   |-- chat_utils.py
|   |-- config_utils.py
|   |-- db_utils.py
|   |-- llm_utils.py
|   |-- sql_safety.py
|   `-- viz_utils.py
|-- tests/
|-- demo_data/
|-- pyproject.toml
|-- requirements.txt
`-- docker-compose.yml
```

## Requirements

- Python 3.10+
- A running MySQL database
- Ollama, local or remote, with a supported model

## Install

Use Poetry for development and CI parity:

```bash
pip install poetry
poetry install
```

Or use pip for a lightweight local run:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and fill in your values:

```env
OLLAMA_MODEL=qwen3:8b
OLLAMA_BASE_URL=http://localhost:11434
DB_URL=mysql+pymysql://user:password@host:3306/database
SQL_MAX_RETRIES=2
```

If you prefer Streamlit secrets, put the same keys in `.streamlit/secrets.toml`.

## Run

```bash
streamlit run main.py
```

## Test

The GitHub Actions workflow runs:

```bash
poetry run pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

## Usage

1. Ask a question in plain language.
2. Use **Plot results** or mention `plot`, `chart`, `line`, or `bar` to request a chart.
3. Use **Show SQL** under a response to inspect the query.

## Security

This app generates read-only SQL and blocks unsafe statements, but you should still use a read-only DB user in production.
