# K-RMF CD PoC Repository

이 저장소는 보안문서를 공통 `SecurityChunk` 구조로 정규화하고, 이후 Vector DB / Graph DB / AI-Agent에서 활용하기 위한 PoC 구조입니다.

## 핵심 실행 순서

1. 원본/범위 자료는 `00_references/<domain>/raw_total` 또는 `raw_scoped`에 둡니다.
2. 파일 형식별 parser는 `04_ingest/security_doc_pipeline`에 둡니다.
3. parser 실행 결과는 `00_references/<domain>/normalized/<scope>/chunks.jsonl`로 생성합니다.
4. `chunks.jsonl`은 sLLM에 통째로 넣는 파일이 아니라 Vector DB와 Graph DB에 넣는 지식 저장소 원천 데이터입니다.

## Windows Server AC-2/AC-3 재생성 명령

프로젝트 루트에서 실행:

```bash
python 04_ingest/security_doc_pipeline/scripts/normalize_windows_server_ac2_ac3.py \
  --input 00_references/windows_baseline/raw_scoped/ac2_ac3/Windows_Server_2022_AC2_AC3_Security_Baseline_extracted \
  --output 00_references/windows_baseline/normalized/ac2_ac3
```

정상 결과:

- `chunks.jsonl`: 668 chunks
- `chunk_index.csv`: 668 rows
- source formats: html, csv, xlsx, inf, PolicyRules, xml, pol, cmtx, json, md
