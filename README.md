# Market Research Agent

AI-powered market research service built with FastAPI + LangGraph.  
It takes a research objective, runs a multi-step agent workflow, and returns a structured summary + full markdown report.

## What It Does

- Accepts research requests via API (`/v1/research/analyze`)
- Runs a 6-step agent pipeline:
  1. Planning
  2. Data collection
  3. Sentiment analysis
  4. Competitive intelligence
  5. Insight generation
  6. Report generation
- Stores report in PostgreSQL
- Optionally uploads report payload to S3
- Supports vector retrieval with FAISS (default) or OpenSearch

## Tech Stack

- FastAPI
- LangGraph / LangChain
- Groq LLM (`langchain-groq`)
- SQLAlchemy + PostgreSQL
- FAISS / OpenSearch
- Boto3 (S3)
- HTTPX + RSS parsing for external signal collection

## Project Structure

```text
app/
  main.py                 # FastAPI app entrypoint + startup lifecycle
  api/routes.py           # /v1/research/analyze endpoint
  schemas.py              # Request/response models
  core/config.py          # Environment settings
  agents/
    graph.py              # LangGraph definition and execution
    state.py              # Shared graph state schema
    nodes.py              # Node business logic
    prompts.py            # Prompt templates
    tools.py              # Agent tools (market/competitor signals)
  services/
    datacollection.py     # RSS/news ingestion and normalization
    vector_store.py       # FAISS/OpenSearch retrieval abstraction
    report_storage.py     # S3 upload
  db/
    session.py            # SQLAlchemy engine/session
    models.py             # ResearchReport model
    repositories.py       # DB write operations

End-to-End Flow
Client calls POST /v1/research/analyze
Route validates ResearchRequest
run_market_research() executes LangGraph nodes in sequence
Nodes pass data via shared ResearchState
Final state returns:
summary
report_markdown
intermediate artifacts
API saves report in PostgreSQL
API uploads JSON report to S3 (if configured)
API returns ResearchResponse
Node Workflow and State Passing
Nodes run in this order:

planner -> data_collection -> sentiment -> competitive -> insights -> report

Shared state fields include:

Inputs: objective, market, region, competitors, data_sources, include_mock_data
Intermediates: research_plan, collected_data, sentiment_analysis, competitive_intel, insights
Outputs: summary, report_markdown
Each node reads current state, returns updated keys, and LangGraph merges them into state for the next node.

Prerequisites
Python 3.10+
PostgreSQL running locally or remotely
Groq API key
(Optional) AWS S3 bucket
(Optional) OpenSearch cluster if using vector_backend=opensearch
Environment Variables
Configure in .env:

env

APP_NAME=Quick Market Research Agent
APP_ENV=dev
APP_HOST=0.0.0.0
APP_PORT=8000

DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/qcom_research

GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile

VECTOR_BACKEND=faiss
OPENSEARCH_URL=http://localhost:9200
OPENSEARCH_INDEX=qcomresearch
OPENSEARCH_USERNAME=
OPENSEARCH_PASSWORD=

AWS_REGION=us-east-1
AWS_S3_REPORT_BUCKET=

NEWS_FEEDS=https://...
Setup and Run
bash

pip install -r requirements.txt
uvicorn app.main:app --reload
API docs:

http://localhost:8000/docs
Health: GET /health
Sample Request
json

{
  "objective": "Understand retention drivers in quick commerce in India",
  "market": "Quick Commerce",
  "region": "India",
  "competitors": ["Blinkit", "Zepto", "Swiggy Instamart"],
  "data_sources": ["news", "customer_feedback"],
  "include_mock_data": true
}
Notes
FAISS backend is in-memory and simple for local development.
OpenSearch backend is available for persistent/vector search scale.
If report generation returns empty text, fallback markdown is used.
