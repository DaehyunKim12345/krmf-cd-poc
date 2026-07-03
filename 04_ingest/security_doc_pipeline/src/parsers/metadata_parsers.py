from __future__ import annotations
from pathlib import Path
from typing import Any
import json
import xml.etree.ElementTree as ET
from src.parsers.base import BaseSecurityDocumentParser, normalize_text, read_text

class MetadataParser(BaseSecurityDocumentParser):
    parser_name = "MetadataParser"
    supported_suffixes = {".xml", ".json", ".md", ".txt", ".cmtx"}

    def parse(self, file_path: Path, context: dict[str, Any]) -> list:
        suffix = file_path.suffix.lower()
        try:
            if suffix == ".json":
                return self._parse_json(file_path, context)
            if suffix in {".xml", ".cmtx"}:
                return self._parse_xml(file_path, context)
            return self._parse_text(file_path, context)
        except Exception:
            return self._parse_text(file_path, context)

    def _parse_json(self, file_path: Path, context: dict[str, Any]) -> list:
        obj = json.loads(read_text(file_path))
        text = json.dumps(obj, ensure_ascii=False, indent=2)
        chunk = self.make_chunk(file_path, context, title=f"JSON metadata: {file_path.name}", text=text[:8000], raw_fields={"json_type": type(obj).__name__}, chunk_type="metadata_document", evidence_type="metadata", section_path=["JSON"], confidence=0.65)
        return [chunk] if chunk else []

    def _parse_xml(self, file_path: Path, context: dict[str, Any]) -> list:
        text = read_text(file_path)
        root = ET.fromstring(text)
        title = f"XML metadata: {file_path.name} ({root.tag.split('}')[-1]})"
        fields = {}
        for elem in list(root)[:30]:
            tag = elem.tag.split('}')[-1]
            val = normalize_text(elem.text)
            if val:
                fields[tag] = val
        body = "; ".join(f"{k}: {v}" for k, v in fields.items()) or normalize_text(text[:8000])
        chunk = self.make_chunk(file_path, context, title=title, text=body, raw_fields=fields, chunk_type="metadata_document", evidence_type="metadata", section_path=["XML", root.tag.split('}')[-1]], confidence=0.65)
        return [chunk] if chunk else []

    def _parse_text(self, file_path: Path, context: dict[str, Any]) -> list:
        text = read_text(file_path)
        max_chars = int(context.get("text_chunk_chars", 3000))
        chunks = []
        paras = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not paras:
            paras = [text]
        bucket = ""
        ordinal = 0
        for para in paras:
            if len(bucket) + len(para) > max_chars and bucket:
                ordinal += 1
                chunk = self.make_chunk(file_path, context, title=f"Text metadata: {file_path.name} #{ordinal}", text=bucket, raw_fields={}, chunk_type="text_document", evidence_type="metadata", section_path=[file_path.suffix.lower().lstrip('.') or "text"], confidence=0.55, ordinal=ordinal)
                if chunk:
                    chunks.append(chunk)
                bucket = para
            else:
                bucket = (bucket + "\n\n" + para).strip()
        if bucket:
            ordinal += 1
            chunk = self.make_chunk(file_path, context, title=f"Text metadata: {file_path.name} #{ordinal}", text=bucket, raw_fields={}, chunk_type="text_document", evidence_type="metadata", section_path=[file_path.suffix.lower().lstrip('.') or "text"], confidence=0.55, ordinal=ordinal)
            if chunk:
                chunks.append(chunk)
        return chunks
