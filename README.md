# AI Startup Co-Founder

A multi-agent startup planning application built with Python, LangGraph, FastAPI, and LLM integrations. The system evaluates startup ideas across technical feasibility, market strategy, risk, and executive synthesis.

## Overview

This project includes:

- LangGraph workflow orchestration for startup evaluation
- Parallel specialist agents for technical, marketing, and risk analysis
- A chief-of-staff synthesis layer for final recommendations
- FastAPI routes for project and chat APIs
- SQLite-based persistence for projects and evaluation results
- Local workflow execution and API testing support

## Tech stack

- Python 3.10+
- FastAPI
- LangGraph
- LangChain
- OpenAI / Anthropic / Ollama support
- SQLite
- Pydantic

## Project structure

```text
app/
  agents/
    chatbot/
    chief_of_staff/
    marketing/
    technical/
  api/
    routes/
  core/
  graph/
  rag/
  schemas/
  db.py
  llm.py
  llm_router.py
  login.py
  main.py
  __init__.py
run_local.py
requirements.txt
README.md
langgraph_workflow.mmd
chroma_db/
```

## Prerequisites

- Python 3.10+
- pip
- A working LLM provider or local Ollama instance

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
DATABASE_PATH=startup.db
CHECKPOINT_DATABASE_PATH=startup_checkpoints.db
```

Optional Ollama configuration:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
```

## Run locally

### 1) Run the CLI workflow demo

```bash
python run_local.py
```

This starts a sample startup analysis flow and prints the generated output.

### 2) Run the workflow module directly

```bash
python -m app.graph.workflow
```

### 3) Start the API server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Then open:

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000

## API usage

The app exposes endpoints under the FastAPI app, including project and evaluation routes. A typical flow is:

1. Create or load a project
2. Submit startup details
3. Run the workflow
4. Review the generated report and agent outputs

Example payload:

```json
{
  "project_name": "AI Fitness Coach",
  "description": "An AI-powered fitness app for beginners with personalized workout plans and daily guidance.",
  "target_market": "College students and young professionals",
  "budget": "₹5 lakh",
  "timeline": "3 months"
}
```

## Useful maintenance commands

Clear cached prompt data if needed:

```bash
python -c "import sqlite3; c=sqlite3.connect('startup.db'); c.execute('DELETE FROM prompt_cache'); c.commit(); c.close(); print('Prompt cache cleared')"
```

## Notes

- SQLite databases are created automatically when the app starts.
- Environment variables are loaded from `.env` using Python dotenv.
- The workflow uses a fan-out fan-in architecture where multiple agents produce results and the chief-of-staff combines them.

## Future enhancements

Possible next improvements include:

- richer human-in-the-loop review flows
- additional agent roles for finance and legal review
- deployment support with Docker and cloud hosting
