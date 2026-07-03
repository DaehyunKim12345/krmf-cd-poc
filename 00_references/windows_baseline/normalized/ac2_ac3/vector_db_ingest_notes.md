# Vector DB ingest notes

Use `embedding_text` as the primary text field for embeddings. Preserve `chunk_id` as the stable key shared with Graph DB.

Recommended metadata filters:

- `source_doc_id`
- `source_format`
- `component_candidates`
- `control_candidates`
- `chunk_type`
- `evidence_type`
