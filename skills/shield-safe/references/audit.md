# Unified review · 통합 검토

Use `--baseline` to require Gitleaks, OSV-Scanner and production evidence even when no stack is recognized. Local discovery still runs. Missing inputs remain unverified. A clean imported scanner report does not prove it covered this project or commit. Check provenance and scope separately.

`--baseline`은 프로젝트 종류를 인식하지 못해도 비밀정보·의존성 검사 결과와 운영 증빙을 요구합니다. 로컬 탐지는 그대로 실행합니다. 자료가 없으면 미확인으로 남습니다. 탐지 결과가 비어 있어도 대상 프로젝트와 커밋이 일치하는지 직접 확인하세요.

Run from a trusted installation, outside an untrusted target. Supply an absolute application root or a relative path without parent traversal. Use a stable snapshot. No recursive search, repository commands, .env, user home discovery, automatic policy loading or network requests. Use one run per app in a monorepo.

신뢰하는 설치본에서 변경되지 않는 앱 루트를 지정하세요. 상위 경로 이동 없이 절대 경로나 하위 폴더를 사용합니다. 재귀 검색, 프로젝트 명령 실행, .env 및 사용자 홈 검색, 자동 정책 로드, 네트워크 호출은 하지 않습니다. 모노레포는 앱별로 실행하세요.

## Selection · 선택 기준

- Next.js, Supabase, Vercel configuration files and selected package.json dependencies (next, @supabase/supabase-js, @vercel/node). package.json and selected lockfiles request an OSV report.
- Dockerfile, compose.yaml, compose.yml, docker-compose.yaml or docker-compose.yml. YAML is only a marker. Supply rendered compose.json separately.
- .codex/config.toml, .claude/settings.json, .mcp.json, .gemini/settings.json. No home directory lookup. Use agents.py separately for detailed agent baselines.
- A root without supported markers is incomplete. If production evidence is missing, the report cannot be complete.

웹 설정 파일, 주요 의존성, Dockerfile, Compose 파일명과 프로젝트별 에이전트 설정을 식별합니다. Compose YAML은 실행하거나 변환하지 않습니다. OSV 입력이 없으면 의존성 검토 공백으로 기록합니다. 지원 표식 또는 운영 증빙이 없으면 통과 처리하지 않습니다.

## Private inputs · 비공개 자료

--inputs points to an operator-selected directory of fixed names. Never use untrusted project defaults. Keep exports outside source control. No credentials or raw files in the conversation. Restrict the directory to the operator.

|Name|Input / 입력|
|---|---|
|evidence.json|[Release manifest](evidence.md) matching --project / 동일 프로젝트의 운영 증빙|
|gitleaks.json, osv.json|[Existing native reports](findings.md), one per tool. Exact duplicate IDs are grouped. / 도구별 한 파일, 동일한 ID는 통합|
|compose.json, inspect.json, aws.json, azure.json, gcs.json|[Snapshots](infra.md) / 담당자가 제공한 JSON|
|hosted.json|[hosted.py --json](hosted.md) export. Always requires review of freshness and scope. / 조회 시각과 대상은 별도 확인|

Optional signature checks require a trusted system OpenSSH. --signed-ledger FILE --ledger-key PUBLIC_KEY --project N verifies the signed scanner ledger and recalculates the latest recurrence state. For append-only comparison use integrity.py --previous separately. --skill DIR --manifest FILE --skill-key PUBLIC_KEY --source SOURCE verifies one installed Skill. Use a trusted external public key and the exact source described in [the provenance guide](agents.md). Neither verification is triggered by project files. Unsigned reports are declarations. The combined report is not signed.

선택적 서명 검증은 운영체제의 OpenSSH를 사용합니다. 서명 이력은 --signed-ledger와 --ledger-key로 검증합니다. 이력의 연속성은 integrity.py --previous로 별도 확인하세요. 설치 Skill은 --skill, --manifest, --skill-key, --source 네 인수를 함께 전달하세요. 프로젝트 파일만으로 서명 검증기를 실행하지 않습니다. 통합 보고서 자체에는 서명이 없습니다.

## Policy · 정책

Only explicitly supply an independently approved JSON file. All four fields are required. project is an integer 1–99999999 equal to --project. required adds checks and never disables detected checks. priority changes sorting within status, never the outcome. Allowed modules are next, supabase, vercel, dockerfile, compose, inspect, aws, azure, gcs, codex, claude, mcp, gemini, evidence, hosted, gitleaks, osv, signed, skill.

```json
{
  "project": 7,
  "required": ["evidence", "gitleaks", "osv", "aws"],
  "priority": {"aws": "HIGH", "next": "MEDIUM"},
  "exceptions": [
    {"id":"ACCESS01","ref":"E-4","owner":"O-7","reason":"deferred","expires":"2024-01-31"}
  ]
}
```

Exceptions apply only to a FAIL in the manual control catalog with the same evidence ref. Allowed reasons are mitigated, deferred and risk_accepted. Store real justification, approval and compensating measures in a private register. Expiration is inclusive through the UTC date. Active exceptions remain FAIL, never exit 0. Expired exceptions block. Stale or unmatched entries trigger review. No exception can hide a scanner, runtime or parser failure.

프로젝트 숫자 ID를 맞추고 승인된 별도 정책만 사용하세요. required는 검사 항목을 추가합니다. priority는 같은 상태 안에서 HIGH, MEDIUM, LOW 순서를 조정합니다. 예외는 증빙 번호까지 일치하는 수동 통제 FAIL에만 적용합니다. 사유 코드, 담당자 번호와 UTC 만료일이 필요합니다. 실제 승인과 보완 조치는 비공개 대장에 남기세요. 만료 당일까지 유효하며 실패 기록은 유지합니다. 만료 또는 불일치 시 자동 통과하지 않습니다.

## Comparison · 이전 보고서

Use --format json and save to a private UTF-8 file, then supply it with --previous and the same explicit --project. Keep scope and ordering constant. Comparison uses stable control IDs, scanner identity hashes and ordinal IDs for MCP and container records. Reordering inputs can invalidate comparisons. Missing prior checks create unresolved history markers. New PASS values indicate reported improvements only. A previous evidence FAIL requires a different evidence ID to become PASS. The comparison file is not authenticated. Check dates and original evidence independently.

--format json으로 저장한 직전 자료를 --previous와 같은 --project 번호로 지정합니다. 동일한 범위와 순서를 유지하세요. MCP와 컨테이너는 순번 기반이므로 재정렬 시 결과가 달라질 수 있습니다. 이전 항목 누락은 이력 공백으로 남깁니다. 개선은 관측된 상태 변화이며 수정 완료 인증이 아닙니다. 제출한 이전 보고서의 진위와 날짜는 담당자가 검토하세요.

Exit 0 REVIEW_COMPLETE, 1 HOLD, 2 invalid input or module ERROR (takes precedence), 3 INCOMPLETE, 4 ACCEPTED_RISK. Never deploy automatically from this result. Input limits include 1 MiB for policy and package metadata, 8 MiB for previous reports, 1,000 distinct alerts per scanner and 5,000 rows total. Standalone module limits also apply.
