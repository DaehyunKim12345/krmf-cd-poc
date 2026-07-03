# K-RMF CD PoC 디렉터리 구조 정리

## 0. 전체 처리 흐름

```text
보안문서 원본
  ↓
00_references/
  ↓
04_ingest/security_doc_pipeline/
  ↓
범용 normalize.py
  ↓
파일 형식별 Parser 자동 선택
  ↓
SecurityChunk
  ↓
chunks.jsonl
  ↓
Vector DB / Graph DB
  ↓
06_agent/
  ↓
07_outputs/
```

핵심은 **여러 형식의 보안문서를 파일 형식별 Parser가 읽고, 최종적으로 공통 `chunks.jsonl`로 변환하는 구조**이다.

---

## 1. 최상위 디렉터리

| 경로 | 역할 |
|---|---|
| `00_references/` | K-RMF, K-CCI, OSCAL, Windows Baseline, 보안정책 등 원천 참고자료를 보관하는 영역 |
| `01_env/` | 로컬 실행환경, 실행 로그, Neo4j/Vector DB 관련 환경 파일을 보관하는 영역 |
| `02_schema/` | SecurityChunk, Graph schema, constraints 등 공통 데이터 구조를 정의하는 영역 |
| `03_data/` | DB 적재 전후의 가공 데이터, 컴포넌트, 통제항목, 문서, 증적 데이터를 보관하는 영역 |
| `04_ingest/` | 원본 문서를 파일 형식별 Parser로 읽어 `chunks.jsonl`로 변환하는 코드 영역 |
| `05_queries/` | Vector DB/Graph DB 조회, Graph RAG, 검증용 쿼리를 보관하는 영역 |
| `06_agent/` | AI-Agent, RAG chain, prompt, CD.json 생성 및 검증 로직을 보관하는 영역 |
| `07_outputs/` | CD.json, 보고서, Neo4j export, 스크린샷 등 최종 산출물을 보관하는 영역 |
| `99_archive/` | 이전 버전, 폐기 예정 파일, 백업 자료를 보관하는 영역 |
| `docs/` | 프로젝트 설명서, 구조 설명, 사수 검토용 문서를 보관하는 영역 |
| `old_outputs/` | 과거 실행 결과물을 임시 보관하는 영역 |
| `temp/` | 압축 해제, 디버깅, 테스트 실행 결과 등 임시 파일을 보관하는 영역 |
| `README.md` | 프로젝트 목적, 실행 흐름, 주요 폴더 역할을 설명하는 최상위 문서 |

---

## 2. `00_references/` 기준자료 그룹

| 경로 | 역할 |
|---|---|
| `00_references/kcci/` | K-CCI 점검 기준 및 관련 문서를 보관하는 기준자료 그룹 |
| `00_references/krmf/` | K-RMF 통제항목 원문 및 관련 참조자료를 보관하는 기준자료 그룹 |
| `00_references/oscal/` | OSCAL schema, sample, Component Definition 관련 자료를 보관하는 기준자료 그룹 |
| `00_references/security_policy/` | 계정관리지침, 접근권한관리지침, 보안운영지침 등 정책/절차 문서를 보관하는 기준자료 그룹 |
| `00_references/windows_baseline/` | Microsoft Windows Security Baseline 원본, 범위 추출본, 정규화 결과를 보관하는 기준자료 그룹 |
| `00_references/_REFERENCE_FOLDER_STANDARD.md` | `00_references` 하위 폴더 표준 구조 설명 문서 |
| `00_references/_MIGRATION_NOTE.md` | 기존 구조에서 현재 구조로 이동한 기준을 설명하는 문서 |

---

## 3. 기준자료 그룹 공통 하위 구조

`kcci`, `krmf`, `oscal`, `security_policy`, `windows_baseline`은 기본적으로 같은 구조로 맞춘다.

| 경로 패턴 | 역할 |
|---|---|
| `00_references/{기준자료}/raw_total/` | 해당 기준자료 그룹의 전체 원본을 보관 |
| `00_references/{기준자료}/raw_scoped/` | 전체 원본 중 특정 PoC 범위만 추린 원본성 자료를 보관 |
| `00_references/{기준자료}/preprocessed/` | 파싱 전 보정, 변환, 정리 중간 결과를 보관 |
| `00_references/{기준자료}/inventories/` | 파일 목록, Parser 계획, 문서 메타데이터를 보관 |
| `00_references/{기준자료}/normalized/` | DB 적재용 표준화 결과인 `chunks.jsonl`, `chunk_index.csv` 등을 보관 |
| `00_references/{기준자료}/README.md` | 해당 기준자료 그룹의 목적과 사용 기준을 설명 |

---

## 4. `00_references/windows_baseline/` 상세 구조

| 경로 | 역할 |
|---|---|
| `00_references/windows_baseline/raw_total/` | Windows Server, Windows 10/11, Edge, M365 등 Microsoft Security Baseline 전체 원본을 보관 |
| `00_references/windows_baseline/raw_scoped/` | 전체 Windows Baseline 중 PoC 범위로 추린 원본성 자료를 보관 |
| `00_references/windows_baseline/raw_scoped/ac2_ac3/` | Windows Server 2022 Security Baseline 중 AC-2/AC-3 범위 자료를 보관 |
| `00_references/windows_baseline/preprocessed/` | Windows Baseline 자료의 파싱 전 보정/변환 결과를 보관 |
| `00_references/windows_baseline/preprocessed/ac2_ac3/` | Windows AC-2/AC-3 범위의 전처리 중간 결과를 보관 |
| `00_references/windows_baseline/inventories/` | Windows Baseline 파일 목록, Parser 계획, 문서 메타데이터를 보관 |
| `00_references/windows_baseline/inventories/ac2_ac3/` | Windows AC-2/AC-3 범위의 파일 인벤토리와 Parser 계획을 보관 |
| `00_references/windows_baseline/normalized/` | Windows Baseline의 DB 적재용 표준화 결과를 보관 |
| `00_references/windows_baseline/normalized/ac2_ac3/` | Windows AC-2/AC-3 범위의 `chunks.jsonl`, `chunk_index.csv`, `chunking_report.md` 등을 보관 |
| `00_references/windows_baseline/README.md` | Windows Baseline 기준자료 그룹의 목적과 사용 기준을 설명 |

---

## 5. `windows_baseline/raw_scoped/ac2_ac3/` 주요 자료

| 경로 | 역할 |
|---|---|
| `raw_scoped/ac2_ac3/_source_archive/` | AC-2/AC-3 추출본의 원본 압축파일을 보관 |
| `raw_scoped/ac2_ac3/README_SCOPE.md` | 현재 scoped 자료의 범위와 사용 기준을 설명 |
| `raw_scoped/ac2_ac3/Windows_Server_2022_AC2_AC3_Security_Baseline_extracted/` | Windows Server 2022 Security Baseline 중 AC-2/AC-3 관련 원본성 자료 |
| `.../Documentation/` | AC-2/AC-3 기준선 Excel 및 PolicyRules 파일을 보관 |
| `.../Documentation/FINAL-MS Security Baseline Windows Server 2022_AC2_AC3.xlsx` | Windows Server 2022 AC-2/AC-3 관련 보안 기준선 Excel |
| `.../Documentation/MSFT-WS2022-FINAL_AC2_AC3.PolicyRules` | Windows Server 2022 AC-2/AC-3 관련 Policy Analyzer 규칙 파일 |
| `.../GP Reports/` | AC-2/AC-3 관련 GPO HTML Report를 보관 |
| `.../GPOs/` | AC-2/AC-3 관련 GPO 백업 구조를 보관 |
| `.../Traceability/` | 추출 항목 추적성 파일을 보관 |
| `.../Traceability/ac2_ac3_selected_items.csv` | AC-2/AC-3로 선별된 항목 목록과 추적 정보를 보관 |
| `.../extraction_manifest.json` | 추출 범위, 원본, 생성 기준 등 manifest 정보 |
| `.../README_EXTRACTED_SCOPE.md` | AC-2/AC-3 추출본의 범위와 주의사항 설명 |

---

## 6. `windows_baseline/normalized/ac2_ac3/` 주요 산출물

| 경로 | 역할 |
|---|---|
| `normalized/ac2_ac3/chunks.jsonl` | Vector DB/Graph DB 적재용 핵심 정규화 파일 |
| `normalized/ac2_ac3/chunks.json` | `chunks.jsonl`과 같은 내용을 JSON 배열 형태로 보관 |
| `normalized/ac2_ac3/chunk_index.csv` | 생성된 chunk 목록을 사람이 확인하기 쉽게 정리한 색인 |
| `normalized/ac2_ac3/chunking_report.md` | chunk 생성 결과, 개수, 파일 형식별 분포 등을 설명하는 보고서 |
| `normalized/ac2_ac3/parser_run_report.json` | Parser 실행 결과, chunk 수, 중복 여부, 빈 text 여부 등을 보관 |
| `normalized/ac2_ac3/neo4j_load_template.cypher` | Neo4j Graph DB 적재용 Cypher 템플릿 |
| `normalized/ac2_ac3/vector_db_ingest_notes.md` | Vector DB 적재 시 사용할 필드와 임베딩 기준 설명 |
| `normalized/ac2_ac3/VERIFICATION_REPORT.md` | 정규화 결과의 JSON 파싱, chunk 수, 필드 검증 결과 보고서 |

---

## 7. `04_ingest/security_doc_pipeline/` 구조

| 경로 | 역할 |
|---|---|
| `04_ingest/security_doc_pipeline/configs/` | Parser 실행 대상, 범위, 컴포넌트 등 Profile 설정 파일을 보관 |
| `04_ingest/security_doc_pipeline/configs/default.yaml` | 범용 정규화 실행 시 사용할 기본 Profile |
| `04_ingest/security_doc_pipeline/configs/windows_server_ac2_ac3.yaml` | Windows Server AC-2/AC-3 정규화 실행 Profile |
| `04_ingest/security_doc_pipeline/schemas/` | Parser 출력 스키마를 보관 |
| `04_ingest/security_doc_pipeline/schemas/security_chunk.schema.json` | 모든 Parser가 따라야 하는 `SecurityChunk` JSON schema |
| `04_ingest/security_doc_pipeline/scripts/` | 정규화 실행 스크립트를 보관 |
| `04_ingest/security_doc_pipeline/scripts/normalize.py` | 입력 폴더와 Profile을 받아 파일 형식별 Parser를 자동 실행하는 범용 정규화 스크립트 |
| `04_ingest/security_doc_pipeline/scripts/normalize_windows_server_ac2_ac3.py` | Windows AC-2/AC-3 Profile을 호출하는 호환용 wrapper 스크립트 |
| `04_ingest/security_doc_pipeline/src/` | Parser framework, model, registry 구현 코드를 보관 |
| `04_ingest/security_doc_pipeline/src/models.py` | 공통 `SecurityChunk` 데이터 모델 정의 |
| `04_ingest/security_doc_pipeline/src/registry.py` | 파일별 Parser를 선택하고 실행하는 Parser registry 구현 |
| `04_ingest/security_doc_pipeline/src/parsers/` | 파일 형식별 전담 Parser 구현 파일 보관 |
| `04_ingest/security_doc_pipeline/src/__init__.py` | Python package 초기화 파일 |

---

## 8. `04_ingest/security_doc_pipeline/src/parsers/` 파서 파일

| 경로 | 역할 |
|---|---|
| `src/parsers/base.py` | 모든 Parser가 상속하는 공통 인터페이스와 공통 유틸 정의 |
| `src/parsers/xlsx_baseline.py` | `.xlsx` 기반 보안 기준선/점검표를 row 단위 `SecurityChunk`로 변환 |
| `src/parsers/gp_report_html.py` | `.htm/.html` GPO Report의 table row를 `SecurityChunk`로 변환 |
| `src/parsers/csv_parser.py` | `.csv` row를 `SecurityChunk`로 변환 |
| `src/parsers/inf_security_template.py` | `.inf` 보안 템플릿의 section/key/value를 `SecurityChunk`로 변환 |
| `src/parsers/policy_rules.py` | `.PolicyRules` 파일의 정책 규칙을 `SecurityChunk`로 변환 |
| `src/parsers/registry_pol_stub.py` | `registry.pol` 바이너리 정책 파일을 pointer `SecurityChunk`로 변환 |
| `src/parsers/metadata_parsers.py` | `.xml`, `.json`, `.md`, `.txt`, `.cmtx` 등 보조 파일을 `SecurityChunk`로 변환 |
| `src/parsers/__init__.py` | Parser package 초기화 파일 |
| `src/parsers/__pycache__/` | Python 실행 시 자동 생성되는 캐시 파일로 Git 관리 대상에서 제외 권장 |

---

## 9. 현재 Parser 구조 해석

| 입력 파일 형식 | 담당 Parser | 최종 출력 |
|---|---|---|
| `.xlsx` | `xlsx_baseline.py` | `SecurityChunk` |
| `.htm/.html` | `gp_report_html.py` | `SecurityChunk` |
| `.csv` | `csv_parser.py` | `SecurityChunk` |
| `.inf` | `inf_security_template.py` | `SecurityChunk` |
| `.PolicyRules` | `policy_rules.py` | `SecurityChunk` |
| `registry.pol` | `registry_pol_stub.py` | pointer `SecurityChunk` |
| `.xml/.json/.md/.txt/.cmtx` | `metadata_parsers.py` | `SecurityChunk` |
| 향후 `.pdf` | `pdf_parser.py` 추가 필요 | `SecurityChunk` |
| 향후 `.hwp/.hwpx` | `hwp_parser.py`, `hwpx_parser.py` 추가 필요 | `SecurityChunk` |
| 향후 `.docx` | `docx_parser.py` 추가 필요 | `SecurityChunk` |

정리하면 다음과 같다.

```text
파일 형식마다 전담 Parser가 있음
→ 각 Parser가 자기 형식의 파일을 읽음
→ 공통 SecurityChunk로 바꿈
→ 여러 SecurityChunk가 모여 chunks.jsonl이 됨
```

---

## 10. `05_queries/` 구조

| 경로 | 역할 |
|---|---|
| `05_queries/browser_view/` | Neo4j Browser에서 직접 실행할 시각화/조회 쿼리를 보관 |
| `05_queries/graph_rag/` | Graph RAG 기반으로 Component-Control-Evidence 관계를 조회하는 쿼리를 보관 |
| `05_queries/verify/` | Vector DB/Graph DB 적재 결과를 검증하는 쿼리를 보관 |

---

## 11. `06_agent/` 구조

| 경로 | 역할 |
|---|---|
| `06_agent/chains/` | Agent chain 및 RAG 처리 흐름 구현 파일을 보관 |
| `06_agent/generator/` | CD.json, evidence report 등 생성 로직을 보관 |
| `06_agent/prompts/` | sLLM/LLM prompt template을 보관 |
| `06_agent/validators/` | 생성된 CD.json, evidence report, Agent output 검증 로직을 보관 |

---

## 12. `07_outputs/` 구조

| 경로 | 역할 |
|---|---|
| `07_outputs/cd_json/` | 생성된 OSCAL CD.json 산출물을 보관 |
| `07_outputs/neo4j_exports/` | Neo4j export 결과를 보관 |
| `07_outputs/reports/` | 자동 점검, 근거 생성, 검증 보고서를 보관 |
| `07_outputs/screenshots/` | PoC 화면 캡처와 시각화 결과를 보관 |

---

## 13. `02_schema/` 구조

| 경로 | 역할 |
|---|---|
| `02_schema/constraints/` | Graph DB 제약조건, unique constraint, index 정의를 보관 |
| `02_schema/graph_schema/` | Graph DB 노드/엣지 모델 정의를 보관 |
| `02_schema/sample/` | 스키마 예시 또는 테스트용 구조 파일을 보관 |

---

## 14. `03_data/` 구조

| 경로 | 역할 |
|---|---|
| `03_data/components/` | Component 데이터 또는 컴포넌트 후보 데이터를 보관 |
| `03_data/controls/` | Control 데이터 또는 통제항목 후보 데이터를 보관 |
| `03_data/documents/` | 문서 메타데이터 또는 문서 엔티티 데이터를 보관 |
| `03_data/evidence/` | Evidence 데이터 또는 chunk 기반 증적 데이터를 보관 |
| `03_data/windows_baseline/` | Windows Baseline 기반 가공 데이터 샘플을 보관 |
| `03_data/windows_baseline/windows_server_2022_ac_1_3_baseline.json` | Windows Server 2022 AC-1~AC-3 관련 가공 JSON 샘플 |

---

## 15. `01_env/` 구조

| 경로 | 역할 |
|---|---|
| `01_env/logs/` | 실행 로그를 보관 |
| `01_env/neo4j/` | Neo4j 실행/설정 관련 파일을 보관 |

---

## 16. `docs/` 구조

| 경로 | 역할 |
|---|---|
| `docs/README.md` | 문서 폴더의 목적과 사용 기준을 설명 |
| `docs/project_structure/` | 프로젝트 디렉터리 구조 문서를 보관 |
| `docs/project_structure/01_directory_structure.md` | 최상위 및 주요 하위 디렉터리 구조 설명 문서 |
| `docs/security_doc_pipeline/` | 문서 파서/청킹/Vector·Graph 구조 관련 검토 문서를 보관 |
| `docs/security_doc_pipeline/01_work_meaning.md` | 현재 작업의 의미와 PoC 방향성을 설명 |
| `docs/security_doc_pipeline/02_parser_inventory.md` | 파일 형식별 Parser 목록과 역할을 설명 |
| `docs/security_doc_pipeline/03_vector_graph_model.md` | Vector DB와 Graph DB 모델 구조를 설명 |
| `docs/security_doc_pipeline/04_supervisor_validation_summary.md` | 사수 검토용 요약 문서 |
| `docs/security_doc_pipeline/05_issue_solution_and_validation.md` | 범용 정규화 구조의 이슈, 해결방안, 검증 방법을 설명 |
