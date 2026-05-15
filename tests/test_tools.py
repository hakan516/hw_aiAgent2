from campus_support.models import TicketInput
from campus_support.tools.classifier import KeywordClassificationTool
from campus_support.tools.priority import PriorityScoringTool
from campus_support.tools.validation import InputValidationTool


def test_validation_rejects_bad_email_and_short_description():
    ticket = TicketInput.from_mapping(
        {
            "student_name": "Aylin",
            "email": "not-an-email",
            "department": "Computer Science",
            "reported_category": "login_access",
            "description": "Help",
            "urgency": "normal",
        }
    )

    result = InputValidationTool().run(ticket)

    assert not result.is_valid
    assert "Email address must be valid." in result.errors
    assert "Problem description must contain at least 20 characters." in result.errors


def test_classifier_detects_classroom_technology_issue():
    ticket = TicketInput.from_mapping(
        {
            "student_name": "Mira",
            "email": "mira@example.edu",
            "department": "Engineering",
            "reported_category": "other",
            "location": "Building B, room 204",
            "description": "The projector screen in the classroom stopped working today before lecture.",
            "urgency": "high",
        }
    )

    result = KeywordClassificationTool().run(ticket)

    assert result.output["category_key"] == "classroom_tech"
    assert "projector" in result.output["matched_keywords"]


def test_priority_scoring_marks_urgent_live_class_as_high():
    ticket = TicketInput.from_mapping(
        {
            "student_name": "Mira",
            "email": "mira@example.edu",
            "department": "Engineering",
            "reported_category": "classroom_tech",
            "location": "Building B, room 204",
            "description": "The projector failed today during class and the lecture cannot continue.",
            "urgency": "high",
        }
    )

    result = PriorityScoringTool().run(ticket, "classroom_tech", [])

    assert result.output["priority"] == "High"
    assert "class" in result.output["impact_signals"]
