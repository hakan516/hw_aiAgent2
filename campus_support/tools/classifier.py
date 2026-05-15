from __future__ import annotations

import re

from campus_support.models import CATEGORIES, TicketInput, ToolResult


CATEGORY_KEYWORDS = {
    "login_access": (
        "login",
        "password",
        "account",
        "sign in",
        "signin",
        "locked",
        "authentication",
        "duo",
        "mfa",
        "portal",
    ),
    "email": (
        "email",
        "mail",
        "outlook",
        "inbox",
        "attachment",
        "calendar",
        "teams",
        "spam",
    ),
    "computer_lab": (
        "lab",
        "computer",
        "workstation",
        "printer",
        "keyboard",
        "mouse",
        "software",
        "monitor",
        "scanner",
    ),
    "classroom_tech": (
        "classroom",
        "projector",
        "screen",
        "microphone",
        "speaker",
        "camera",
        "smartboard",
        "podium",
        "hdmi",
    ),
    "network": (
        "wifi",
        "wi-fi",
        "eduroam",
        "network",
        "internet",
        "vpn",
        "connection",
        "router",
    ),
    "student_services": (
        "registration",
        "transcript",
        "tuition",
        "financial aid",
        "advising",
        "course",
        "schedule",
        "student card",
        "library",
    ),
}


class KeywordClassificationTool:
    name = "keyword_classifier"

    def run(self, ticket: TicketInput) -> ToolResult:
        text = " ".join(
            [
                ticket.reported_category,
                ticket.location,
                ticket.department,
                ticket.description,
            ]
        ).lower()
        scores = {category: _score_keywords(text, keywords) for category, keywords in CATEGORY_KEYWORDS.items()}

        if ticket.reported_category in CATEGORIES and ticket.reported_category != "other":
            scores[ticket.reported_category] += 2

        category = max(scores, key=scores.get)
        top_score = scores[category]
        total_score = sum(scores.values())
        if top_score <= 0:
            category = "other"
            confidence = 0.35
        else:
            confidence = min(0.95, max(0.45, top_score / max(total_score, 1)))

        matched_keywords = [
            keyword
            for keyword in CATEGORY_KEYWORDS.get(category, ())
            if re.search(rf"\b{re.escape(keyword)}\b", text)
        ]

        return ToolResult(
            name=self.name,
            output={
                "category_key": category,
                "category_label": CATEGORIES[category],
                "confidence": round(confidence, 2),
                "matched_keywords": matched_keywords,
                "scores": scores,
            },
        )


def _score_keywords(text: str, keywords: tuple[str, ...]) -> int:
    score = 0
    for keyword in keywords:
        if re.search(rf"\b{re.escape(keyword)}\b", text):
            score += 1
    return score
