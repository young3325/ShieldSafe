# ShieldSafe

[English](README.md) · [한국어](README.ko.md) · [Apache-2.0](LICENSE) · v1.0.0-rc.1

**배포 전 보안 점검 기록을 바탕으로 해결할 문제와 확인이 필요한 항목을 정리합니다.**

ShieldSafe는 소규모 웹 개발팀을 위한 Agent Skill과 Python CLI입니다. 공통 웹 보안, Next.js, Supabase, Vercel 관련 33개 항목을 다룹니다. 배포 보류 여부, 수정 우선순위, 확인한 내용, 미확인 항목, 수정 후 재검증 결과를 한 보고서에서 확인할 수 있습니다.

## v1.0.0-rc.1 배포 검증

**초기 로컬 빌드에는 공식 서명이 없습니다.** 배포자 확인, 운영체제별 시험과 외부 검토가 끝날 때까지 출시 후보로 취급하세요. [검증 안내](skills/shield-safe/references/release.md)에 공개키 지문 대조, 폐기 목록 관리, OpenSSH 검증 방법을 정리했습니다. v1 명세에는 배포 ZIP 두 개와 CycloneDX 1.6 SBOM이 포함됩니다. 검증 프로그램은 신뢰하는 별도 경로에서 확보하세요.

검토한 소스에서 새 폴더로 빌드하세요. 다른 폴더에 다시 빌드하고 출력된 명세 SHA-256을 비교합니다. release-files.txt에 지정한 텍스트를 UTF-8과 LF로 정리하고 ZIP의 시각과 권한을 고정해 무압축으로 묶습니다. SBOM에는 배포 파일과 ZIP 두 개가 기록됩니다. Python, 운영체제의 OpenSSH, 에이전트와 외부 검사기는 사용 환경에서 별도로 제공합니다.

```powershell
python -I -B tools/build.py dist/v1.0.0-rc.1
python -I -B tests/evaluate.py tests/cloud.json
python -I -B -m unittest discover -s tests -v
```

[공개 절차](PUBLISH.ko.md) · [검증 기록](VALIDATION.md) · [외부 평가 방법](CONTRIBUTING.md) · [비공개 신고](SECURITY.md)

## 한 번에 프로젝트 검토하기

v0.1~v0.9을 포함한 누적 버전입니다. Python 3.11 이상으로 신뢰하는 배포본에서 실행하세요. 첫 명령은 프로젝트만, 두 번째는 승인한 자료·정책까지 검토합니다. examples/app을 실제 앱 루트로 바꾸세요.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --lang ko
python -I -B skills/shield-safe/scripts/audit.py examples/app --project 7 --inputs examples/audit/inputs --policy examples/audit/policy.json --lang ko --format html > report.html
```

첫 예시는 운영 증빙이 없어 종료 코드 3, 두 번째는 만료된 예외로 배포 보류 1입니다. 0은 선택 범위 검토 완료, 2는 오류, 4는 위험 수용 기록이 있는 검토입니다. 배포 승인은 별도입니다.

- 파일명과 의존성으로 웹·Docker·AI 설정 검사를 선택합니다. 클라우드와 스캐너는 명시한 입력 폴더의 내보내기 파일로 검토합니다. 자동 네트워크 접속이나 도구 설치는 없습니다.
- --format md, html, json으로 출력합니다. JSON을 비공개로 저장한 뒤 --previous와 같은 프로젝트 번호로 비교하세요. PowerShell 7.4 이상 또는 Bash의 UTF-8 출력을 권장합니다.
- 정책은 필수 검사와 우선순위를 정합니다. 담당자·증빙·사유·만료일이 있는 위험 수용 기록도 원래 실패 상태를 유지합니다. 프로젝트가 제공하는 정책은 직접 검토 없이 사용하지 마세요.
- 보고서는 원본 대신 정해진 항목과 가명 ID를 포함합니다. 결과도 비공개로 보관하세요. Skill 실행은 OS 격리를 대신하지 않습니다.

[예시 보고서](examples/audit/report-ko.html) · [통합 사용법 및 정책](skills/shield-safe/references/audit.md) · [보안 검토](SECURITY.md) · [테스트](VALIDATION.md)

## Docker와 클라우드 저장소 검증


Dockerfile, Docker Compose의 정규화된 JSON, 컨테이너 inspect JSON을 읽어 실행 사용자·특권 모드·파일 시스템·권한·호스트 공유 등을 검토합니다. AWS S3 공개 차단, Azure Storage의 전송 보안과 익명 접근, Google Cloud Storage 공개 방지 및 버킷 단위 접근 제어를 확인합니다. Python 3.11 이상, 별도 패키지 없이 동작합니다.

```sh
python -I -B skills/shield-safe/scripts/infra.py dockerfile examples/infra/Dockerfile --lang ko
python -I -B skills/shield-safe/scripts/infra.py compose examples/infra/compose.json --lang ko
python -I -B skills/shield-safe/scripts/infra.py inspect examples/infra/inspect.json --lang ko
python -I -B skills/shield-safe/scripts/infra.py aws examples/infra/aws.json --lang ko
python -I -B skills/shield-safe/scripts/infra.py azure examples/infra/azure.json --lang ko
python -I -B skills/shield-safe/scripts/infra.py gcs examples/infra/gcs.json --lang ko
```

실제 점검은 예시 경로를 담당자가 제공한 파일로 바꾸세요. Compose 입력은 YAML을 신뢰할 수 있는 환경에서 변환한 JSON입니다. 예시 Compose 결과는 두 설정이 생략되어 종료 코드 3이 정상입니다. --json으로 자동화할 수 있습니다.

이 모듈은 오프라인입니다. 컨테이너를 실행하거나 클라우드에 접속하지 않습니다. 설정 일치만으로 실제 공개 여부를 판정할 수 없습니다. 민감한 원본은 저장소 밖에 보관하세요.

[입력 파일 준비와 판정 기준](skills/shield-safe/references/infra.md) · [검증 결과](VALIDATION.md)

## AI 에이전트 권한과 설치 Skill 검증


Codex config.toml, Claude Code settings.json 또는 .mcp.json, Gemini CLI settings.json을 한 파일씩 오프라인에서 검토합니다. 실제 설정이나 권한은 바꾸지 않고 MCP 서버를 실행하지 않습니다.

```sh
python -I -B skills/shield-safe/scripts/agents.py codex examples/agents/codex.toml --policy examples/agents/policy.json --lang ko
python -I -B skills/shield-safe/scripts/agents.py claude examples/agents/claude.json --lang ko
python -I -B skills/shield-safe/scripts/agents.py gemini examples/agents/gemini.json --lang ko --json
```

- --policy는 허용 서버와 도구 이름을 비교합니다. --baseline은 독립적으로 승인한 설정과 전체 내용을 비교합니다. 예시에는 승인 기준 파일이 없어 종료 코드 3이 정상입니다.
- 자동 승인, 과도한 접근, 인증정보 직접 입력 가능성을 표시합니다. 원본 값과 서버 이름은 출력하지 않습니다. 실제 권한은 에이전트에서 관리하세요.
- provenance.py는 독립적으로 신뢰한 Ed25519 공개키로 배포자 서명을 확인하고, 지정한 저장소·커밋·경로 및 설치본 전체 파일의 SHA-256을 대조합니다. 서명된 기준이 없으면 출처를 확정할 수 없습니다.

[허용 목록·서명 생성·설치본 검증 방법](skills/shield-safe/references/agents.md) · [검증 결과](VALIDATION.md)

## 운영 프로젝트 설정 읽기 전용 검증

Python 3.11 이상에서 사용하세요. 기존 로컬 검사는 계속 오프라인으로 동작합니다. 아래 별도 명령만 선택한 프로젝트의 관리 API에 HTTPS GET 요청을 보냅니다. 예시 ID를 실제 운영 프로젝트 식별자로 바꾸세요. 한 서비스만 사용해도 됩니다.

```sh
python -I skills/shield-safe/scripts/hosted.py --live --prompt --supabase-ref abcdefghijklmnopqrst --lang ko
python -I skills/shield-safe/scripts/hosted.py --live --prompt --vercel-project prj_Example --vercel-team team_Example --lang ko
```

- **Supabase 4개** — 갱신 토큰 교체, 이메일 확인, 이메일 변경 이중 확인, DB SSL 강제 설정을 확인합니다. 관리 API 토큰에 auth_config_read와 database_ssl_config_read 권한이 필요합니다.
- **Vercel 3개** — Git 포크 보호, 배포 인증 또는 암호 보호의 설정 범위, 보호 예외 존재 여부를 확인합니다. 대상 프로젝트를 읽을 수 있는 단기 토큰을 권장합니다. 팀을 지정하지 않으면 --vercel-team을 생략하세요.
- 두 프로젝트 옵션을 합쳐 실행할 수 있습니다. --prompt는 사용자의 터미널에서 비공개로 토큰을 입력받습니다. 채팅에 입력하지 마세요. 자동화는 --prompt를 빼고 SHIELDSAFE_SUPABASE_TOKEN 및 SHIELDSAFE_VERCEL_TOKEN을 비밀 관리 도구로 설정하세요. --json으로 구조화된 결과를 출력합니다.
- 0은 선택 설정 일치, 1은 위반, 2는 오류, 3은 검토 미완료입니다. 권한 부족이나 토큰 누락은 통과하지 않습니다. 실제 접근 제어·RLS·모든 배포 URL은 별도 검증이 필요합니다.

[관리 API 및 판정 기준](skills/shield-safe/references/hosted.md) · [공개 전 검증 결과와 한계](VALIDATION.md)

## GitHub Actions와 서명 검증

- [테스트 워크플로](.github/workflows/test.yml)는 푸시와 PR에서 회귀 테스트를 수행합니다. main 푸시에서는 해시를 확인한 도구로 합성 데이터 호환성 테스트도 수행합니다.
- [이력 워크플로](.github/workflows/ledger.yml)는 main의 서명된 이력 파일 변경 시 직전 푸시와 비교합니다. 재발과 재탐지를 구분해 GitHub 오류 알림과 실행 요약을 생성합니다. 외부 메시지를 보내지 않습니다.
- 이력 워크플로는 통합 JSON 이력의 OpenSSH Ed25519 서명을 확인합니다. 신뢰하는 공개키로 검증 후 재발 건수를 다시 계산합니다. 배포 파일 서명은 별도입니다.
- 오프라인 테스트 및 이력 검증 Ubuntu 작업의 저장소 권한은 읽기 전용입니다. 체크아웃과 도구 다운로드 이후 테스트와 검증 프로세스는 정리된 환경에서 일반 사용자로 별도 네트워크 네임스페이스에서 실행합니다. 파일 시스템 전체가 격리되는 것은 아닙니다.
- **공개 저장소에는 합성 예시만 올리세요.** 실제 모니터링은 비공개 저장소에서 SHIELDSAFE_PROJECT와 SHIELDSAFE_PUBLIC_KEY 변수를 등록하고 서명본을 푸시해야 작동합니다. 개인키는 등록하지 않습니다.

[서명·GitHub 설정·종료 코드](skills/shield-safe/references/integrity.md)

### 에이전트별 설치

설치 ZIP의 shield-safe 폴더 전체를 아래 위치에 놓으세요. 폴더 바로 아래에 SKILL.md가 있어야 합니다. 공식 문서에 근거한 설치 경로이며 모든 제품에서 직접 실행한 결과는 아닙니다.

|Agent|User / 사용자|Project / 프로젝트|
|---|---|---|
|[Codex](https://developers.openai.com/codex/skills/)|`~/.agents/skills/shield-safe/`|`.agents/skills/shield-safe/`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`~/.claude/skills/shield-safe/`|`.claude/skills/shield-safe/`|
|[Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/)|`~/.gemini/skills/shield-safe/`|`.gemini/skills/shield-safe/`|
|[DeepSeek via Deep Code](https://github.com/deepseek-ai/awesome-deepseek-agent/blob/main/docs/deepcode.md)|`~/.agents/skills/shield-safe/`|`.deepcode/skills/shield-safe/`|

SKILL.md를 지원하는 에이전트와 Python 3.11 이상의 로컬 실행 권한이 필요합니다. 일반 채팅이나 모델 API만으로 자동 설치되지는 않습니다. Gemini CLI는 ~/.agents/skills/도 인식합니다. 이미 공유 경로에 있다면 중복 설치하지 마세요. Python CLI는 모델 없이도 동작합니다.

### 실제 도구 호환성 재현

Windows에서 Gitleaks 8.30.1 및 OSV-Scanner 2.8.1의 실제 JSON 출력을 확인했습니다. 전용 규칙과 합성 로컬 DB를 사용합니다. 다음 명령의 두 경로를 신뢰할 수 있는 실행 파일 위치로 바꾸세요.

```sh
python -I tests/compat.py --gitleaks /path/to/gitleaks --osv /path/to/osv-scanner
```

## Gitleaks와 OSV-Scanner 결과 통합

Python 3.11 이상에서 기존 JSON 보고서를 오프라인으로 통합합니다. 두 스캐너를 설치하거나 실행하지 않습니다. 제공된 합성 데이터는 4건을 2건으로 합칩니다. 두 번째 명령은 직전 기록과 비교해 Gitleaks 항목을 미탐지로, OSV 항목을 지속으로 표시합니다.

```sh
python -I skills/shield-safe/scripts/findings.py --project 7 --release 1 --gitleaks examples/scans/gitleaks.json --osv examples/scans/osv.json --lang ko
python -I skills/shield-safe/scripts/findings.py --project 7 --release 2 --previous examples/scans/r1.json --gitleaks examples/scans/empty-gitleaks.json --osv examples/scans/osv.json --lang ko
```

### 내 프로젝트에 적용하기

1. 민감정보를 제거한 Gitleaks JSON 배열과 OSV-Scanner JSON을 비공개 로컬 폴더에 보관합니다. 예시 경로를 바꾸세요. 여러 파일은 같은 도구 옵션을 반복합니다.
2. 각 환경과 검사 범위에 고유한 프로젝트 번호를 부여하세요. 첫 명령에 `--json > ledger-1.json`을 추가하고 다음 릴리스에서 `--previous ledger-1.json`과 더 큰 릴리스 번호를 사용합니다. 매번 다른 파일에 UTF-8로 저장하세요. Windows에서는 PowerShell 7 이상을 권장합니다.
3. 탐지되지 않은 항목은 수정 확인 대기로 남습니다. 담당자가 근거를 확인한 경우에만 `--confirm 전체ID=E-71`로 기록하세요. 이후 재발 여부를 추적합니다.

종료 코드 1은 현재 경고 존재로 예시 두 명령의 정상 결과입니다. 0은 양쪽 보고서에 현재 경고와 미해결 공백이 없음, 2는 입력 오류, 3은 불완전한 검토입니다. 도구가 누락돼도 현재 경고가 있으면 1입니다. 0도 배포 승인을 뜻하지 않습니다.

원본 값·경로·설명 대신 가명 ID와 순번을 표시합니다. 보고서와 이력은 비공개로 관리하세요. AI는 결과를 설명하고 판정은 Python 규칙으로 계산합니다. 결과의 진위와 검사 범위는 담당자가 확인합니다. 기존 33개 항목의 판정을 자동으로 바꾸지 않습니다.

[중복 기준·수정 확인 예시·제한](skills/shield-safe/references/findings.md) · [재발 이력 예시](examples/findings-ko.md)

## 로컬 설정 자동 검증

Python 3.11 이상에서 별도 설치 없이 실행합니다. 아래 명령은 예시 앱의 설정 파일을 읽습니다. 실제 앱을 확인하려면 `examples/app`을 앱 루트 경로로 바꾸세요. 경로에 공백이 있으면 따옴표로 묶으세요.

```sh
python -I skills/shield-safe/scripts/config.py examples/app --lang ko
python -I skills/shield-safe/scripts/config.py examples/app --platform next --platform vercel --lang ko --json
```

|플랫폼|읽는 파일|검증 항목|
|---|---|---|
|Next.js|next.config.js, .mjs, .ts, .mts|운영 브라우저 소스맵과 프레임워크 표시 헤더|
|Supabase|supabase/config.toml 또는 config.jsonc|갱신 토큰 교체, 이메일 확인, 주소 변경 이중 확인|
|Vercel|vercel.json|전역 X-Content-Type-Options와 Referrer-Policy|

기본값은 3개 플랫폼 전체입니다. 필요한 경우 `--platform next`, `--platform supabase`, `--platform vercel`을 선택하거나 조합하세요. Skill에서는 “$shield-safe로 examples/app의 로컬 설정을 확인해 줘”라고 요청할 수 있습니다.

예시의 7개 설정이 모두 일치하면 LOCAL_MATCH(0)입니다. 기준 위반은 HOLD(1), 입력 오류는 2, 누락이나 검토 필요는 INCOMPLETE(3)입니다. 오류가 있으면 종료 코드 2가 우선합니다.

**로컬 결과는 배포 승인이 아닙니다.** 동적 코드는 실행하지 않고 네트워크와 계정에 접속하지 않습니다. 실제 RLS, 서버 권한, 미리보기 보호, 배포된 응답은 별도 증빙이 필요합니다. 아래 33개 증빙 검토 결과는 독립적이며 자동 변경되지 않습니다.

[7개 판정 기준 및 제한](skills/shield-safe/references/config.md) · [로컬 설정 보고서](examples/config-ko.md)

## 릴리스 증빙 검토 예시

저장소 루트에서 Python 3.11 이상으로 실행하세요. 별도 패키지는 필요 없습니다. 환경에 따라 python 대신 python3를 사용하세요.

```sh
python -I skills/shield-safe/scripts/review.py examples/current.json --previous examples/prior.json --lang ko
```

예상 종료 코드는 1입니다. 관리자 다중 인증은 재검증을 통과했지만 사용자 데이터 접근 권한은 미해결이며 의존성 점검은 오류입니다. 따라서 배포 보류를 권고합니다. [예시 보고서](examples/sample-ko.md)

## 내 서비스 점검하기

1. 빈 양식을 출력하고 신뢰할 수 있는 비공개 폴더에 UTF-8로 저장하세요.
2. 증빙 가이드에 따라 프로젝트와 릴리스 번호, 환경을 지정하고 근거가 있는 결과만 입력하세요. 증빙 원본은 비공개로 보관하세요.
3. 검토를 실행하세요. 구조화된 결과는 --json을 추가하고 이전 릴리스와 비교할 때는 --previous 뒤에 이전 입력 파일을 지정하세요.

```sh
python -I skills/shield-safe/scripts/review.py --template
python -I skills/shield-safe/scripts/review.py private/current.json --lang ko
```

[증빙 가이드](skills/shield-safe/references/evidence.md) · [33개 항목](skills/shield-safe/references/controls.tsv)

|종료 코드|판정|의미|
|---|---|---|
|1|HOLD|실패 또는 이전 미해결 문제가 있음|
|3|INCOMPLETE|검토 공백, 통과 항목 없음 또는 운영 외 환경|
|2|입력 오류|입력 형식을 수정한 뒤 다시 실행|
|0|REVIEW_COMPLETE|운영 환경에서 한 항목 이상 통과하고 나머지도 통과 또는 근거 있는 제외로 기록됨. 배포는 담당자가 결정|

종료 코드는 검토 실행 기준입니다. 이전 미해결 항목은 다음 입력에도 유지하세요. 증빙 번호 변경만으로 실제 수정이 입증되지는 않습니다.

## Skill 설치

설치용 ZIP을 에이전트의 skills 디렉터리에 풀거나 저장소의 skills/shield-safe 폴더 전체를 복사하세요. Codex 개인 설치 경로의 예는 ~/.agents/skills/shield-safe/SKILL.md입니다. 폴더가 이중으로 중첩되지 않게 하고 새 세션에서 다음처럼 요청하세요.

> $shield-safe로 examples/current.json과 examples/prior.json을 비교해 배포 전에 해결할 문제를 알려줘.

위 예시는 소스 저장소에서 실행합니다. 설치 ZIP에는 실행기와 참고 자료가 포함됩니다. 에이전트가 데이터를 외부로 전송할 수 있으므로 민감정보를 제거한 기록만 제공하세요.

## 개발 및 참고 자료

```sh
python -I -m unittest discover -s tests -v
```

[Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Agent Skills](https://agentskills.io/specification) · [OWASP ASVS](https://asvs.owasp.org/) · [Next.js](https://nextjs.org/docs/app/guides/authentication) · [Supabase](https://supabase.com/docs/guides/api/securing-your-api) · [Vercel](https://vercel.com/docs/deployment-protection)

이 목록은 프로젝트 자체 기준이며 표준 준수를 인증하지 않습니다.
