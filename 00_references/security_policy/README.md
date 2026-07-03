# security_policy reference area

Standard subfolders:

- `raw_total/`: full original documents/packages.
- `raw_scoped/`: scope-limited materials for a specific PoC/control family.
- `preprocessed/`: intermediate parser-ready files.
- `inventories/`: file inventories and parser plans.
- `normalized/`: common `SecurityChunk` outputs for Vector DB and Graph DB ingestion.

Do not put parser source code here. Parser code belongs under `04_ingest/security_doc_pipeline/`.
