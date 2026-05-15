from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


CATEGORIES = {
    "login_access": "Login and Account Access",
    "email": "Email and Collaboration",
    "computer_lab": "Computer Lab and Devices",
    "classroom_tech": "Classroom Technology",
    "network": "Network and Wi-Fi",
    "student_services": "Student Services",
    "other": "Other Campus Support",
}

URGENCY_LEVELS = {
    "low": "Low",
    "normal": "Normal",
    "high": "High",
    "critical": "Critical",
}

PRIORITIES = ("Low", "Normal", "High", "Critical")


@dataclass(frozen=True)
class TicketInput:
    student_name: str
    email: str
    department: str
    reported_category: str
    location: str
    description: str
    urgency: str

    @classmethod
    def from_mapping(cls, values: dict[str, Any]) -> "TicketInput":
        return cls(
            student_name=str(values.get("student_name", "")).strip(),
            email=str(values.get("email", "")).strip(),
            department=str(values.get("department", "")).strip(),
            reported_category=normalize_category(str(values.get("reported_category", "")).strip()),
            location=str(values.get("location", "")).strip(),
            description=str(values.get("description", "")).strip(),
            urgency=normalize_urgency(str(values.get("urgency", "normal")).strip()),
        )

    def as_prompt_payload(self) -> dict[str, str]:
        return {
            "student_name": self.student_name,
            "email": self.email,
            "department": self.department,
            "reported_category": CATEGORIES.get(self.reported_category, CATEGORIES["other"]),
            "location": self.location or "Not provided",
            "description": self.description,
            "urgency": URGENCY_LEVELS.get(self.urgency, "Normal"),
        }


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    errors: list[str] = field(default_factory=list)
    missing_information: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ToolResult:
    name: str
    output: dict[str, Any]


@dataclass(frozen=True)
class TriageResult:
    category: str
    priority: str
    missing_information: list[str]
    suggested_fix: str
    staff_summary: str
    student_response: str
    confidence: float
    ai_source: str
    tool_trace: list[ToolResult] = field(default_factory=list)

    def to_record(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "priority": self.priority,
            "missing_information": "\n".join(self.missing_information),
            "suggested_fix": self.suggested_fix,
            "staff_summary": self.staff_summary,
            "student_response": self.student_response,
            "confidence": self.confidence,
            "ai_source": self.ai_source,
        }


@dataclass(frozen=True)
class TicketRecord:
    id: int
    student_name: str
    email: str
    department: str
    reported_category: str
    location: str
    description: str
    urgency: str
    category: str
    priority: str
    missing_information: str
    suggested_fix: str
    staff_summary: str
    student_response: str
    confidence: float
    ai_source: str
    status: str
    created_at: str
    updated_at: str


def normalize_category(value: str) -> str:
    key = value.lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "login": "login_access",
        "account": "login_access",
        "lab": "computer_lab",
        "computer": "computer_lab",
        "classroom": "classroom_tech",
        "classroom_equipment": "classroom_tech",
        "wifi": "network",
        "wi_fi": "network",
        "student_service": "student_services",
        "services": "student_services",
        "": "other",
    }
    return aliases.get(key, key if key in CATEGORIES else "other")


def normalize_urgency(value: str) -> str:
    key = value.lower().replace("-", "_").replace(" ", "_")
    return key if key in URGENCY_LEVELS else "normal"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
