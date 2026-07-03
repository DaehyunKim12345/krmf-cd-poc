#!/usr/bin/env python3
"""Generic security document normalizer.

Examples:
  python 04_ingest/security_doc_pipeline/scripts/normalize.py \
    --input 00_references/windows_baseline/raw_scoped/ac2_ac3/Windows_Server_2022_AC2_AC3_Security_Baseline_extracted \
    --output 00_references/windows_baseline/normalized/ac2_ac3 \
    --profile 04_ingest/security_doc_pipeline/configs/windows_server_ac2_ac3.yaml

Purpose:
  Any input folder -> file-type parser registry -> SecurityChunk list -> chunks.jsonl.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import csv
import json
import sys
from collections import Counter
from typing import Any

SCRIPT_PATH = Path(__file__).resolve()
PIPELINE_ROOT = SCRIPT_PATH.parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.models import SecurityChunk
from src.parsers.base import stable_id
from src.registry import ParserRegistry


def load_profile(path: Path | None) -> dict[str, Any]:
    if not path:
        return {}
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml
        data = yaml.safe_load(text) or {}
        return data if isinstance(data, dict) else {}
    except Exception:
        return simple_yaml(text)


def simple_yaml(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    current_key = None
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("-") and current_key:
            data.setdefault(current_key, []).append(stripped[1:].strip().strip('"\''))
            continue
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            if value == "":
                data[key] = []
                current_key = key
            else:
                if value.lower() in {"true", "false"}:
                    data[key] = value.lower() == "true"
                else:
                    try:
                        data[key] = int(value)
                    except ValueError:
                        data[key] = value.strip('"\'')
                current_key = key
    return data


def dedupe_chunks(chunks: list[SecurityChunk]) -> list[SecurityChunk]:
    seen: set[str] = set()
    result: list[SecurityChunk] = []
    for idx, chunk in enumerate(chunks):
        if chunk.chunk_id in seen:
            chunk.chunk_id = stable_id(chunk.chunk_id, chunk.source_file, chunk.title, idx)
        seen.add(chunk.chunk_id)
        result.append(chunk)
    return result


def write_outputs(chunks: list[SecurityChunk], output_dir: Path, context: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [chunk.to_dict() for chunk in chunks]

    with (output_dir / "chunks.jsonl").open("w", encoding="utf-8") as fp:
        for row in rows:
            fp.write(json.dumps(row, ensure_ascii=False) + "\n")

    (output_dir / "chunks.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    fields = [
        "chunk_id", "source_file", "source_format", "chunk_type", "title",
        "control_candidates", "component_candidates", "evidence_type", "parser_name", "confidence",
    ]
    with (output_dir / "chunk_index.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.DictWriter(fp, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: ", ".join(row.get(field, [])) if isinstance(row.get(field), list) else row.get(field, "") for field in fields})

    counts_format = Counter(row["source_format"] for row in rows)
    counts_parser = Counter(row["parser_name"] for row in rows)
    report = [
        "# Chunking Report",
        "",
        f"- total_chunks: {len(rows)}",
        f"- source_doc_id: {context.get('source_doc_id', 'unknown-source')}",
        f"- source_type: {context.get('source_type', 'security_reference')}",
        f"- components: {', '.join(context.get('component_candidates', []))}",
        f"- controls: {', '.join(context.get('control_candidates', []))}",
        "",
        "## Chunk count by source format",
        "",
    ]
    for key, value in sorted(counts_format.items()):
        report.append(f"- {key}: {value}")
    report.extend(["", "## Chunk count by parser", ""])
    for key, value in sorted(counts_parser.items()):
        report.append(f"- {key}: {value}")
    report.extend([
        "", "## Notes", "",
        "- `chunks.jsonl` is the primary normalized output for Vector DB and Graph DB ingestion.",
        "- Binary files such as `registry.pol` are represented as pointer chunks unless a dedicated approved parser is connected.",
    ])
    (output_dir / "chunking_report.md").write_text("\n".join(report), encoding="utf-8")

    (output_dir / "vector_db_ingest_notes.md").write_text(
        "# Vector DB ingest notes\n\n"
        "Use `embedding_text` as the primary text field for embeddings. "
        "Preserve `chunk_id` as the stable key shared with Graph DB.\n\n"
        "Recommended metadata filters:\n\n"
        "- `source_doc_id`\n- `source_format`\n- `component_candidates`\n"
        "- `control_candidates`\n- `chunk_type`\n- `evidence_type`\n- `parser_name`\n",
        encoding="utf-8",
    )

    (output_dir / "neo4j_load_template.cypher").write_text(
        "// Neo4j load template for SecurityChunk JSONL\n"
        "// Import `chunk_index.csv` or transform `chunks.jsonl` into CSV before loading.\n\n"
        "LOAD CSV WITH HEADERS FROM 'file:///chunk_index.csv' AS row\n"
        "MERGE (ch:Chunk {id: row.chunk_id})\n"
        "SET ch.title = row.title,\n"
        "    ch.source_file = row.source_file,\n"
        "    ch.source_format = row.source_format,\n"
        "    ch.chunk_type = row.chunk_type,\n"
        "    ch.evidence_type = row.evidence_type,\n"
        "    ch.parser_name = row.parser_name;\n",
        encoding="utf-8",
    )

    verification = {
        "total_chunks": len(rows),
        "duplicate_chunk_ids": len(rows) - len({r["chunk_id"] for r in rows}),
        "empty_text_chunks": sum(1 for r in rows if not r.get("text")),
        "source_format_counts": dict(sorted(counts_format.items())),
        "parser_counts": dict(sorted(counts_parser.items())),
        "required_outputs": ["chunks.jsonl", "chunks.json", "chunk_index.csv", "chunking_report.md"],
    }
    (output_dir / "parser_run_report.json").write_text(json.dumps(verification, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "VERIFICATION_REPORT.md").write_text(
        "# Verification Report\n\n"
        f"- total_chunks: {verification['total_chunks']}\n"
        f"- duplicate_chunk_ids: {verification['duplicate_chunk_ids']}\n"
        f"- empty_text_chunks: {verification['empty_text_chunks']}\n",
        encoding="utf-8",
    )


def build_context(args: argparse.Namespace) -> dict[str, Any]:
    profile = load_profile(Path(args.profile)) if args.profile else {}
    context = dict(profile)
    context["input_root"] = Path(args.input).resolve()
    context.setdefault("source_doc_id", args.source_doc_id or Path(args.input).name)
    context.setdefault("source_type", args.source_type or "security_reference")
    if args.component:
        context["component_candidates"] = args.component
    else:
        context.setdefault("component_candidates", [])
    if args.control:
        context["control_candidates"] = args.control
    else:
        context.setdefault("control_candidates", [])
    context["strict"] = args.strict
    return context


def normalize(input_root: Path, output_dir: Path, context: dict[str, Any]) -> list[SecurityChunk]:
    registry = ParserRegistry()
    chunks = registry.parse_tree(input_root, context)
    chunks = dedupe_chunks(chunks)
    write_outputs(chunks, output_dir, context)
    return chunks


def main() -> None:
    parser = argparse.ArgumentParser(description="Generic security document normalizer")
    parser.add_argument("--input", required=True, help="Input folder containing security documents")
    parser.add_argument("--output", required=True, help="Output folder for normalized chunks")
    parser.add_argument("--profile", help="Optional JSON/YAML profile with source_doc_id, components, controls, parser options")
    parser.add_argument("--source-doc-id", help="Override source_doc_id")
    parser.add_argument("--source-type", help="Override source_type")
    parser.add_argument("--component", action="append", help="Component candidate. Can be repeated")
    parser.add_argument("--control", action="append", help="Control candidate. Can be repeated")
    parser.add_argument("--strict", action="store_true", help="Fail immediately on parser error")
    args = parser.parse_args()

    input_root = Path(args.input)
    output_dir = Path(args.output)
    if not input_root.exists() or not input_root.is_dir():
        raise SystemExit(f"Input folder does not exist or is not a directory: {input_root}")
    context = build_context(args)
    chunks = normalize(input_root, output_dir, context)
    print(f"Generated {len(chunks)} chunks")
    print(f"Output: {output_dir}")

if __name__ == "__main__":
    main()
