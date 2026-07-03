# Windows Baseline Reference Area

표준 구조는 아래와 같습니다.

```text
windows_baseline/
├─ raw_total/              # Microsoft 보안 기준선 전체 원본 패키지
├─ raw_scoped/             # PoC 범위별 축소 원본
│  └─ ac2_ac3/
├─ preprocessed/           # 파싱 보조 중간 산출물
│  └─ ac2_ac3/
├─ inventories/            # 파일 목록/파서 계획
│  └─ ac2_ac3/
└─ normalized/             # DB 적재용 공통 SecurityChunk 산출물
   └─ ac2_ac3/
```

`raw_scoped/ac2_ac3`의 원본 자료를 `04_ingest`의 parser로 처리하면 `normalized/ac2_ac3/chunks.jsonl`이 생성됩니다.
