# Campus Support Ticket Triage Report

## Step 1 - 24.04

### Planned System and Goal

The planned system is an AI-supported campus support ticket triage system for university students and support staff. Students will submit requests about login problems, email access, computer labs, classroom technology, network access, and student services. The goal is to reduce unclear and poorly categorized requests by producing structured tickets with category, priority, missing information, suggested fix, and staff summary.

### AI or Agent-Based Approach

The first design uses one intelligent triage agent. The agent receives a student request, checks whether important details are missing, classifies the support area, estimates urgency, and generates a structured result for staff. The LLM is planned as a reasoning and summarization component, while rule-based tools provide consistent validation and priority support.

### Planned Tools

- Groq AI API for ticket analysis and language generation.
- Validation tool for required fields and missing information.
- Category classifier for routing requests.
- Priority calculator for urgency and impact.
- Local knowledge-base lookup for quick fixes.
- Database storage for submitted tickets.

### Preliminary Programming Concepts

The initial concept requires Flask routing, form handling, dataclasses, modular Python packages, JSON data handling, API integration, SQLite persistence, input validation, automated tests, and Git version control.

## Step 2 - 08.05

### Updated System Description

Implementation progress refined the project into a Flask web application with a student submission form and a staff queue. The AI workflow is implemented as a single orchestration class, `CampusTriageAgent`, that calls separate tools and then optionally calls Groq. The system can still work without an API key by using a deterministic fallback result from local tools.

### Refined Programming Concepts Actually Used

- Flask application factory and route handlers.
- Dataclasses for structured ticket input, triage results, validation results, and database records.
- SQLite CRUD functions for creating, listing, retrieving, and updating tickets.
- JSON loading for the support knowledge base.
- Environment-based configuration with `.env`.
- Error handling for invalid input and unavailable Groq API responses.
- Pytest tests for tool, agent, database, and web behavior.

### How These Concepts Are Applied

The form data is converted into a `TicketInput` dataclass. The agent passes this object through validation, classification, priority scoring, and knowledge-base lookup. These tool results are converted into JSON context for Groq. The final result is normalized into a `TriageResult` dataclass and stored in SQLite. Flask templates display the ticket to students and staff.

### Tool Integration

The local tools run first and produce structured evidence. Groq receives the cleaned ticket plus tool context and returns JSON. The agent then reconciles the LLM response with local tool outputs, preventing an invalid category or lower-than-calculated priority from replacing the tool-supported result.

## Step 3 - 15.05

### Testing Process

Testing was performed during implementation with pytest. The tests cover the tool layer, agent workflow, database persistence, web form validation, ticket submission, staff filtering, and status updates. The test environment disables Groq by leaving `GROQ_API_KEY` empty, which verifies that the system remains functional without external API availability.

### Test Scenarios

| Scenario | Expected Result |
| --- | --- |
| Invalid email and very short description | Validation returns errors and the web route returns HTTP 400 |
| Classroom projector request | Classifier selects Classroom Technology |
| Urgent live-class issue | Priority scoring returns High priority |
| Agent without Groq key | Agent returns local fallback triage with tool trace |
| SQLite ticket lifecycle | Ticket can be created, listed, retrieved, and updated |
| Valid student web submission | Ticket detail page is created and shown |
| Staff status update | Ticket status changes to Resolved |

Current local test result:

```text
7 passed
```

### Deployment Preparation

The project includes `requirements.txt`, `.env.example`, startup instructions, and configuration documentation. A user can install dependencies, create a `.env` file, optionally add a Groq API key, and run `py main.py`. The application stores tickets in the configured SQLite database path.

### Data Conversion and Porting

Input from the web form is converted into a normalized `TicketInput` object. Categories and urgency levels are normalized from form values into internal keys. Tool outputs are converted into JSON context for Groq. Groq output is parsed as JSON, checked against allowed categories and priorities, and stored as structured SQLite columns. Missing information is preserved as newline-separated text in the database and displayed as a list in the UI.

## Final Submission - 22.05

### Final System Description and Goal

The final system is a working AI-assisted campus helpdesk web application. It helps students submit clearer support requests and helps staff receive categorized, prioritized, and action-oriented tickets. It supports student-facing intake, AI-assisted triage, ticket storage, staff filtering, and status management.

### Final Programming Concepts and Usage

The project uses modular Python design, Flask routes, Jinja templates, dataclasses, SQLite persistence, JSON parsing, environment configuration, API integration, exception handling, and pytest. These concepts are applied directly to the real workflow from user input to structured staff ticket.

### Final Tools and Their Roles

- `InputValidationTool`: checks required fields and missing information.
- `KeywordClassificationTool`: maps issue text to support categories.
- `PriorityScoringTool`: estimates operational urgency and response target.
- `KnowledgeBaseTool`: retrieves quick fixes and staff actions from JSON data.
- `GroqTriageAnalyzer`: uses Groq for AI-generated summaries and responses when configured.
- SQLite functions: persist and retrieve tickets for the staff dashboard.

### Final Testing Results and Conclusions

The test suite currently passes with 7 tests. The tests show that validation, classification, priority estimation, local fallback triage, database operations, student submission, staff filtering, and status updates work as expected. Remaining future improvements include authentication for staff pages, audit logs, and production database migration.

### Final Deployment Preparation

The repository includes installation instructions, dependency list, environment variable documentation, and startup commands. It can be run locally with `py main.py` and tested with `py -m pytest`. Groq can be enabled by adding `GROQ_API_KEY` to `.env`; otherwise, the deterministic fallback remains available.

### Proposed Deployment Strategy

The most suitable deployment strategy is a staged internal web-service release. First, run locally and pass tests. Second, run a demo deployment with sample tickets. Third, pilot with a small helpdesk group. Finally, deploy internally behind a production WSGI server with protected staff access, managed secrets, backups, and monitoring.
