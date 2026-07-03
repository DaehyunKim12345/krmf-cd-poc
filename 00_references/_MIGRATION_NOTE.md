# Folder Migration Note

기존 폴더명이 서로 달랐던 구조를 아래 표준 구조로 통일했습니다.

```text
00_references/<domain>/
├─ raw_total/
├─ raw_scoped/
├─ preprocessed/
├─ inventories/
└─ normalized/
```

## Windows baseline scope

기존:

- `raw_ac2-3/`
- `preprocessed_ac2-3/`
- `normalized/`

변경:

- `raw_scoped/ac2_ac3/`
- `preprocessed/ac2_ac3/`
- `inventories/ac2_ac3/`
- `normalized/ac2_ac3/`

이 구조를 쓰면 향후 AC-1, AC-2~3, K-CCI, K-RMF 등 범위가 늘어나도 같은 패턴으로 관리할 수 있습니다.
