# 이슈 및 해결방안 / 검증 항목 정리

## 1. 현재 이슈

- 기존 `normalize_windows_server_ac2_ac3.py`는 Windows Server 2022 AC-2/AC-3 전용 실행 스크립트였음.
- 이 구조만 유지하면 K-CCI, K-RMF, 보안운영지침, PDF/HWP/DOCX 등 다른 문서가 들어올 때마다 별도 normalize 스크립트를 새로 만들어야 함.
- 군 내부 자료는 파일 형식과 문서 양식이 매우 다양할 가능성이 높음.
- 매번 LLM에게 새 파서를 만들게 하는 방식은 PoC 자동화 방향과 맞지 않음.
- 필요한 것은 특정 문서 전용 스크립트가 아니라, 입력 폴더를 넣으면 등록된 Parser들이 자동으로 동작해 `chunks.jsonl`을 생성하는 범용 정규화기임.

## 2. 해결방안

- `normalize.py`를 범용 실행기로 작성함.
- `--input`, `--output`, `--profile`만 주면 특정 폴더의 파일들을 자동 탐색하도록 구성함.
- 파일 형식별 Parser는 `src/parsers/` 하위에 독립적으로 배치함.
- `ParserRegistry`가 파일 확장자/파일명을 보고 적절한 Parser를 자동 선택함.
- 모든 Parser의 출력은 공통 `SecurityChunk`로 통일함.
- 여러 `SecurityChunk`를 모아 최종 `chunks.jsonl`을 생성함.
- 문서별 차이는 코드 수정이 아니라 `configs/*.yaml` profile로 조정함.
- 기존 `normalize_windows_server_ac2_ac3.py`는 호환용 wrapper로 유지함.

## 3. 구조적 의미

- 한 번 Parser를 구현해두면 동일한 파일 형식은 반복 처리 가능함.
- 새로운 파일 형식이 등장할 때만 Parser를 추가하면 됨.
- 같은 파일 형식이더라도 컬럼/문서 구조가 다르면 profile 설정으로 보정함.
- 운영 단계에서는 LLM이 매번 필요한 것이 아니라, 이미 준비된 Parser/Profile을 반복 실행하는 구조가 됨.

## 4. 검증 방법

### 4.1 범용 normalize.py 실행 검증

```powershell
python 04_ingest/security_doc_pipeline/scripts/normalize.py `
  --input 00_references/windows_baseline/raw_scoped/ac2_ac3/Windows_Server_2022_AC2_AC3_Security_Baseline_extracted `
  --output temp/test_normalized_ac2_ac3 `
  --profile 04_ingest/security_doc_pipeline/configs/windows_server_ac2_ac3.yaml
```

검증 기준:

- `temp/test_normalized_ac2_ac3/chunks.jsonl` 생성 여부 확인
- `temp/test_normalized_ac2_ac3/chunks.json` 생성 여부 확인
- `temp/test_normalized_ac2_ac3/chunk_index.csv` 생성 여부 확인
- `temp/test_normalized_ac2_ac3/chunking_report.md` 생성 여부 확인
- 터미널에 `Generated N chunks` 출력 여부 확인

### 4.2 기존 wrapper 실행 검증

```powershell
python 04_ingest/security_doc_pipeline/scripts/normalize_windows_server_ac2_ac3.py `
  --input 00_references/windows_baseline/raw_scoped/ac2_ac3/Windows_Server_2022_AC2_AC3_Security_Baseline_extracted `
  --output temp/test_windows_wrapper_ac2_ac3
```

검증 기준:

- wrapper 실행 결과도 `chunks.jsonl`을 생성해야 함.
- 범용 `normalize.py` 결과와 chunk 수가 유사해야 함.

### 4.3 JSONL 유효성 검증

```powershell
python -c "import json, pathlib; p=pathlib.Path('temp/test_normalized_ac2_ac3/chunks.jsonl'); rows=[json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]; print(len(rows)); print(rows[0].keys())"
```

검증 기준:

- JSON decode 오류가 없어야 함.
- chunk 개수가 0보다 커야 함.
- 각 row에 `chunk_id`, `source_file`, `source_format`, `text`, `parser_name`이 있어야 함.

### 4.4 Parser 적용 여부 검증

`chunk_index.csv`에서 `parser_name` 컬럼을 확인함.

검증 기준:

- `XlsxBaselineParser`
- `GpReportHtmlParser`
- `CsvParser`
- `SecurityTemplateInfParser`
- `PolicyRulesParser`
- `RegistryPolPointerParser`
- `MetadataParser`

위 Parser 중 입력 폴더에 존재하는 파일 형식에 해당하는 Parser가 실제로 사용되어야 함.

### 4.5 다음 단계 검증

- `chunks.jsonl`이 생성되면 Vector DB 적재 입력으로 사용 가능함.
- `chunk_id`, `source_file`, `control_candidates`, `component_candidates`를 이용해 Graph DB 적재 입력으로 사용 가능함.
- 따라서 normalize 검증 이후 다음 단계는 Vector DB loader와 Neo4j loader 구현임.
