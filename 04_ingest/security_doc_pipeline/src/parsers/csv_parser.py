from __future__ import annotations
from pathlib import Path
from typing import Any
import csv
from src.parsers.base import BaseSecurityDocumentParser, normalize_text, read_text

class CsvParser(BaseSecurityDocumentParser):
    parser_name = "CsvParser"
    supported_suffixes = {".csv"}

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        text = read_text(file_path)
        sample = text[:2048]
        try:
            dialect = csv.Sniffer().sniff(sample)
        except Exception:
            dialect = csv.excel
        rows = []
        reader = csv.DictReader(text.splitlines(), dialect=dialect)
        if not reader.fieldnames:
            return []
        for idx, row in enumerate(reader, start=1):
            clean = {normalize_text(k): normalize_text(v) for k, v in row.items() if normalize_text(k) or normalize_text(v)}
            if not any(clean.values()):
                continue
            title = self._pick_title(clean, idx)
            body = "; ".join(f"{k}: {v}" for k, v in clean.items() if v)
            chunk = self.make_chunk(file_path, context, title=title, text=body, raw_fields=clean, chunk_type="table_row", evidence_type="structured_table", section_path=["CSV", file_path.name], confidence=0.75, ordinal=idx)
            if chunk:
                rows.append(chunk)
        return rows

    def _pick_title(self, row: dict[str, str], idx: int) -> str:
        preferred = ["title", "name", "policy", "setting", "항목", "항목명", "점검항목", "control", "gpo", "Subcategory", "Policy"]
        lowered = {k.lower(): v for k, v in row.items()}
        for key in preferred:
            if key.lower() in lowered and lowered[key.lower()]:
                return lowered[key.lower()]
        for v in row.values():
            if v:
                return v[:120]
        return f"CSV row {idx}"
