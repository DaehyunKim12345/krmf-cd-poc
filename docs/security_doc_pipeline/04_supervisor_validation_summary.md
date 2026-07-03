# 사수 확인용 요약

## 제가 이해한 방향

- 보안문서는 PDF, HWP, DOCX, XLSX, HTML, XML, CSV, INF, POL, CFG 등 형식이 다양할 수 있다.
- 파일 형식별 parser는 각각 필요하다.
- 다만 최종 결과는 공통 `SecurityChunk` / `chunks.jsonl` 구조로 통일해야 한다.
- `chunks.jsonl`은 sLLM에 통째로 넣는 파일이 아니라 Vector DB와 Graph DB에 넣는 지식 저장소 원천 데이터이다.
- Agent는 질문이 생길 때마다 Vector DB/Graph DB에서 필요한 chunk만 찾아 sLLM에 넣는다.

## 현재 작업의 의미

- Windows Server AC-2/AC-3 자료는 단순 처리 대상이 아니라 공통 파서 프레임워크 검증용 샘플이다.
- 이 구조가 검증되면 동일한 방식으로 K-RMF, N2SF, K-CCI, 보안운영지침, 장비 설정파일에도 확장할 수 있다.

## 확인받고 싶은 질문

1. 파일 형식별 parser를 두되, 최종 출력은 공통 `chunks.jsonl`로 통일하는 방향이 맞는지?
2. `chunks.jsonl`을 Vector DB와 Graph DB의 공통 입력으로 쓰는 방향이 맞는지?
3. 실제 군 내부자료는 외부 LLM이 아니라 내부망 sLLM/로컬 DB로 같은 파이프라인을 구동하는 방향이 맞는지?
4. 공개자료인 Windows Server Security Baseline으로 parser/청킹/DB화 구조를 먼저 검증하는 접근이 맞는지?
