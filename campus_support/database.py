from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from campus_support.models import TicketInput, TicketRecord, TriageResult, utc_now_iso


SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    email TEXT NOT NULL,
    department TEXT NOT NULL,
    reported_category TEXT NOT NULL,
    location TEXT NOT NULL,
    description TEXT NOT NULL,
    urgency TEXT NOT NULL,
    category TEXT NOT NULL,
    priority TEXT NOT NULL,
    missing_information TEXT NOT NULL,
    suggested_fix TEXT NOT NULL,
    staff_summary TEXT NOT NULL,
    student_response TEXT NOT NULL,
    confidence REAL NOT NULL,
    ai_source TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def init_db(database_path: str) -> None:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(database_path) as connection:
        connection.executescript(SCHEMA)


def create_ticket(database_path: str, ticket: TicketInput, triage: TriageResult) -> int:
    now = utc_now_iso()
    triage_record = triage.to_record()
    with _connect(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO tickets (
                student_name, email, department, reported_category, location, description, urgency,
                category, priority, missing_information, suggested_fix, staff_summary,
                student_response, confidence, ai_source, status, created_at, updated_at
            )
            VALUES (
                :student_name, :email, :department, :reported_category, :location, :description,
                :urgency, :category, :priority, :missing_information, :suggested_fix,
                :staff_summary, :student_response, :confidence, :ai_source, 'new',
                :created_at, :updated_at
            )
            """,
            {
                "student_name": ticket.student_name,
                "email": ticket.email,
                "department": ticket.department,
                "reported_category": ticket.reported_category,
                "location": ticket.location,
                "description": ticket.description,
                "urgency": ticket.urgency,
                "created_at": now,
                "updated_at": now,
                **triage_record,
            },
        )
        return int(cursor.lastrowid)


def get_ticket(database_path: str, ticket_id: int) -> TicketRecord | None:
    with _connect(database_path) as connection:
        row = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_ticket(row) if row else None


def list_tickets(database_path: str, filters: dict[str, str] | None = None) -> list[TicketRecord]:
    filters = filters or {}
    clauses: list[str] = []
    params: list[Any] = []

    if filters.get("status"):
        clauses.append("status = ?")
        params.append(filters["status"])
    if filters.get("category"):
        clauses.append("category = ?")
        params.append(filters["category"])
    if filters.get("priority"):
        clauses.append("priority = ?")
        params.append(filters["priority"])
    if filters.get("q"):
        clauses.append(
            "(student_name LIKE ? OR email LIKE ? OR department LIKE ? OR description LIKE ? OR staff_summary LIKE ?)"
        )
        query = f"%{filters['q']}%"
        params.extend([query, query, query, query, query])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with _connect(database_path) as connection:
        rows = connection.execute(
            f"SELECT * FROM tickets {where} ORDER BY created_at DESC, id DESC",
            params,
        ).fetchall()
    return [_row_to_ticket(row) for row in rows]


def update_ticket_status(database_path: str, ticket_id: int, status: str) -> bool:
    with _connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
            (status, utc_now_iso(), ticket_id),
        )
        return cursor.rowcount > 0


def _connect(database_path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def _row_to_ticket(row: sqlite3.Row) -> TicketRecord:
    return TicketRecord(**dict(row))
