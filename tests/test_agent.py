from campus_support.agent import CampusTriageAgent
from campus_support.models import TicketInput


def test_agent_uses_local_fallback_without_groq_key():
    ticket = TicketInput.from_mapping(
        {
            "student_name": "Deniz Kaya",
            "email": "deniz@example.edu",
            "department": "Business",
            "reported_category": "email",
            "location": "Library",
            "description": "Outlook email stopped syncing today on my Windows laptop before a deadline.",
            "urgency": "high",
        }
    )

    result = CampusTriageAgent(groq_api_key=None).triage(ticket)

    assert result.ai_source == "local_fallback"
    assert result.category == "Email and Collaboration"
    assert result.priority in {"High", "Critical"}
    assert "Outlook" in result.suggested_fix or "webmail" in result.suggested_fix
    assert {tool.name for tool in result.tool_trace} >= {
        "input_validation",
        "keyword_classifier",
        "knowledge_base_lookup",
        "priority_scoring",
    }
