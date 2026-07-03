from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any

@dataclass
class SecurityChunk:
    chunk_id: str
    source_doc_id: str
    source_file: str
    source_format: str
    source_type: str = "security_reference"
    component_candidates: list[str] = field(default_factory=list)
    control_candidates: list[str] = field(default_factory=list)
    chunk_type: str = "generic_chunk"
    title: str = ""
    section_path: list[str] = field(default_factory=list)
    text: str = ""
    embedding_text: str = ""
    raw_fields: dict[str, Any] = field(default_factory=dict)
    evidence_type: str = "reference"
    parser_name: str = ""
    parser_version: str = "1.0.0"
    confidence: float = 0.5

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not data.get("embedding_text"):
            parts = [
                f"Title: {self.title}" if self.title else "",
                f"Source type: {self.source_type}" if self.source_type else "",
                f"Component: {', '.join(self.component_candidates)}" if self.component_candidates else "",
                f"Control: {', '.join(self.control_candidates)}" if self.control_candidates else "",
                f"Section: {' > '.join(self.section_path)}" if self.section_path else "",
                self.text or "",
            ]
            data["embedding_text"] = "\n".join(p for p in parts if p).strip()
        return data
