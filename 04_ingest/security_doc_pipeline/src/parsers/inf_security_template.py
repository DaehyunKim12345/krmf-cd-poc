from __future__ import annotations
from pathlib import Path
from typing import Any
from src.parsers.base import BaseSecurityDocumentParser, normalize_text, read_text

class SecurityTemplateInfParser(BaseSecurityDocumentParser):
    parser_name = "SecurityTemplateInfParser"
    supported_suffixes = {".inf"}

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        chunks = []
        current_section = "ROOT"
        ordinal = 0
        for raw_line in read_text(file_path).splitlines():
            line = raw_line.strip()
            if not line or line.startswith(";"):
                continue
            if line.startswith("[") and line.endswith("]"):
                current_section = line.strip("[]")
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                key = normalize_text(key)
                value = normalize_text(value)
                title = f"{current_section}: {key}"
                body = f"Section: {current_section}. Key: {key}. Value: {value}."
                ordinal += 1
                chunk = self.make_chunk(file_path, context, title=title, text=body, raw_fields={"section": current_section, "key": key, "value": value}, chunk_type="security_template_setting", evidence_type="technical_setting", section_path=["INF", current_section], confidence=0.85, ordinal=ordinal)
                if chunk:
                    chunks.append(chunk)
        return chunks
