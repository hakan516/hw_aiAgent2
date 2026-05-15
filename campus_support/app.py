from __future__ import annotations

from flask import Flask, abort, redirect, render_template, request, url_for

from .agent import CampusTriageAgent
from .config import load_settings
from .database import create_ticket, get_ticket, init_db, list_tickets, update_ticket_status
from .models import CATEGORIES, URGENCY_LEVELS, TicketInput


def create_app(testing: bool = False) -> Flask:
    settings = load_settings(testing=testing)

    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=settings.secret_key,
        DATABASE_PATH=settings.database_path,
        GROQ_API_KEY=settings.groq_api_key,
        GROQ_MODEL=settings.groq_model,
        TESTING=testing,
    )
    init_db(settings.database_path)
    app.extensions["triage_agent"] = CampusTriageAgent(
        groq_api_key=settings.groq_api_key,
        groq_model=settings.groq_model,
    )

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            categories=CATEGORIES,
            urgencies=URGENCY_LEVELS,
            values={},
            errors=[],
        )

    @app.post("/tickets")
    def submit_ticket():
        ticket_input = TicketInput.from_mapping(request.form)
        agent: CampusTriageAgent = app.extensions["triage_agent"]
        validation = agent.validate(ticket_input)
        if not validation.is_valid:
            return (
                render_template(
                    "index.html",
                    categories=CATEGORIES,
                    urgencies=URGENCY_LEVELS,
                    values=request.form,
                    errors=validation.errors,
                ),
                400,
            )

        triage = agent.triage(ticket_input)
        ticket_id = create_ticket(app.config["DATABASE_PATH"], ticket_input, triage)
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    @app.get("/tickets/<int:ticket_id>")
    def ticket_detail(ticket_id: int):
        ticket = get_ticket(app.config["DATABASE_PATH"], ticket_id)
        if not ticket:
            abort(404)
        return render_template("ticket_detail.html", ticket=ticket)

    @app.get("/staff")
    def staff_dashboard():
        filters = {
            "status": request.args.get("status", "").strip(),
            "category": request.args.get("category", "").strip(),
            "priority": request.args.get("priority", "").strip(),
            "q": request.args.get("q", "").strip(),
        }
        tickets = list_tickets(app.config["DATABASE_PATH"], filters)
        return render_template(
            "staff_dashboard.html",
            tickets=tickets,
            filters=filters,
            categories=CATEGORIES,
            priorities=("Low", "Normal", "High", "Critical"),
            statuses=("new", "in_progress", "waiting_for_student", "resolved", "closed"),
        )

    @app.post("/staff/tickets/<int:ticket_id>/status")
    def change_status(ticket_id: int):
        status = request.form.get("status", "").strip()
        if status not in {"new", "in_progress", "waiting_for_student", "resolved", "closed"}:
            abort(400)
        if not update_ticket_status(app.config["DATABASE_PATH"], ticket_id, status):
            abort(404)
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    return app
