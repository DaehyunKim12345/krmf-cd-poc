// Neo4j load template for SecurityChunk JSONL
// Adjust file URL/path for your Neo4j import directory.

LOAD CSV WITH HEADERS FROM 'file:///chunk_index.csv' AS row
MERGE (ch:Chunk {id: row.chunk_id})
SET ch.title = row.title,
    ch.source_file = row.source_file,
    ch.source_format = row.source_format,
    ch.chunk_type = row.chunk_type,
    ch.evidence_type = row.evidence_type,
    ch.parser_name = row.parser_name;

// Full control/component relationships should be created from chunks.jsonl,
// because list fields such as control_candidates are preserved there.
