from __future__ import annotations
from pathlib import Path
from typing import Any
import hashlib
from src.parsers.base import BaseSecurityDocumentParser

class RegistryPolPointerParser(BaseSecurityDocumentParser):
    parser_name = "RegistryPolPointerParser"
    supported_suffixes = {".pol"}

    def can_parse(self, file_path: Path) -> bool:
        return file_path.name.lower() == "registry.pol" or file_path.suffix.lower() == ".pol"

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        data = file_path.read_bytes()
        sha256 = hashlib.sha256(data).hexdigest()
        body = (
            f"Binary registry policy file detected. Size: {len(data)} bytes. SHA256: {sha256}. "
            "This parser creates a pointer chunk only. Production-grade parsing should use LGPO.exe or Microsoft Policy Analyzer in an approved Windows environment."
        )
        chunk = self.make_chunk(file_path, context, title=f"Registry policy pointer: {file_path.name}", text=body, raw_fields={"size_bytes": len(data), "sha256": sha256, "binary_pointer": True}, chunk_type="binary_policy_pointer", evidence_type="technical_setting_pointer", section_path=["registry.pol"], confidence=0.45)
        return [chunk] if chunk else []
