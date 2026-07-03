# Vector DB / Graph DB 연결 모델

## Vector DB

Vector DB는 의미 검색에 사용한다.

사용 필드:

- `embedding_text`
- `title`
- `text`
- `section_path`
- `component_candidates`
- `control_candidates`

예시 질의:

- AC-2 계정 잠금 근거 찾아줘
- AC-3 원격 접속 권한 통제 근거 찾아줘
- Windows Server에서 권한 할당 관련 보안 설정 찾아줘

## Graph DB

Graph DB는 관계 추적에 사용한다.

권장 노드:

- `Component`
- `Control`
- `EvidenceChunk`
- `SourceDocument`
- `Parser`

권장 관계:

```text
(Component)-[:HAS_EVIDENCE]->(EvidenceChunk)
(EvidenceChunk)-[:EVIDENCE_FOR]->(Control)
(EvidenceChunk)-[:FROM_DOCUMENT]->(SourceDocument)
(EvidenceChunk)-[:PARSED_BY]->(Parser)
```

## 핵심

Vector DB와 Graph DB는 같은 `chunk_id`를 공유해야 한다.
