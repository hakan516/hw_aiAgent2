from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from campus_support.models import ToolResult


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"


class KnowledgeBaseTool:
    name = "knowledge_base_lookup"

    def __init__(self, data_path: Path = DATA_PATH):
        self.data_path = data_path
        self._records = self._load_records()

    def run(self, category_key: str, description: str) -> ToolResult:
        records = self._records.get(category_key, self._records["other"])
        lowered = description.lower()
        best = max(records, key=lambda item: _match_score(lowered, item.get("keywords", [])))

        return ToolResult(
            name=self.name,
            output={
                "title": best["title"],
                "quick_fix": best["quick_fix"],
                "staff_action": best["staff_action"],
                "source": best["source"],
            },
        )

    def _load_records(self) -> dict[str, list[dict[str, Any]]]:
        with self.data_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)


def _match_score(text: str, keywords: list[str]) -> int:
    return sum(1 for keyword in keywords if keyword.lower() in text)
