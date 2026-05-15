from __future__ import annotations

import re

from campus_support.models import CATEGORIES, TicketInput, URGENCY_LEVELS, ValidationResult


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
LOCATION_SENSITIVE = {"computer_lab", "classroom_tech", "network"}


class InputValidationTool:
    name = "input_validation"

    def run(self, ticket: TicketInput) -> ValidationResult:
        errors: list[str] = []
        missing: list[str] = []

        if not ticket.student_name:
            errors.append("Student name is required.")
        if not ticket.email:
            errors.append("Email address is required.")
        elif not EMAIL_RE.match(ticket.email):
            errors.append("Email address must be valid.")
        if not ticket.department:
            errors.append("Department is required.")
        if not ticket.description:
            errors.append("Problem description is required.")
        elif len(ticket.description) < 20:
            errors.append("Problem description must contain at least 20 characters.")
        if ticket.reported_category not in CATEGORIES:
            errors.append("Issue category is not supported.")
        if ticket.urgency not in URGENCY_LEVELS:
            errors.append("Urgency level is not supported.")

        if ticket.reported_category in LOCATION_SENSITIVE and not ticket.location:
            missing.append("Exact building, room, lab, or access point location")
        if not _contains_time_context(ticket.description):
            missing.append("When the problem started or when it happens")
        if _needs_device_details(ticket) and not _contains_device_detail(ticket.description):
            missing.append("Device name, workstation number, browser, or operating system")

        return ValidationResult(is_valid=not errors, errors=errors, missing_information=missing)


def _contains_time_context(text: str) -> bool:
    lowered = text.lower()
    signals = (
        "today",
        "yesterday",
        "morning",
        "afternoon",
        "evening",
        "night",
        "since",
        "after",
        "before",
        "at ",
        "am",
        "pm",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday",
    )
    return any(signal in lowered for signal in signals)


def _needs_device_details(ticket: TicketInput) -> bool:
    return ticket.reported_category in {"login_access", "email", "computer_lab", "network"}


def _contains_device_detail(text: str) -> bool:
    lowered = text.lower()
    signals = (
        "windows",
        "mac",
        "iphone",
        "android",
        "chrome",
        "edge",
        "firefox",
        "safari",
        "pc",
        "laptop",
        "workstation",
        "computer",
        "printer",
        "outlook",
        "phone",
        "tablet",
    )
    return any(signal in lowered for signal in signals)
