# Parser Inventory

| 우선순위 | 파일 형식 | Parser | 현재 상태 | 의미 |
|---:|---|---|---|---|
| 1 | XLSX | `XlsxBaselineParser` | 구현 | 정책명/경로/권장값/설명을 정책 설정 단위 chunk로 변환 |
| 2 | HTML/HTM | `GpReportHtmlParser` | 기본 구현 | GPO HTML 리포트에서 보안 정책 행 추출 |
| 3 | CSV | `CsvParser` | 구현 | audit.csv, traceability.csv를 행 단위 chunk로 변환 |
| 3 | INF | `SecurityTemplateInfParser` | 구현 | GptTmpl.inf의 System Access/Privilege Rights 설정값 추출 |
| 4 | PolicyRules | `PolicyRulesParser` | 구현 | Policy Analyzer XML 규칙을 Registry policy rule chunk로 변환 |
| 5 | POL | `RegistryPolParserStub` | Stub | registry.pol은 LGPO/PolicyAnalyzer 연동 필요 |
| 5 | CMTX | `GpoCommentParser` | 기본 구현 | GPO comment를 보조 설명 chunk로 변환 |
| 6 | XML/JSON/MD | Metadata parsers | 기본 구현 | 메타데이터/범위 설명을 source metadata chunk로 보존 |

## 설계 원칙

모든 parser는 최종적으로 `list[SecurityChunk]`만 반환해야 한다.
