# 작업의 의미

## 핵심

이번 작업은 Windows Server AC-2/AC-3만 처리하는 것이 목적이 아니다.

정확한 의미는 다음과 같다.

```text
Windows Server AC-2/AC-3 자료를 샘플로 삼아,
파일 형식별 Parser → 공통 SecurityChunk → chunks.jsonl
로 이어지는 보안문서 처리 표준 체계를 검증하는 작업
```

## 성공 시 확장 가능성

| 현재 검증 대상 | 확장 가능한 대상 |
|---|---|
| XLSX Security Baseline | K-CCI 점검표, DB/OS 보안 점검표, 계정/권한 관리대장 |
| HTML GPO Report | 보안솔루션 리포트, 설정 점검 HTML 리포트 |
| CSV Audit/Traceability | 진단 결과 CSV, 로그 추출 CSV, 취약점 목록 CSV |
| INF Security Template | Windows GPO/SecEdit 정책 자료 |
| PolicyRules XML | 정책 비교/기준선 규칙 파일 |

## 핵심 원칙

- 문서 형식별 parser는 다르다.
- 최종 출력은 `SecurityChunk`로 통일한다.
- `chunks.jsonl`은 Vector DB와 Graph DB의 공통 입력이다.
- sLLM은 전체 문서를 한 번에 읽지 않고, DB에서 검색된 일부 chunk만 읽는다.
