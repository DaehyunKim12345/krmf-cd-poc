#!/usr/bin/env python3
"""Compatibility wrapper for the Windows Server 2022 AC-2/AC-3 scoped baseline.

Prefer the generic normalizer for new work:
  python 04_ingest/security_doc_pipeline/scripts/normalize.py \
    --input <folder> --output <folder> --profile <profile.yaml>
"""
from __future__ import annotations
from pathlib import Path
import argparse
import importlib.util

SCRIPT_PATH = Path(__file__).resolve()
GENERIC_PATH = SCRIPT_PATH.with_name("normalize.py")
spec = importlib.util.spec_from_file_location("generic_normalize", GENERIC_PATH)
generic = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(generic)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Scoped Windows baseline folder")
    parser.add_argument("--output", required=True, help="Output folder for normalized chunks")
    args = parser.parse_args()
    profile = SCRIPT_PATH.parents[1] / "configs" / "windows_server_ac2_ac3.yaml"
    ns = argparse.Namespace(
        input=args.input,
        output=args.output,
        profile=str(profile),
        source_doc_id=None,
        source_type=None,
        component=None,
        control=None,
        strict=False,
    )
    context = generic.build_context(ns)
    chunks = generic.normalize(Path(args.input), Path(args.output), context)
    print(f"Generated {len(chunks)} chunks")
    print(f"Output: {args.output}")

if __name__ == "__main__":
    main()
