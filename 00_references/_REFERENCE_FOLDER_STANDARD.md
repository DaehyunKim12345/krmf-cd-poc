# Reference Folder Standard

This project uses the same folder pattern under each reference domain.

```text
00_references/<domain>/
├─ raw_total/      # full original source packages/documents
├─ raw_scoped/     # scope-limited source materials, e.g. ac2_ac3
├─ preprocessed/   # parser-ready intermediate files or conversion results
├─ inventories/    # file inventories, parser plans, source manifests
└─ normalized/     # common SecurityChunk outputs such as chunks.jsonl
```

Rule: source file formats may differ, but normalized outputs should follow the common SecurityChunk schema.
