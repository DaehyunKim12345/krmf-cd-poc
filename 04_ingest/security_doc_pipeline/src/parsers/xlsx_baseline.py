from __future__ import annotations
from pathlib import Path
from typing import Any
from src.parsers.base import BaseSecurityDocumentParser, normalize_text

class XlsxBaselineParser(BaseSecurityDocumentParser):
    parser_name = "XlsxBaselineParser"
    supported_suffixes = {".xlsx"}

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        try:
            from openpyxl import load_workbook
        except Exception as exc:
            raise RuntimeError("openpyxl is required for XLSX parsing") from exc
        wb = load_workbook(file_path, data_only=True, read_only=True)
        chunks = []
        max_rows = int(context.get("xlsx_max_rows_per_sheet", 5000))
        for sheet in wb.worksheets:
            rows = list(sheet.iter_rows(values_only=True))
            if not rows:
                continue
            header_idx = self._find_header(rows)
            if header_idx is None:
                continue
            headers = [normalize_text(v) or f"col_{i+1}" for i, v in enumerate(rows[header_idx])]
            for ridx, values in enumerate(rows[header_idx + 1: header_idx + 1 + max_rows], start=header_idx + 2):
                row = {headers[i]: normalize_text(values[i]) if i < len(values) else "" for i in range(len(headers))}
                row = {k: v for k, v in row.items() if k and v}
                if len(row) < 2:
                    continue
                title = self._pick_title(row, ridx)
                body = "; ".join(f"{k}: {v}" for k, v in row.items() if v)
                chunk = self.make_chunk(file_path, context, title=title, text=body, raw_fields={"sheet": sheet.title, "row_number": ridx, **row}, chunk_type="xlsx_policy_row", evidence_type="technical_setting", section_path=["XLSX", sheet.title], confidence=0.80, ordinal=f"{sheet.title}-{ridx}")
                if chunk:
                    chunks.append(chunk)
        return chunks

    def _find_header(self, rows) -> int | None:
        for idx, row in enumerate(rows[:30]):
            non_empty = [normalize_text(v) for v in row if normalize_text(v)]
            if len(non_empty) >= 3:
                return idx
        return None

    def _pick_title(self, row: dict[str, str], idx: int) -> str:
        preferred_fragments = ["setting", "policy", "name", "title", "항목", "점검", "rule", "path"]
        for frag in preferred_fragments:
            for k, v in row.items():
                if frag.lower() in k.lower() and v:
                    return v[:180]
        for v in row.values():
            if v:
                return v[:180]
        return f"XLSX row {idx}"
