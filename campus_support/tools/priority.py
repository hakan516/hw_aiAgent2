from __future__ import annotations

import re

from campus_support.models import TicketInput, ToolResult


URGENCY_POINTS = {
    "low": 0,
    "normal": 1,
    "high": 3,
    "critical": 5,
}

IMPACT_SIGNALS = {
    "exam": 2,
    "deadline": 2,
    "class": 1,
    "lecture": 1,
    "all students": 3,
    "whole lab": 3,
    "outage": 3,
    "cannot access": 2,
    "locked out": 2,
    "data loss": 3,
    "security": 3,
    "payment": 2,
}

RESPONSE_TARGETS = {
    "Low": "Within 3 business days",
    "Normal": "Within 1 business day",
    "High": "Within 4 business hours",
    "Critical": "Immediate review by support staff",
}


class PriorityScoringTool:
    name = "priority_scoring"

    def run(self, ticket: TicketInput, category_key: str, missing_information: list[str]) -> ToolResult:
        description = ticket.description.lower()
        score = URGENCY_POINTS.get(ticket.urgency, 1)
        signals: list[str] = []

        for signal, points in IMPACT_SIGNALS.items():
            if re.search(rf"\b{re.escape(signal)}\b", description):
                score += points
                signals.append(signal)

        if category_key in {"login_access", "network"} and ticket.urgency in {"high", "critical"}:
            score += 1
        if category_key == "classroom_tech" and any(word in description for word in ("class", "lecture", "presentation")):
            score += 1
        if len(missing_information) >= 2:
            score -= 1

        priority = _priority_from_score(score)
        return ToolResult(
            name=self.name,
            output={
                "priority": priority,
                "score": max(score, 0),
                "response_target": RESPONSE_TARGETS[priority],
                "impact_signals": signals,
            },
        )


def _priority_from_score(score: int) -> str:
    if score >= 7:
        return "Critical"
    if score >= 4:
        return "High"
    if score >= 2:
        return "Normal"
    return "Low"
