from __future__ import annotations

from typing import Any

from campus_support.llm import GroqTriageAnalyzer
from campus_support.models import CATEGORIES, PRIORITIES, TicketInput, ToolResult, TriageResult
from campus_support.tools.classifier import KeywordClassificationTool
from campus_support.tools.knowledge_base import KnowledgeBaseTool
from campus_support.tools.priority import PriorityScoringTool
from campus_support.tools.validation import InputValidationTool


PRIORITY_RANK = {priority: index for index, priority in enumerate(PRIORITIES)}


class CampusTriageAgent:
    def __init__(self, groq_api_key: str | None = None, groq_model: str = "llama-3.1-8b-instant"):
        self.validator = InputValidationTool()
        self.classifier = KeywordClassificationTool()
        self.priority = PriorityScoringTool()
        self.knowledge_base = KnowledgeBaseTool()
        self.llm = GroqTriageAnalyzer(groq_api_key, groq_model)

    def validate(self, ticket: TicketInput):
        return self.validator.run(ticket)

    def triage(self, ticket: TicketInput) -> TriageResult:
        validation = self.validator.run(ticket)
        classification = self.classifier.run(ticket)
        category_key = classification.output["category_key"]
        knowledge = self.knowledge_base.run(category_key, ticket.description)
        priority = self.priority.run(ticket, category_key, validation.missing_information)

        tool_trace = [
            ToolResult(
                name=self.validator.name,
                output={
                    "is_valid": validation.is_valid,
                    "errors": validation.errors,
                    "missing_information": validation.missing_information,
                },
            ),
            classification,
            knowledge,
            priority,
        ]

        tool_context = {result.name: result.output for result in tool_trace}
        ai_output = self.llm.analyze(ticket, tool_context)
        return self._compose_result(ticket, tool_trace, ai_output)

    def _compose_result(
        self,
        ticket: TicketInput,
        tool_trace: list[ToolResult],
        ai_output: dict[str, Any] | None,
    ) -> TriageResult:
        classification = _tool_output(tool_trace, "keyword_classifier")
        knowledge = _tool_output(tool_trace, "knowledge_base_lookup")
        priority = _tool_output(tool_trace, "priority_scoring")
        validation = _tool_output(tool_trace, "input_validation")

        fallback = _fallback_result(ticket, classification, priority, validation, knowledge)
        if not ai_output or "ai_error" in ai_output:
            ai_source = ai_output.get("ai_source", "local_fallback") if ai_output else "local_fallback"
            if ai_output and ai_output.get("ai_error"):
                tool_trace.append(ToolResult(name="groq_analyzer", output={"error": ai_output["ai_error"]}))
            return TriageResult(ai_source=ai_source, tool_trace=tool_trace, **fallback)

        category = _safe_category(str(ai_output.get("category", "")), fallback["category"])
        priority_label = _safe_priority(str(ai_output.get("priority", "")), fallback["priority"])
        priority_label = _max_priority(priority_label, fallback["priority"])
        missing_information = _merge_missing(
            validation.get("missing_information", []),
            ai_output.get("missing_information", []),
        )

        confidence = _safe_confidence(ai_output.get("confidence"), fallback["confidence"])
        result = {
            "category": category,
            "priority": priority_label,
            "missing_information": missing_information,
            "suggested_fix": _safe_text(ai_output.get("suggested_fix"), fallback["suggested_fix"]),
            "staff_summary": _safe_text(ai_output.get("staff_summary"), fallback["staff_summary"]),
            "student_response": _safe_text(ai_output.get("student_response"), fallback["student_response"]),
            "confidence": confidence,
        }
        tool_trace.append(ToolResult(name="groq_analyzer", output={"model_output": ai_output}))
        return TriageResult(ai_source="groq", tool_trace=tool_trace, **result)


def _fallback_result(
    ticket: TicketInput,
    classification: dict[str, Any],
    priority: dict[str, Any],
    validation: dict[str, Any],
    knowledge: dict[str, Any],
) -> dict[str, Any]:
    category = classification["category_label"]
    priority_label = priority["priority"]
    missing_information = list(validation.get("missing_information", []))
    quick_fix = knowledge["quick_fix"]
    response_target = priority["response_target"]

    staff_summary = (
        f"{ticket.student_name} from {ticket.department} reports: {ticket.description}. "
        f"Classified as {category} with {priority_label} priority. "
        f"Recommended staff action: {knowledge['staff_action']}"
    )
    student_response = (
        f"Your request was categorized as {category} with {priority_label} priority. "
        f"Suggested first step: {quick_fix} Expected response target: {response_target}."
    )

    return {
        "category": category,
        "priority": priority_label,
        "missing_information": missing_information,
        "suggested_fix": quick_fix,
        "staff_summary": staff_summary,
        "student_response": student_response,
        "confidence": float(classification["confidence"]),
    }


def _tool_output(tool_trace: list[ToolResult], name: str) -> dict[str, Any]:
    for result in tool_trace:
        if result.name == name:
            return result.output
    raise KeyError(name)


def _safe_category(value: str, fallback: str) -> str:
    normalized = value.strip().lower()
    for label in CATEGORIES.values():
        if label.lower() == normalized:
            return label
    return fallback


def _safe_priority(value: str, fallback: str) -> str:
    normalized = value.strip().title()
    return normalized if normalized in PRIORITIES else fallback


def _max_priority(left: str, right: str) -> str:
    return left if PRIORITY_RANK[left] >= PRIORITY_RANK[right] else right


def _merge_missing(local_items: list[str], ai_items: Any) -> list[str]:
    merged = list(local_items)
    if isinstance(ai_items, str):
        ai_items = [ai_items]
    if isinstance(ai_items, list):
        for item in ai_items:
            text = str(item).strip()
            if text and text not in merged:
                merged.append(text)
    return merged


def _safe_confidence(value: Any, fallback: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return fallback
    return max(0.0, min(1.0, number))


def _safe_text(value: Any, fallback: str) -> str:
    text = str(value or "").strip()
    return text if text else fallback
