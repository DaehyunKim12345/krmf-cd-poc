from __future__ import annotations
from pathlib import Path
from typing import Any

from src.parsers.csv_parser import CsvParser
from src.parsers.gp_report_html import GpReportHtmlParser
from src.parsers.inf_security_template import SecurityTemplateInfParser
from src.parsers.metadata_parsers import MetadataParser
from src.parsers.policy_rules import PolicyRulesParser
from src.parsers.registry_pol_stub import RegistryPolPointerParser
from src.parsers.xlsx_baseline import XlsxBaselineParser

class ParserRegistry:
    def __init__(self, parsers=None):
        self.parsers = parsers or [
            XlsxBaselineParser(),
            GpReportHtmlParser(),
            CsvParser(),
            SecurityTemplateInfParser(),
            PolicyRulesParser(),
            RegistryPolPointerParser(),
            MetadataParser(),
        ]

    def get_parser(self, file_path: Path):
        for parser in self.parsers:
            if parser.can_parse(file_path):
                return parser
        return None

    def parse_file(self, file_path: Path, context: dict[str, Any]):
        parser = self.get_parser(file_path)
        if not parser:
            return []
        return parser.parse(file_path, context)

    def parse_tree(self, input_root: Path, context: dict[str, Any]):
        input_root = input_root.resolve()
        context = dict(context)
        context["input_root"] = input_root
        chunks = []
        skip_dirs = {"__pycache__", ".git", ".svn", "node_modules"}
        skip_suffixes = {".zip", ".7z", ".rar", ".tar", ".gz", ".pyc"}
        for path in sorted(input_root.rglob("*")):
            if not path.is_file():
                continue
            if any(part in skip_dirs for part in path.parts):
                continue
            if path.suffix.lower() in skip_suffixes:
                continue
            try:
                chunks.extend(self.parse_file(path, context))
            except Exception as exc:
                if context.get("strict"):
                    raise
                print(f"[WARN] failed to parse {path}: {exc}")
        return chunks
