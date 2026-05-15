from campus_support.agent import CampusTriageAgent
from campus_support.database import create_ticket, get_ticket, init_db, list_tickets, update_ticket_status
from campus_support.models import TicketInput


def _sample_ticket() -> TicketInput:
    return TicketInput.from_mapping(
        {
            "student_name": "Selin Arslan",
            "email": "selin@example.edu",
            "department": "Architecture",
            "reported_category": "computer_lab",
            "location": "Design Lab 3, workstation 14",
            "description": "The lab computer has not opened the CAD software since this morning on Windows.",
            "urgency": "normal",
        }
    )


def test_create_list_get_and_update_ticket(tmp_path):
    database_path = str(tmp_path / "tickets.sqlite3")
    init_db(database_path)
    ticket = _sample_ticket()
    triage = CampusTriageAgent(groq_api_key=None).triage(ticket)

    ticket_id = create_ticket(database_path, ticket, triage)
    stored = get_ticket(database_path, ticket_id)
    tickets = list_tickets(database_path, {"priority": stored.priority})
    updated = update_ticket_status(database_path, ticket_id, "in_progress")
    refreshed = get_ticket(database_path, ticket_id)

    assert stored is not None
    assert stored.student_name == "Selin Arslan"
    assert stored.category == "Computer Lab and Devices"
    assert tickets and tickets[0].id == ticket_id
    assert updated
    assert refreshed.status == "in_progress"
