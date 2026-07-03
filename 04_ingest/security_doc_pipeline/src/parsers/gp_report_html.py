from __future__ import annotations
from pathlib import Path
from typing import Any
from html.parser import HTMLParser
from src.parsers.base import BaseSecurityDocumentParser, normalize_text, read_text

class _TableExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_cell = False
        self.current_cell = []
        self.current_row = []
        self.rows = []
    def handle_starttag(self, tag, attrs):
        if tag.lower() in {"td", "th"}:
            self.in_cell = True
            self.current_cell = []
        if tag.lower() == "tr":
            self.current_row = []
    def handle_endtag(self, tag):
        if tag.lower() in {"td", "th"} and self.in_cell:
            self.current_row.append(normalize_text(" ".join(self.current_cell)))
            self.in_cell = False
        if tag.lower() == "tr":
            if any(self.current_row):
                self.rows.append(self.current_row)
            self.current_row = []
    def handle_data(self, data):
        if self.in_cell:
            self.current_cell.append(data)

class GpReportHtmlParser(BaseSecurityDocumentParser):
    parser_name = "GpReportHtmlParser"
    supported_suffixes = {".htm", ".html"}

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        html = read_text(file_path)
        rows = self._extract_rows(html)
        chunks = []
        max_rows = int(context.get("html_max_rows_per_file", 1000))
        for idx, row in enumerate(rows[:max_rows], start=1):
            cells = [normalize_text(c) for c in row if normalize_text(c)]
            if len(cells) < 2:
                continue
            joined = "; ".join(cells)
            if len(joined) < 15:
                continue
            title = cells[0][:180]
            raw = {f"cell_{i+1}": c for i, c in enumerate(cells)}
            chunk = self.make_chunk(file_path, context, title=title, text=joined, raw_fields=raw, chunk_type="html_table_row", evidence_type="technical_setting", section_path=["GPO HTML Report"], confidence=0.70, ordinal=idx)
            if chunk:
                chunks.append(chunk)
        return chunks

    def _extract_rows(self, html: str) -> list[list[str]]:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            rows = []
            for tr in soup.find_all("tr"):
                cells = [normalize_text(c.get_text(" ")) for c in tr.find_all(["th", "td"])]
                if any(cells):
                    rows.append(cells)
            return rows
        except Exception:
            parser = _TableExtractor()
            parser.feed(html)
            return parser.rows
