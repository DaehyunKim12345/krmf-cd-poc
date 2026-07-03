# K-RMF 기반 OSCAL `cd.json` 생성 RAG-Agent 계획서

## 1. 계획 목적

본 PoC의 목적은 K-RMF 기반 보안통제항목과 시스템/솔루션 구현 근거 문서를 활용하여 OSCAL Component Definition, 즉 `cd.json` 초안을 자동 생성하는 RAG-Agent 구조를 검증하는 것이다.

단순히 문서를 요약하는 것이 아니라, 보안문서에서 통제항목별 구현 근거를 추출하고 이를 Vector DB와 Graph DB에 구조화한 뒤, AI-Agent가 필요한 근거만 조회하여 OSCAL `component-definition` 형식의 `cd.json`을 생성하는 것을 목표로 한다.

---

## 2. 추진 배경

K-RMF 자동화 평가와 OSCAL 연계를 위해서는 보안통제항목, 컴포넌트, 구현 설명, 증적 문서 간의 관계가 구조화되어야 한다.

기존 방식처럼 문서 원문을 사람이 직접 검토하여 `cd.json`을 작성하면 다음 문제가 발생한다.

- 보안문서 형식이 PDF, HWP, DOCX, XLSX, HTML, XML, CSV, GPO/POL 등으로 다양하여 수작업 부담이 큼
- 통제항목과 구현 근거 간 연결을 사람이 일일이 판단해야 함
- 문서가 바뀔 때마다 기존 작성 내용을 다시 검토해야 함
- sLLM/LLM에 대용량 문서를 통째로 입력하는 방식은 현실적으로 불가능함
- Vector DB만으로는 통제항목, 컴포넌트, 증적 간 관계 추적에 한계가 있음

따라서 본 PoC는 원본 보안문서를 공통 `SecurityChunk`로 정규화하고, 이를 Vector DB와 Graph DB에 적재하여 `cd.json` 생성을 지원하는 구조로 설계한다.

---

## 3. 핵심 이슈

- 기존 Windows AC-2/AC-3 전용 정규화 스크립트만으로는 K-RMF, K-CCI, 보안정책, 시스템 명세서 등 다양한 자료로 확장하기 어려움
- 군/공공 보안자료는 파일 형식과 내부 구조가 다양하므로, 자료가 바뀔 때마다 별도 파서를 새로 만드는 방식은 부적절함
- 같은 `.xlsx`, `.pdf`, `.docx` 파일이라도 문서 유형에 따라 컬럼, 표, 문단 구조가 다를 수 있음
- `cd.json` 생성을 위해서는 단순 문서 검색이 아니라 `Component -> Control -> Evidence` 관계 추적이 필요함
- 최종 산출물은 OSCAL schema를 준수해야 하며, AI가 생성한 결과에 대한 검증 절차가 필요함

---

## 4. 해결 방향

본 PoC는 다음 방향으로 해결한다.

- 파일 형식별 Parser를 모듈화하여 입력 폴더만 넣으면 공통 `chunks.jsonl`이 생성되도록 구성
- 문서 유형별 차이는 코드에 직접 박지 않고 `configs/*.yaml` Profile로 관리
- 모든 Parser 출력은 공통 `SecurityChunk` 구조로 통일
- `chunks.jsonl`은 sLLM에 직접 넣지 않고 Vector DB / Graph DB 적재용 원천 데이터로 사용
- Vector DB는 의미 기반 근거 검색에 사용
- Graph DB는 K-RMF 통제항목, 컴포넌트, 구현 근거, 증적 문서 간 관계 추적에 사용
- AI-Agent는 Vector DB와 Graph DB에서 필요한 근거만 조회하여 OSCAL `cd.json` 초안을 생성
- 생성된 `cd.json`은 OSCAL schema 검증과 사람이 보는 검토 절차를 거쳐 보정

---

## 5. 목표 산출물

| 구분 | 산출물 | 설명 |
|---|---|---|
| 정규화 산출물 | `chunks.jsonl` | 보안문서에서 추출한 공통 SecurityChunk 목록 |
| 색인 산출물 | `chunk_index.csv` | 사람이 chunk 내용을 확인하기 위한 색인 |
| 실행 보고서 | `chunking_report.md` | 파싱 결과, 파일 형식별 chunk 수, 오류 여부 정리 |
| Parser 보고서 | `parser_run_report.json` | 어떤 파일을 어떤 Parser가 처리했는지 기록 |
| Graph 적재 산출물 | Neo4j node/edge 또는 Cypher | Component-Control-Evidence 관계 적재 |
| Vector 적재 산출물 | embedding index | 의미 기반 검색을 위한 Vector DB 인덱스 |
| 최종 산출물 | OSCAL `cd.json` | 대상 컴포넌트가 K-RMF 통제를 어떻게 구현하는지 표현한 Component Definition |
| 검증 산출물 | validation report | OSCAL schema, 필드 누락, 근거 연결 여부 검증 결과 |

---

## 6. 전체 처리 흐름

```text
보안문서 / 시스템 명세서 / 기준자료
        ↓
00_references/
        ↓
파일 형식별 Parser
        ↓
SecurityChunk
        ↓
chunks.jsonl
        ↓
Vector DB + Graph DB
        ↓
RAG-Agent
        ↓
OSCAL component-definition cd.json
        ↓
Schema 검증 + 전문가 검토
```

---

## 7. 시스템 구조

```text
00_references/
  ├─ krmf/
  ├─ kcci/
  ├─ oscal/
  ├─ security_policy/
  └─ windows_baseline/
        ↓
04_ingest/security_doc_pipeline/
  ├─ scripts/normalize.py
  ├─ configs/*.yaml
  ├─ src/models.py
  ├─ src/registry.py
  └─ src/parsers/
        ↓
03_data/
  ├─ components/
  ├─ controls/
  ├─ documents/
  └─ evidence/
        ↓
Vector DB / Neo4j Graph DB
        ↓
06_agent/
  ├─ chains/
  ├─ prompts/
  ├─ generator/
  └─ validators/
        ↓
07_outputs/
  ├─ cd_json/
  ├─ reports/
  └─ screenshots/
```

---

## 8. 데이터 처리 원칙

### 8.1 원본 자료 관리

원본 또는 범위 자료는 `00_references/<domain>/raw_total/` 또는 `raw_scoped/`에 둔다.

```text
00_references/<domain>/
├─ raw_total/
├─ raw_scoped/
├─ preprocessed/
├─ inventories/
└─ normalized/
```

### 8.2 정규화

각 문서는 파일 형식별 Parser를 통해 공통 `SecurityChunk`로 변환한다.

```text
PDF / HWP / DOCX / XLSX / HTML / CSV / XML / GPO
        ↓
파일 형식별 Parser
        ↓
SecurityChunk
        ↓
chunks.jsonl
```

### 8.3 DB 적재

`chunks.jsonl`은 최종 답변 생성을 위한 직접 입력이 아니라 DB 적재용 원천 데이터이다.

- Vector DB: 의미 기반 근거 검색
- Graph DB: 통제항목, 컴포넌트, 문서, 증적 간 관계 추적

---

## 9. Parser 및 Profile 전략

### 9.1 Parser

Parser는 파일 형식별로 분리한다.

| 파일 형식 | Parser |
|---|---|
| `.xlsx` | `xlsx_baseline.py` |
| `.htm`, `.html` | `gp_report_html.py` |
| `.csv` | `csv_parser.py` |
| `.inf` | `inf_security_template.py` |
| `.PolicyRules` | `policy_rules.py` |
| `registry.pol` | `registry_pol_stub.py` |
| `.xml`, `.json`, `.md`, `.txt`, `.cmtx` | `metadata_parsers.py` |
| `.pdf` | `pdf_parser.py` 추가 필요 |
| `.docx` | `docx_parser.py` 추가 필요 |
| `.hwp`, `.hwpx` | `hwp_parser.py`, `hwpx_parser.py` 추가 필요 |
| `.cfg`, `.conf` | `text_config_parser.py` 추가 필요 |

### 9.2 Profile

같은 파일 형식이라도 문서 유형에 따라 구조가 다르므로, 문서 유형별 설정은 Profile로 분리한다.

예시:

```text
configs/
├─ default.yaml
├─ windows_server_ac2_ac3.yaml
├─ krmf_catalog.yaml
├─ kcci_checklist.yaml
├─ security_policy.yaml
└─ component_spec.yaml
```

Profile에는 다음 정보를 둔다.

- source document ID
- component 후보
- control 후보
- parser 옵션
- chunking 기준
- 문서 유형
- evidence type
- control mapping rule

---

## 10. Graph DB 설계 방향

Graph DB는 `cd.json` 생성을 위한 관계 추적에 사용한다.

주요 노드 후보:

| 노드 | 의미 |
|---|---|
| `Component` | 시스템, 솔루션, 장비, 소프트웨어 등 CD.json 생성 대상 |
| `KRMFControl` | K-RMF 보안통제항목 |
| `ControlPart` | 통제항목의 세부 문장 또는 요구사항 |
| `SecurityChunk` | 문서에서 추출한 근거 chunk |
| `SourceDocument` | 원본 문서 |
| `Evidence` | 통제 구현을 뒷받침하는 증적 |
| `Finding` | 향후 평가결과 또는 미흡사항 |
| `PoamItem` | 향후 조치계획 항목 |

주요 관계 후보:

| 관계 | 의미 |
|---|---|
| `IMPLEMENTS` | Component가 특정 K-RMF Control을 구현 |
| `EVIDENCED_BY` | 구현 내용이 특정 증적 chunk로 뒷받침됨 |
| `FROM_DOCUMENT` | chunk가 특정 원본 문서에서 추출됨 |
| `HAS_PART` | 통제항목이 세부 요구사항을 포함 |
| `RELATED_TO` | 문서, 통제항목, 컴포넌트 간 후보 관계 |
| `HAS_FINDING` | 평가결과에서 발견된 미흡사항 연결 |
| `HAS_REMEDIATION` | 미흡사항에 대한 조치계획 연결 |

---

## 11. RAG-Agent 역할

RAG-Agent는 단순 질의응답용이 아니라 `cd.json` 생성을 위한 구조화 Agent로 설계한다.

주요 역할:

- 대상 Component 식별
- 관련 K-RMF Control 조회
- Control별 구현 근거 chunk 검색
- Vector DB에서 의미적으로 관련된 문서 근거 검색
- Graph DB에서 Component-Control-Evidence 관계 확인
- 근거를 바탕으로 OSCAL `implemented-requirement` 초안 생성
- 생성된 `cd.json`의 필수 필드 누락 여부 검증
- 근거 없는 구현 설명을 표시하거나 제외

---

## 12. `cd.json` 생성 대상 구조

최종 생성 대상은 OSCAL Component Definition이다.

주요 생성 항목:

| OSCAL 필드 | 생성 기준 |
|---|---|
| `component-definition.metadata` | 문서명, 생성일, 버전, 작성 주체 |
| `components[].uuid` | 대상 컴포넌트 고유 식별자 |
| `components[].title` | 시스템/솔루션/장비명 |
| `components[].description` | 컴포넌트 설명 |
| `components[].control-implementations` | K-RMF Profile 또는 Control set 기준 |
| `implemented-requirements[].control-id` | K-RMF 통제항목 ID |
| `implemented-requirements[].description` | 근거 chunk를 기반으로 생성한 구현 설명 |
| `implemented-requirements[].statements` | 세부 요구사항별 구현 설명 |
| `props`, `links`, `remarks` | 근거 문서, 내부 참조, 검토 메모 등 |

---

## 13. 단계별 추진 계획

### 1단계. 기준 구조 정리

- 프로젝트 디렉터리 구조 정리
- GitHub 관리 기준 수립
- 가상환경 및 requirements 구성
- 대용량 원본/실행 결과물 제외 기준 정리

### 2단계. 문서 정규화 파이프라인 구축

- 범용 `normalize.py` 작성
- 파일 형식별 Parser 구현
- Profile 기반 실행 구조 구성
- Windows Server AC-2/AC-3 샘플로 `chunks.jsonl` 생성 검증

### 3단계. K-RMF/OSCAL 기준자료 구조화

- K-RMF Catalog 구조화
- K-RMF Profile 구성
- K-CCI 점검 기준과 K-RMF Control 매핑
- OSCAL schema 및 sample 정리

### 4단계. Vector DB / Graph DB 적재

- `chunks.jsonl` 기반 Vector DB 적재
- Component-Control-Evidence Graph 모델 설계
- Neo4j 적재 쿼리 작성
- Graph RAG 조회 쿼리 검증

### 5단계. RAG-Agent 구현

- 검색 chain 구성
- Control별 근거 검색 prompt 작성
- `implemented-requirement` 생성 prompt 작성
- 근거 없는 생성 내용 필터링
- `cd.json` 초안 생성

### 6단계. 검증 및 보정

- OSCAL schema validation
- 필수 필드 누락 검증
- Control별 evidence 연결 여부 검증
- 전문가 검토용 report 생성
- PoC 결과 문서화

---

## 14. 현재 PoC에서 검증할 사항

| 검증 항목 | 확인 방법 |
|---|---|
| 입력 폴더만으로 정규화가 되는가 | `normalize.py --input ... --output ... --profile ...` 실행 |
| 파일 형식별 Parser가 자동 선택되는가 | `parser_run_report.json` 확인 |
| `chunks.jsonl`이 정상 생성되는가 | JSONL line count 및 JSON parse 확인 |
| chunk에 원본 추적 정보가 있는가 | `source_file`, `source_doc_id`, `parser_name` 확인 |
| Control 후보가 붙는가 | `control_candidates` 확인 |
| Vector DB 적재 필드가 충분한가 | `embedding_text`, `metadata` 확인 |
| Graph DB 관계화가 가능한가 | `component_candidates`, `control_candidates`, `source_file` 확인 |
| Agent 입력으로 쓸 근거 검색이 가능한가 | Control별 chunk 검색 테스트 |
| `cd.json` 필수 필드를 채울 수 있는가 | generated CD 초안과 OSCAL schema 비교 |
| 전문가 검토가 가능한가 | 근거 chunk와 생성 문장 간 traceability 확인 |

---

## 15. PoC 범위

### 포함

- Windows Server AC-2/AC-3 샘플 기반 정규화 검증
- 파일 형식별 Parser 구조 검증
- `SecurityChunk -> chunks.jsonl` 생성
- Vector DB / Graph DB 적재 전 구조 설계
- RAG-Agent를 통한 `cd.json` 초안 생성 구조 설계
- OSCAL Component Definition 생성에 필요한 필드 정의

### 제외 또는 후속 과제

- 전체 K-RMF 761개 통제항목 완전 자동화
- 전체 군 내부 문서 자동 파싱
- SCAP DS / XCCDF / OVAL 완전 자동 생성
- 운영 환경 배포
- 전문인력 검토 없는 완전 자동 승인

---

## 16. 최종 목표

최종 목표는 특정 샘플 문서 하나를 처리하는 것이 아니다.

본 PoC의 최종 목표는 다음 흐름을 검증하는 것이다.

```text
보안문서 / 시스템 명세서 / 기준자료
        ↓
SecurityChunk 정규화
        ↓
Vector DB + Graph DB
        ↓
RAG-Agent
        ↓
OSCAL cd.json 초안 생성
        ↓
Schema 검증 + 전문가 검토
```

이를 통해 K-RMF 기반 시스템/솔루션의 보안통제 구현 내용을 OSCAL Component Definition으로 반자동 생성하고, 향후 SSP, AP, AR, POA&M, SCAP 연계 자동화로 확장할 수 있는 기반을 마련한다.
