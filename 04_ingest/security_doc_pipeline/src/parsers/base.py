from __future__ import annotations
from pathlib import Path
from typing import Any, Iterable
import hashlib
import re

from src.models import SecurityChunk

CONTROL_KEYWORDS = {
    "AC-1": ["policy", "procedure", "정책", "절차", "보안운영", "account management policy", "access control policy"],
    "AC-2": ["account", "password", "lockout", "logon attempts", "user account", "credential", "계정", "비밀번호", "패스워드", "잠금", "로그온"],
    "AC-3": ["access", "permission", "privilege", "rights", "authorization", "remote desktop", "deny log on", "allow log on", "접근", "권한", "인가"],
}

def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\x00", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def stable_id(*parts: Any, prefix: str = "chunk") -> str:
    raw = "|".join(normalize_text(p) for p in parts if p is not None)
    digest = hashlib.sha1(raw.encode("utf-8", errors="ignore")).hexdigest()[:16]
    return f"{prefix}-{digest}"

def read_text(path: Path) -> str:
    for enc in ("utf-8", "utf-8-sig", "cp949", "euc-kr", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_bytes().decode("utf-8", errors="ignore")

def infer_controls(text: str, fallback: Iterable[str] | None = None) -> list[str]:
    text_l = (text or "").lower()
    found: list[str] = []
    for control, keywords in CONTROL_KEYWORDS.items():
        if any(k.lower() in text_l for k in keywords):
            found.append(control)
    if found:
        return sorted(set(found))
    return list(fallback or [])

class BaseSecurityDocumentParser:
    parser_name = "BaseSecurityDocumentParser"
    parser_version = "1.0.0"
    supported_suffixes: set[str] = set()

    def can_parse(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_suffixes

    def parse(self, file_path: Path, context: dict[str, Any]) -> list[SecurityChunk]:
        raise NotImplementedError

    def rel_source(self, file_path: Path, context: dict[str, Any]) -> str:
        root = context.get("input_root")
        try:
            return str(file_path.relative_to(root)).replace("\\", "/") if root else str(file_path)
        except Exception:
            return str(file_path).replace("\\", "/")

    def make_chunk(
        self,
        file_path: Path,
        context: dict[str, Any],
        *,
        title: str,
        text: str,
        raw_fields: dict[str, Any] | None = None,
        chunk_type: str = "generic_chunk",
        evidence_type: str = "reference",
        section_path: list[str] | None = None,
        confidence: float = 0.6,
        ordinal: int | str = 0,
    ) -> SecurityChunk | None:
        title = normalize_text(title)
        text = normalize_text(text)
        if not title and not text:
            return None
        source = self.rel_source(file_path, context)
        fallback_controls = context.get("control_candidates", [])
        controls = infer_controls(" ".join([title, text, str(raw_fields or {})]), fallback_controls)
        components = list(context.get("component_candidates", []))
        chunk_id = stable_id(context.get("source_doc_id", "source"), source, title, text[:300], ordinal)
        embedding_parts = [
            f"Title: {title}" if title else "",
            f"Source file: {source}",
            f"Format: {file_path.suffix.lower().lstrip('.') or file_path.name}",
            f"Component: {', '.join(components)}" if components else "",
            f"Control: {', '.join(controls)}" if controls else "",
            f"Section: {' > '.join(section_path or [])}" if section_path else "",
            text,
        ]
        return SecurityChunk(
            chunk_id=chunk_id,
            source_doc_id=context.get("source_doc_id", "unknown-source"),
            source_file=source,
            source_format=file_path.suffix.lower().lstrip(".") or file_path.name.lower(),
            source_type=context.get("source_type", "security_reference"),
            component_candidates=components,
            control_candidates=controls,
            chunk_type=chunk_type,
            title=title,
            section_path=section_path or [],
            text=text,
            embedding_text="\n".join(p for p in embedding_parts if p).strip(),
            raw_fields=raw_fields or {},
            evidence_type=evidence_type,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            confidence=confidence,
        )
