<h1 align="center">🛡️ ShieldSafe</h1>
<p align="center"><strong>AI로 만든 프로젝트, 배포 전 최소 보안 점검</strong></p>
<p align="center"><kbd>v1.0.0-rc.1</kbd> <kbd>Python 3.11+</kbd> <kbd>기본 동작 오프라인</kbd> <kbd>Apache-2.0</kbd></p>
<p align="center"><a href="README.md">English</a> · <b>한국어</b> · <a href="GUIDE.ko.md">사용 설명서</a> · <a href="VALIDATION.md">검증 기록</a> · <a href="SECURITY.md">보안 신고</a></p>

AI로 웹 앱을 만들고 첫 배포를 앞두고 있나요? ShieldSafe는 프로젝트에서 확인한 설정과 아직 확인하지 못한 항목을 한 보고서에 정리합니다. 터미널에서 단독으로 쓰거나 AI 에이전트의 Skill로 사용할 수 있습니다.

> [!IMPORTANT]
> **공식 서명이 없는 시험판입니다.** 신뢰하는 소스 사본과 테스트 프로젝트로 먼저 사용하세요. 로컬 점검에는 API 키나 별도 Python 패키지가 필요 없습니다.

[빠른 시작](#빠른-시작) · [결과 읽기](#결과-읽기) · [배포 전 체크리스트](#배포-전-체크리스트) · [추가 기능](#추가-기능)

## 빠른 시작

소스 ZIP을 풀고 README가 있는 폴더에서 아래 한 줄을 실행하세요. Python 3.11 이상이 필요합니다.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang ko
```

**예제 결과**  ·  `INCOMPLETE`  ·  7개 통과  ·  3개 미확인

로컬 설정 7개는 기준에 맞습니다. 운영 환경 검증 기록, Gitleaks 결과, OSV-Scanner 결과는 제공하지 않아 미확인입니다. 종료 코드 3이 정상입니다.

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

[시험판 안내](RELEASE.md) · [기여하기](CONTRIBUTING.md) · [공개 절차](PUBLISH.ko.md) · [Apache-2.0](LICENSE)
