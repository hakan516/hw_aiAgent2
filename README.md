# Campus Support Ticket Triage

Campus Support Ticket Triage is a Flask-based helpdesk system for university students and campus support staff. Students submit support requests through a web form, and an AI-assisted triage agent classifies the request, estimates priority, detects missing information, suggests a quick fix, and creates a structured ticket for staff.

The system uses Groq for LLM-based analysis when `GROQ_API_KEY` is configured. It also includes deterministic local tools so the application remains testable and useful without an API key.

## Main Features

- Student support form for login, email, computer lab, classroom technology, network, student services, and general support requests.
- Agent workflow that combines validation, keyword classification, knowledge-base lookup, priority scoring, and Groq analysis.
- SQLite ticket storage with status tracking.
- Staff dashboard with filters by status, category, priority, and search text.
- Pytest test suite for tools, agent behavior, database operations, validation, and web routes.

## Project Structure

```text
campus_support/
  app.py                  Flask routes and app factory
  agent.py                Agent workflow orchestration
  llm.py                  Groq API adapter
  database.py             SQLite persistence
  models.py               Shared dataclasses and constants
  data/knowledge_base.json
  tools/                  Validation, classification, priority, and KB tools
  templates/              Student and staff HTML pages
  static/styles.css       Application styling
tests/                    Pytest coverage
docs/report.md            Development journal and final report
main.py                   Local startup entry point
```

## External Tools Used During Execution

- Groq API: optional LLM analysis for more natural ticket summaries and student responses.
- SQLite: persistent ticket storage and staff queue retrieval.
- Local knowledge base: JSON support checklist used to suggest quick fixes and staff actions.
- Rule-based tools: validation, classification, and priority scoring modules used by the agent before and after the LLM call.

The default Groq model is `llama-3.1-8b-instant`, which is listed in the current Groq model documentation: https://console.groq.com/docs/models

## Setup

Use Python 3.11 or newer.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

```text
SECRET_KEY=change-this-for-production
DATABASE_PATH=instance/campus_support.sqlite3
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

`GROQ_API_KEY` may be left empty for local testing. In that case, the app uses deterministic local triage instead of the Groq API.

## Run the App

```powershell
py main.py
```

Open:

- Student form: http://127.0.0.1:5000/
- Staff dashboard: http://127.0.0.1:5000/staff

Optional runtime settings:

```powershell
$env:HOST="127.0.0.1"
$env:PORT="5000"
$env:FLASK_DEBUG="1"
py main.py
```

For a production-style local run:

```powershell
waitress-serve --host=127.0.0.1 --port=8000 wsgi:app
```

## Run Tests

```powershell
py -m pytest
```

Current local result:

```text
7 passed
```

## Data Flow and Conversion

1. The student form sends text fields to the Flask route.
2. `TicketInput.from_mapping()` trims and normalizes form data, including category and urgency aliases.
3. `InputValidationTool` separates hard validation errors from missing-but-triageable information.
4. `KeywordClassificationTool`, `PriorityScoringTool`, and `KnowledgeBaseTool` convert free text into structured evidence.
5. `GroqTriageAnalyzer` receives the cleaned ticket and tool context as JSON and returns a JSON object when an API key is available.
6. `CampusTriageAgent` reconciles the LLM result with local tool outputs so priority, category, and missing-information fields remain consistent.
7. `database.py` stores the structured result in SQLite for staff review.

## Deployment Preparation

This project is prepared as a local web application or small internal web service. For controlled deployment:

- Install dependencies from `requirements.txt`.
- Configure secrets and database location through environment variables.
- Run tests before release.
- Start the Flask app behind a production WSGI server for shared use.
- Keep `GROQ_API_KEY` outside Git and rotate it if exposed.
- Back up the SQLite database or replace it with PostgreSQL if multiple support staff will use the system concurrently.

Optional container run:

```powershell
docker build -t campus-support-triage .
docker run --env-file .env -p 8000:8000 campus-support-triage
```

## Environment Variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | Recommended | Flask session/signing secret |
| `DATABASE_PATH` | Optional | SQLite database path |
| `GROQ_API_KEY` | Optional | Enables Groq LLM triage |
| `GROQ_MODEL` | Optional | Groq chat model ID |

## Deployment Strategy

A suitable strategy is a staged internal release:

1. Local developer run with pytest.
2. Demo release with a test Groq key and sample tickets.
3. Pilot release for a small support team.
4. Production internal deployment with a production WSGI server, protected staff access, database backups, and monitoring.
