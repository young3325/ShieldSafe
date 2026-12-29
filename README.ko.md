<h1 align="center"><img src="assets/header.svg" width="100%" alt="ShieldSafe"></h1>

<p align="center"><strong>AI로 만든 프로젝트, 배포 전 최소 보안 점검</strong></p>
<p align="center"><a href="README.md">English</a> · <b>한국어</b> · <a href="https://github.com/young3325/ShieldSafe/releases/tag/v1.0.0-rc.1">v1.0.0-rc.1</a> · <a href="GUIDE.ko.md">사용 설명서</a> · <a href="VALIDATION.md">검증 기록</a> · <a href="https://github.com/young3325/ShieldSafe/issues/1">사용 후기</a></p>

ShieldSafe는 로컬 설정과 검사 보고서를 읽고 **무엇을 고칠지, 무엇이 아직 미확인인지** 정리합니다. 기본 점검은 오프라인으로 실행되며 Python 3.11 이상만 있으면 됩니다.

## 바로 사용하기

**Skill을 설치했다면** 신뢰하는 작업 폴더에서 AI에게 아래처럼 요청하세요. 경로만 내 앱에 맞게 바꾸면 됩니다.

> ShieldSafe로 C:/projects/my-app을 오프라인 점검해줘. 배포를 막는 문제, 먼저 고칠 것, 확인하지 못한 항목 순서로 알려줘. 파일은 수정하지 마.

**터미널에서 시작한다면** Python 3.11 이상으로 검토한 저장소의 `check.py`가 있는 폴더에서 실행하세요.

```sh
python -I -B check.py
```

경로를 생략하면 예제만 검사합니다. 7개 통과, 3개 미확인으로 `INCOMPLETE`(종료 코드 3)가 나오면 정상입니다. 내 앱은 아래처럼 경로를 붙여 점검하세요.

```sh
python -I -B check.py "C:/projects/my-app" --lang ko
```

ShieldSafe는 내 앱 폴더 밖에 두세요. API 키 없이 실행할 수 있습니다. 기존 RC.1 ZIP에는 단축 명령이 없으므로 [기존 명령](#빠른-시작)을 사용하세요.

## v1.0.0 정식 출시 준비

**현재 다운로드는 공식 서명이 없는 v1.0.0-rc.1 시험판입니다.** 한 줄 설치 명령은 저장소 변경 사항을 따라갑니다. 같은 버전을 다시 시험하려면 [RC 파일](https://github.com/young3325/ShieldSafe/releases/tag/v1.0.0-rc.1)을 이용하세요. 체크섬만으로는 배포자를 확인할 수 없습니다.

- **처음 사용한다면** 인증정보 없이 아래 예제를 실행하세요. 보고서가 없으면 미확인으로 남습니다. 기본 점검은 실시간 공격을 감시하지 않습니다.
- **출시 검토에 참여한다면** [배포 파일을 다시 빌드](RELEASE.md)하고 [검증 기록](VALIDATION.md)과 대조하세요. 독립 검토와 공식 서명은 아직 남아 있습니다.
- **사용 후기를 남기려면** 가상 사례로 운영체제, Python 버전, 예상 결과와 실제 결과를 [알려주세요](https://github.com/young3325/ShieldSafe/issues/1). 민감한 문제는 [비공개로 신고](SECURITY.md)하세요.

## AI 에이전트에 한 줄로 설치하기

검사할 앱과 분리된 **신뢰하는 도구용 작업 폴더**에서 실행하세요. 설치에는 Git, npm/npx가 포함된 Node.js 22.20 이상과 인터넷 연결이 필요합니다. 점검에는 Python 3.11 이상을 사용합니다.

```sh
npx skills add young3325/ShieldSafe
```

1. 저장소와 `shield-safe` 이름을 확인하세요. 현재 폴더에 설치하려면 **Project**를 선택하고 **Universal**을 유지하세요. Claude Code를 사용하면 **Claude Code**도 선택하세요.
2. Windows에서 검증한 방식은 **Copy to all agents**입니다. 경로를 확인한 뒤 설치하고, 별도 `find-skills` 추가 설치 제안에는 **No**를 선택하세요.
3. 같은 작업 폴더에서 에이전트 세션을 새로 여세요. Gemini CLI는 신뢰하지 않는 폴더의 프로젝트 Skill을 숨길 수 있습니다. 출처가 불분명한 폴더에 신뢰 권한을 부여하지 마세요.

| 에이전트 | 복사 방식으로 설치한 프로젝트 파일 | 확인 방법 |
|---|---|---|
| Codex | `.agents/skills/shield-safe/SKILL.md` | Skill 목록에서 `$shield-safe` 확인 |
| Claude Code | `.claude/skills/shield-safe/SKILL.md` | `/shield-safe` 확인 |
| Gemini CLI | `.agents/skills/shield-safe/SKILL.md` | 터미널에서 `gemini skills list` 실행 후 `shield-safe [Enabled]` 확인 |

요청 예시 — “ShieldSafe로 C:/projects/my-app을 --baseline 모드로 점검해 줘. 외부 접속 없이 미확인 항목을 알려줘.” 경로는 실제 앱의 절대 경로로 바꾸세요. Skill만 설치하면 예제 앱은 포함되지 않습니다. 아래 예제를 따라 하려면 소스 ZIP을 사용하세요.

<details>
<summary>세 에이전트에 확인 없이 설치하기 · 보안 주의사항</summary>

아래 명령은 확인을 생략해 기존 동명 Skill을 덮어쓸 수 있습니다. 검토한 빈 프로젝트에서만 사용하세요. 공유 폴더를 지원하는 다른 에이전트에서도 Skill을 인식할 수 있습니다.

```sh
npx --yes skills@1.13.0 add young3325/ShieldSafe --skill shield-safe --agent codex claude-code gemini-cli --copy --yes
```

짧은 명령은 외부 도구인 [Skills CLI](https://github.com/vercel-labs/skills)를 실행해 현재 저장소에서 설치합니다. 긴 명령도 설치 도구 버전만 고정합니다. 사용 전 `skills-lock.json`의 출처와 커밋을 확인하세요. 설치 도구는 사용 통계와 보안 검사 요청을 전송할 수 있습니다. Skill은 호스트의 권한으로 실행되므로 접근을 허용하기 전에 코드를 검토하세요. 특정 시험판을 사용하려면 아래 RC.1 ZIP을 선택하세요.

Windows에서 Codex CLI 0.180.0-alpha.5.1, Claude Code 2.1.358, Gemini CLI 0.74.1의 Skill 인식과 설치된 Python 점검기의 동작을 확인했습니다. 모델 답변 품질은 평가하지 않았습니다.

</details>

| 시작 방법 | 다운로드 | 첫 단계 |
|---|---|---|
| 터미널에서 예제 실행 | [소스 ZIP](https://github.com/young3325/ShieldSafe/releases/download/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1-source.zip) | 압축을 풀고 [빠른 시작](#빠른-시작)으로 이동 |
| Codex · Claude Code · Gemini CLI | [Skill ZIP](https://github.com/young3325/ShieldSafe/releases/download/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1-skill.zip) | [에이전트별 설치 방법](GUIDE.ko.md#에이전트별-설치) 확인 |

> [!IMPORTANT]
> **공식 서명이 없는 시험판입니다.** 먼저 코드를 검토하고 예제 앱에서 실행하세요. API 키나 실제 서비스 데이터는 필요 없습니다.

## 빠른 시작

소스 ZIP을 풀고 README가 있는 폴더에서 아래 한 줄을 실행하세요. Python 3.11 이상이 필요합니다.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang ko
```

> **예제 결과 · `INCOMPLETE`**  
> 🟢 **7개 통과**　로컬 설정이 기준에 맞습니다.  
> 🟡 **3개 미확인**　운영 증빙과 Gitleaks·OSV-Scanner 보고서가 없습니다.

예제에서 종료 코드 `3`은 예상된 결과입니다. [배포 전 체크리스트](#배포-전-체크리스트)에서 빠진 자료를 확인하세요.

내 앱을 점검하려면 `examples/app`을 프로젝트의 절대 경로로 바꾸세요. ShieldSafe는 프로젝트 외부에 두세요.

```sh
python -I -B skills/shield-safe/scripts/audit.py "C:/projects/my-app" --baseline --lang ko
```

<details>
<summary>Codex · Claude Code · Gemini CLI에서 사용하기</summary>

[에이전트별 설치 방법](GUIDE.ko.md#에이전트별-설치)에 따라 검토한 `shield-safe` 폴더를 설치하고 새 세션에서 요청하세요.

> ShieldSafe로 현재 프로젝트를 --baseline 모드로 점검해줘. 배포를 보류할 문제, 먼저 고칠 설정, 아직 확인하지 못한 항목을 구분해줘. 파일 수정이나 외부 접속은 하지 마.

에이전트 자체의 데이터 전송 설정을 확인하세요. 원본 보고서나 비밀키를 채팅에 붙여 넣지 마세요.

</details>

## 결과 읽기

| 보고서 | 다음 행동 |
|---|---|
| `HOLD` · 1 | 배포를 보류하고 우선순위 높은 실패부터 수정한 뒤 다시 점검하세요. |
| `INCOMPLETE` · 3 | 누락된 증빙과 검토 대상을 확인하세요. |
| `ACCEPTED_RISK` · 4 | 수용한 위험의 담당자와 만료일을 검토하세요. |
| `REVIEW_COMPLETE` · 0 | 선택한 점검이 끝났습니다. 최종 배포 여부는 담당자가 결정합니다. |
| 입력·처리 오류 · 2 | 경로와 자료 형식을 바로잡고 다시 실행하세요. |

## 배포 전 체크리스트

| 확인할 질문 | ShieldSafe가 확인하는 범위 |
|---|---|
| 비밀키가 코드에 들어갔나요? | [Gitleaks 결과](GUIDE.ko.md#gitleaks와-osv-scanner-결과-통합)를 읽습니다. |
| 의존성에서 알려진 취약점이 발견됐나요? | 별도로 생성한 OSV-Scanner 결과를 읽습니다. |
| 앱의 보안 설정은 어떤가요? | 발견한 Next.js·Supabase·Vercel 설정의 지원 항목을 읽습니다. |
| 로그인과 데이터 접근 권한을 실제로 시험했나요? | [운영 증빙](GUIDE.ko.md#릴리스-증빙-검토-예시)을 검토합니다. 다른 사용자의 데이터에 접근할 수 없는지 직접 시험한 기록이 필요합니다. |
| AI 도구에 과도한 권한이 있나요? | 지원하는 로컬 에이전트·MCP 설정에서 선언된 권한을 검토합니다. |

`--baseline`은 검사기를 설치하거나 실행하지 않습니다. 별도로 준비한 `gitleaks.json`, `osv.json`, `evidence.json`을 비공개 폴더에 두고 `--inputs`와 증빙에 맞는 `--project` 번호를 지정하세요. [입력 예시와 정책](skills/shield-safe/references/audit.md)

## 추가 기능

- [Docker와 클라우드](GUIDE.ko.md#docker와-클라우드-저장소-검증) · 컨테이너 권한과 스토리지 설정 사본
- [운영 설정 조회](GUIDE.ko.md#운영-프로젝트-설정-읽기-전용-검증) · 명시적으로 요청한 Supabase·Vercel 관리 API 조회
- [GitHub Actions](GUIDE.ko.md#github-actions와-서명-검증) · 테스트 자동화와 문제 재발 추적
- [배포 파일 검증](skills/shield-safe/references/release.md) · 서명과 SBOM 확인 방법

## 첫 사용 후기를 들려주세요

어떤 환경에서 실행했고 어느 단계에서 막혔나요? [공개 피드백에 한 줄 남기기](https://github.com/young3325/ShieldSafe/issues/1) · [취약점은 비공개로 신고하기](https://github.com/young3325/ShieldSafe/security/advisories/new)

실제 로그와 화면 캡처, 토큰은 공개 댓글에 올리지 마세요.

---

[시험판 안내](RELEASE.md) · [기여하기](CONTRIBUTING.md) · [공개 절차](PUBLISH.ko.md) · [Apache-2.0](LICENSE)
