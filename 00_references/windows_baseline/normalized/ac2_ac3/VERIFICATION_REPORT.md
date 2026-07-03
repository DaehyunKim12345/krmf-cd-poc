# Verification Report - Windows Server 2022 AC-2/AC-3

## Result

- Status: PASS
- `chunks.jsonl`: valid JSONL
- `chunks.json`: valid JSON
- `chunk_index.csv`: 668 rows
- chunk_id uniqueness: PASS
- required fields: PASS
- Python syntax check: PASS
- regeneration: PASS

## Chunk Count by Source Format

| source_format | chunks |
|---|---:|
| html | 384 |
| csv | 119 |
| xlsx | 81 |
| inf | 54 |
| PolicyRules | 17 |
| xml | 6 |
| pol | 3 |
| cmtx | 2 |
| json | 1 |
| md | 1 |
| **Total** | **668** |

## Note

`registry.pol` is represented as binary pointer chunks in this PoC. Production-grade parsing requires LGPO.exe or Microsoft Policy Analyzer in the approved environment.
