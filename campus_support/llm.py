from __future__ import annotations

import json
from typing import Any

from campus_support.models import CATEGORIES, PRIORITIES, TicketInput


class GroqTriageAnalyzer:
    def __init__(self, api_key: str | None, model: str):
        self.api_key = api_key
        self.model = model

    def analyze(
        self,
        ticket: TicketInput,
        tool_context: dict[str, Any],
    ) -> dict[str, Any] | None:
        if not self.api_key:
            return None

        try:
            from groq import Groq

            client = Groq(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You triage university campus support tickets. Return only valid JSON with "
                            "category, priority, missing_information, suggested_fix, staff_summary, "
                            "student_response, and confidence. Use concise, practical language. "
                            "Do not invent private student records or claim that a fix was completed."
                        ),
                    },
                    {
                        "role": "user",
                        "content": json.dumps(
                            {
                                "ticket": ticket.as_prompt_payload(),
                                "allowed_categories": list(CATEGORIES.values()),
                                "allowed_priorities": list(PRIORITIES),
                                "tool_context": tool_context,
                            },
                            indent=2,
                        ),
                    },
                ],
                temperature=0.2,
                max_completion_tokens=650,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            return _parse_json_object(content)
        except Exception as exc:
            return {
                "ai_error": str(exc),
                "ai_source": f"groq_error:{self.model}",
            }


def _parse_json_object(content: str) -> dict[str, Any]:
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start < 0 or end <= start:
            raise
        parsed = json.loads(content[start : end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("Groq response must be a JSON object.")
    return parsed
