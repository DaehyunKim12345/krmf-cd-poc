# Windows Server 2022 Security Baseline - AC-2 / AC-3 Extracted Subset

## 목적

이 압축파일은 원본 `Windows Server 2022 Security Baseline` 전체에서 **K-RMF AC-2(계정관리)** 및 **AC-3(접근권한 부여)** 와 관련된 항목만 추린 PoC용 `extracted` 자료입니다.

원본 전체는 `raw/`에 보관하고, 이 파일은 아래 위치에 넣는 것을 전제로 합니다.

```text
00_references/windows_baseline/extracted/
└─ Windows_Server_2022_AC2_AC3_Security_Baseline_extracted.zip
```

## 포함 범위

- AC-2 계정관리
  - Account Lockout
  - Password Policy
  - Account Logon / Account Management audit
  - Local account, guest, credentials, LAPS 관련 설정

- AC-3 접근권한 부여
  - User Rights Assignment
  - Network access
  - Interactive logon
  - Remote Desktop logon
  - User Account Control
  - 권한 상승/관리자 권한 관련 설정

## 제외 범위

- AC-1은 제외했습니다.
  - 이유: AC-1은 접근통제 정책 및 절차 통제로, Windows 기술 기준선보다는 보안운영지침/계정관리지침/접근권한 관리지침에서 추출해야 합니다.

- Defender, Firewall, Edge, IE, Credential Guard 등 AC-2/AC-3 범위 밖의 기준선은 제외했습니다.

## 산출물 구성

```text
Documentation/
  FINAL-MS Security Baseline Windows Server 2022_AC2_AC3.xlsx
  MSFT-WS2022-FINAL_AC2_AC3.PolicyRules

GP Reports/
  MSFT Windows Server 2022 - Member Server_AC2_AC3.htm
  MSFT Windows Server 2022 - Domain Controller_AC2_AC3.htm
  MSFT Windows Server 2022 - Domain Security_AC2_AC3.htm
  MSFT Windows Server 2022 - AC2_AC3 Combined.htm

GPOs/
  Member_Server_AC2_AC3/
  Domain_Controller_AC2_AC3/
  Domain_Security_AC2_AC3/

extraction_manifest.json
```

## 추출 결과

- 전체 추출 항목: 81
- AC-2 관련 항목: 28
- AC-3 관련 항목: 53
- Security Template 항목: 50
- Advanced Auditing 항목: 21
- Computer 정책 항목: 10
- PolicyRules 필터 항목: 17

## 주의

이 자료는 PoC용 `extracted` 데이터입니다. Microsoft 공식 전체 기준선이 아니라, 원본 기준선에서 AC-2/AC-3 범위만 추린 축소본입니다.
