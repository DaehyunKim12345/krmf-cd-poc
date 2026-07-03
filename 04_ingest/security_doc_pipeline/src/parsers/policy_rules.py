from __future__ import annotations
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET
from src.parsers.base import BaseSecurityDocumentParser, normalize_text, read_text

class PolicyRulesParser(BaseSecurityDocumentParser):
    parser_name = "PolicyRulesParser"
    supported_suffixes = {".policyrules"}

    def can_parse(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".policyrules"

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        text = read_text(file_path)
        chunks = []
        try:
            root = ET.fromstring(text)
            candidates = []
            for elem in root.iter():
                attrs = {k: normalize_text(v) for k, v in elem.attrib.items() if normalize_text(v)}
                elem_text = normalize_text(elem.text)
                tag = elem.tag.split('}')[-1]
                if attrs or elem_text:
                    combined = " ".join(list(attrs.values()) + [elem_text])
                    if any(word in combined.lower() for word in ["account", "password", "lockout", "access", "logon", "privilege", "audit", "secedit", "registry"]):
                        candidates.append((tag, attrs, elem_text))
            for idx, (tag, attrs, elem_text) in enumerate(candidates[: int(context.get("policy_rules_max_items", 300))], start=1):
                title = attrs.get("name") or attrs.get("displayName") or attrs.get("key") or f"PolicyRules {tag} #{idx}"
                body = "; ".join(f"{k}: {v}" for k, v in attrs.items())
                if elem_text:
                    body = f"{body}; text: {elem_text}" if body else elem_text
                chunk = self.make_chunk(file_path, context, title=title, text=body, raw_fields={"tag": tag, **attrs, "text": elem_text}, chunk_type="policy_rule", evidence_type="technical_rule", section_path=["PolicyRules", tag], confidence=0.75, ordinal=idx)
                if chunk:
                    chunks.append(chunk)
        except Exception:
            for idx, line in enumerate(text.splitlines(), start=1):
                line = normalize_text(line)
                if not line:
                    continue
                if any(word in line.lower() for word in ["account", "password", "lockout", "access", "logon", "privilege", "audit"]):
                    chunk = self.make_chunk(file_path, context, title=f"PolicyRules line {idx}", text=line, raw_fields={"line_no": idx}, chunk_type="policy_rule_line", evidence_type="technical_rule", section_path=["PolicyRules"], confidence=0.55, ordinal=idx)
                    if chunk:
                        chunks.append(chunk)
        return chunks
