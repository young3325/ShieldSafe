# Scanner ledger · 검사 결과 이력

Use Python 3.11+ on a stable private local snapshot. Supply completed native JSON exports only. Do not paste raw reports into chat. Use a new project number for each environment or change of scan scope. Project and release are integers 1–99999999. Release must increase. Keep paths, versions of scan rules and coverage comparable.

신뢰하는 비공개 로컬 폴더에서 완료된 검사의 기본 JSON만 사용하세요. 원본을 대화에 붙여 넣지 마세요. 환경 또는 범위가 달라지면 별도 프로젝트 번호를 쓰세요. 프로젝트와 릴리스는 1~99999999 정수이며 릴리스는 증가해야 합니다. 경로 기준, 검사 규칙과 범위가 같은지 확인하세요.

## Matching · 중복 기준

- [Gitleaks](https://github.com/gitleaks/gitleaks/blob/master/report/finding.go) JSON array. RuleID, File, Commit (default empty), StartLine, StartColumn, EndLine and EndColumn (optional coordinates default to zero). First occurrence index = report.row.
- [OSV-Scanner](https://github.com/google/osv-scanner/blob/main/pkg/models/results.go) JSON results[].packages[].vulnerabilities[]. Identity uses source.path, package.ecosystem, package.name, package.version and vulnerability id. First index = report.result.package.vulnerability.
- All indexes start at 1 per tool. The ID uses 128 bits of SHA-256 over the identity fields with a tool prefix. Only exact identities merge. Missing columns can merge distinct alerts at one location. Moved lines, different commits, versions, paths and advisory aliases can create separate IDs. SARIF, package inventories, license issues, generic findings and commit-only packages without version metadata are outside scope.

Gitleaks는 규칙·파일·커밋·시작 및 종료 위치, OSV는 출처 경로·생태계·패키지·버전·취약점 ID가 같은 경우에만 합칩니다. 순번은 도구별로 1부터 시작합니다. Gitleaks는 보고서.행, OSV는 보고서.결과.패키지.취약점 순서로 첫 원본을 찾습니다. 열 정보가 없으면 같은 위치의 항목이 합쳐질 수 있습니다. 줄 이동·버전 변경·별칭은 새 항목이 될 수 있습니다. SARIF, 라이선스, 일반 경고, 버전 없는 커밋 기반 항목은 지원 범위 밖입니다.

## Recording a fix · 수정 확인

Use --json to save a new snapshot each time. --previous accepts the prior JSON output only. Never redirect output over the input. For a reviewed fix, pass --confirm followed by the complete finding ID, an equals sign and a private evidence number. Use an existing prior alert, its tool's current report without that ID, and a fresh E-number for this finding. Keep the actual evidence and owner in a separate register. For secrets verify revocation or rotation separately. A historical Git alert can remain visible after rotation and cannot be closed by this CLI while still present.

매번 --json으로 새 파일을 저장하고 --previous에 직전 JSON을 지정하세요. 입력 파일을 덮어쓰지 마세요. 기존 항목이 같은 도구의 이번 보고서에 없고 담당자가 조치를 확인했을 때만 --confirm 전체ID=E-번호를 사용하세요. 해당 항목에 처음 쓰는 번호여야 합니다. 담당자와 증빙은 별도 대장에 보관하세요. 유출 키는 폐기·교체 여부를 따로 검증하세요. Git 이력에 계속 탐지되는 항목은 키 교체 후에도 이 도구에서 종료할 수 없습니다.

Synthetic R2 example using the supplied R1 snapshot / 제공된 합성 예시의 R2 확인 명령

```sh
python -I skills/shield-safe/scripts/findings.py --project 7 --release 2 --previous examples/scans/r1.json --gitleaks examples/scans/empty-gitleaks.json --osv examples/scans/osv.json --confirm gitleaks-8182e175f62d19921deac26315eb21a2=E-71 --json
```

|State|Meaning / 의미|
|---|---|
|NEW / OPEN|First seen / still present · 최초 / 지속|
|ABSENT / UNVERIFIED|Missing from submitted report / tool omitted · 미탐지 / 도구 결과 없음|
|CONFIRMED / CLOSED|Operator confirmed this release / prior confirmation retained · 이번 확인 / 과거 확인 유지|
|RETURNED / REOPENED|Seen after gap / after confirmed fix · 미확인 뒤 다시 탐지 / 수정 확인 후 재발|

Max 16 MiB per file, 32 reports per tool, 25,000 raw alerts per run, 500 releases and 25,000 unique observations plus confirmations across history. Start a separate archived series before reaching limits. Duplicate JSON keys and unsupported inputs may cause rejection. Only the fields needed for matching are checked. No verification of completeness, authenticity, ownership or signatures. Files may contain sensitive information. Pseudonymous IDs can be correlated. The ledger is editable and must be access controlled. No release certification.

파일당 16 MiB, 도구당 32개, 실행당 입력 25,000건, 이력 500개 릴리스 및 누적 고유 관측·확인 기록 25,000건 제한입니다. 한도 전에 기존 이력을 보관하고 새 시리즈를 시작하세요. 매칭에 필요한 필드만 검사합니다. 완전성·진위·소유자·서명을 검증하지 않습니다. ID는 서로 연관 지을 수 있고 이력은 편집 가능하므로 접근을 제한하세요.
