# AI Deployment Readiness

**Northline AI Investment & Deployment Assistant**

A local, independently developed AI application prototype for evaluating business investments, retrieving organizational policy guidance, and assessing preliminary approval requirements. The project explores how deterministic software and generative AI can work together to support reliable, economically justified enterprise deployments.

The prototype uses fictional training information only. It is not connected to employer systems, and it is not intended for production use or actual investment authorization.

## Application capabilities

- Evaluate investment assumptions and calculate annual labor hours recovered, gross and net economic value, first-year net benefit, and payback period.
- Retrieve relevant fictional policy excerpts using permission-aware hybrid search and generate policy guidance with the OpenAI Responses API.
- Assess preliminary approval requirements through a deterministic, noninteractive rule.
- Save financial business cases to SQLite and retrieve records subject to authenticated ownership.
- Submit and retrieve investment evaluations through a Streamlit browser interface or FastAPI's interactive Swagger documentation.

Separate learning demonstrations explore model tool calling, sequential and multi-investment workflows, interactive human approval, and retrieval evaluation. These demonstrations are not all integrated into the web portal.

## Application demonstration

The following screenshots demonstrate a live investment
evaluation using fictional business data.

### Investment request

![Investment request interface](docs/screenshots/investment-input.png)

### Financial evaluation and AI policy guidance

![Financial results and policy guidance](docs/screenshots/financial-results-policy-guidance.png)

### Saved business case retrieval

![Saved business case](docs/screenshots/records-retrieval.png)

## System architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit web portal]
    UI --> API[FastAPI]
    API --> AUTH[API key authentication]
    AUTH --> S[Investment service]
    S --> F[Financial tool executor and validation]
    F --> E[Deterministic financial engine]
    S --> A[Preliminary approval assessment]
    S --> R[Policy assistant]
    R --> P[Role-based document filtering]
    D[Fictional policy documents] --> P
    P --> H[Hybrid retrieval and embedding cache]
    H --> M[OpenAI Responses API]
    S --> DB[(SQLite business cases)]
    AUTH --> O[Owner-scoped record retrieval]
    O --> DB
```

The investment service coordinates a sequential workflow: calculate financial results, assess approval requirements, request policy guidance using the authenticated role, save the financial record using the authenticated identity, and return a consolidated response.

### Technology stack

| Component | Technology |
|---|---|
| Frontend | Streamlit, Requests |
| API | FastAPI, Uvicorn |
| Application logic | Python, Pydantic |
| Model integration | OpenAI Python SDK, Responses API |
| Retrieval | Embeddings, keyword and semantic search, local embedding cache |
| Persistence | SQLite |
| Testing | pytest, FastAPI TestClient |
| Development | Ubuntu, VS Code, Git, GitHub |

### Architecture decisions

| Decision | Rationale |
|---|---|
| Deterministic financial engine | Mathematical formulas can be independently reproduced and tested without model inference. |
| RAG for policy guidance | Ground language-model answers in accessible reference material rather than relying on general knowledge alone. |
| Service layer | Separate HTTP handling from application workflow and reusable business logic. |
| Server-derived identity | Pass authenticated roles and ownership identifiers to downstream services rather than trusting user-supplied permissions. |
| Preliminary approval rule | Keep an explicit decision boundary separate from generated policy guidance. |
| Separate frontend and backend | Allow the interface to evolve independently of the backend API. |

## Security and governance

Implemented prototype controls include local API-key authentication, role-based filtering before policy retrieval, owner-scoped financial record access, validated financial inputs, and a preliminary approval assessment. A separate interactive demonstration explores human approval gates.

The web workflow does not grant actual investment approval. Its hardcoded training threshold is not a complete policy enforcement engine. The policy assistant can produce incorrect interpretations; source references require verification. Saved records contain financial results, not a complete policy or approval audit history.

Local credentials, SQLite files, Python caches, the virtual environment, and the embedding cache are excluded from version control by `.gitignore`. Use fictional information and keep both application servers bound to loopback. An external model API processes approved training prompts and retrieved excerpts.

## Testing and evaluation

Last verified local test run: **38 passing tests** (December 20, 2026).

```bash
python -m pytest -q
```

Tests cover financial calculations, financial tool validation, agent runtime behavior, approval workflow, authentication, authorization, record ownership, and integrated API behavior. The integration test simulates the policy assistant to avoid live model calls. The actual browser workflow was also manually exercised against the live model, including successful evaluation and retrieval, unauthorized record retrieval (404), and unauthenticated access (401).

Retrieval exercises included a small fictional evaluation set with Hit Rate@3 of 4/4. This is limited training evidence, not a statistically representative accuracy benchmark or production security certification.

## Example investment evaluation

| Input | Illustrative value |
|---|---:|
| Monthly labor hours | 80 |
| Fully burdened hourly rate | $125 |
| Automation assumption | 60% |
| Implementation cost | $25,000 |
| Annual maintenance | $3,000 |

| Result | Value |
|---|---:|
| Annual hours recovered | 576 |
| Annual gross productivity value | $72,000 |
| Annual net economic value | $69,000 |
| First-year net benefit | $44,000 |
| Simple payback | 4.35 months |
| Preliminary approval status | Pending approval |

These are modeled economic benefits, not guaranteed cash savings. Realized financial value depends on adoption, successful completion, the ability to redeploy labor capacity, and other operating costs.

## Deployment economics and readiness

The standalone `src/deployment_economics.py` exercise explores token consumption, adoption, successful completion, productivity realization, recurring costs, ROI, payback, and concurrency. Illustrative pricing and capacity assumptions are not current provider pricing or measured load-test results.

Deployment judgment: suitable for a controlled local demonstration with fictional data. An actual-data pilot requires additional verified security, reliability, governance, monitoring, and customer authorization. Full production deployment is not recommended in its current state.

## Run locally

Prerequisites: Python 3.12 (the development environment used), access to an OpenAI API project with an appropriate model available, and a local terminal. Commands below assume Linux/macOS shell syntax and are run from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Configure local environment variables without committing their values. For example, use a local `.env` file with an actual OpenAI project key and two distinct, locally generated application keys:

```dotenv
OPENAI_API_KEY=replace_with_your_openai_project_key
NORTHLINE_PM_KEY=replace_with_a_distinct_local_pm_key
NORTHLINE_ENGINEER_KEY=replace_with_a_distinct_local_engineer_key
```

The RAG assistant loads environment variables with `python-dotenv`. Keep `.env` private; do not paste credentials into source code, screenshots, or public issues. Model identifiers used in the training examples may need to be adjusted for the API project's available models.

Start the backend in one terminal:

```bash
source .venv/bin/activate
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```bash
source .venv/bin/activate
python -m streamlit run src/web_portal.py --server.address 127.0.0.1
```

Open the portal at `http://127.0.0.1:8501` or Swagger at `http://127.0.0.1:8000/docs`. Authenticate using the local application key, not the OpenAI API key. Evaluate an investment with fictional inputs and retrieve the saved record by ID. The evaluation workflow initializes the local database as needed.

### API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Basic health check |
| POST | `/calculate` | Calculate financial results |
| POST | `/evaluate-investment` | Integrated evaluation and financial record creation |
| GET | `/business-cases/{business_case_id}` | Retrieve an owned financial record |

### Repository layout

```text
README.md
requirements.txt
documents/
  ai_investment_policy.txt
src/
  web_portal.py
  api.py
  investment_service.py
  authentication.py
  authorization.py
  financial_engine.py
  financial_tool_executor.py
  financial_validation.py
  approval_gate.py
  rag_assistant.py
  permission_retrieval.py
  hybrid_search.py
  embedding_cache.py
  database.py
  deployment_economics.py
  ... additional learning demonstrations ...
tests/
  ... automated tests ...
```

## Limitations and development roadmap

- Replace temporary API keys with enterprise identity and appropriate session management.
- Strengthen document and record access controls, data isolation, secrets management, and audit logging.
- Implement verified policy-driven approvals, durable approval records, and independent human authorization.
- Add systematic model evaluations, adversarial security testing, failure handling, monitoring, and load testing.
- Improve dependency locking, deployment automation, managed persistence, and recovery procedures.
- Integrate agent capabilities only where they improve measurable business outcomes and can be governed safely.

The current scope intentionally demonstrates foundational technical fluency and deployment judgment rather than production-scale engineering.