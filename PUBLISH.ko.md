# ShieldSafe 1.0.0-rc.1 공개 절차

이번 버전은 공식 서명이 없는 시험판입니다. 개인키와 암호는 채팅·GitHub·AI 에이전트에 전달하지 마세요.

## 이번 시험판 공개 순서

1. 1~3단계를 따라 소스를 푸시하고 Actions 결과를 검토합니다. 개인키 생성과 서명은 건너뜁니다.
2. GitHub Releases → Draft a new release에서 검토한 커밋에 `v1.0.0-rc.1` 태그를 생성합니다. 제목은 `ShieldSafe v1.0.0-rc.1 · Minimum security checks for AI-built apps`로 지정하고 [릴리스 설명](RELEASE.md)을 붙여 넣으세요.
3. **Set as a pre-release**를 선택하고 최신 정식 버전으로 지정하지 마세요. 아래 5단계 목록에서 .sig를 제외한 ZIP 두 개와 JSON 두 개만 첨부합니다. 서명되지 않은 시험판임을 밝히세요. 게시 후 네 파일을 다시 받아 Get-FileHash로 로컬 사본과 각각 비교하세요.
4. 이 시험판은 공개키를 등록하지 않아 서명 검증이 실패하는 것이 정상입니다. 아래 4~5단계는 향후 서명 배포 절차를 설명합니다. 정식 버전은 버전을 올리고 다시 빌드하세요.

## 1. 소스 올리기

1. GitHub에서 빈 저장소를 만들고 기본 브랜치를 main으로 사용합니다. 처음에는 비공개로 검토할 수 있습니다. README, 라이선스는 이미 포함돼 있습니다.
2. GitHub Desktop에서 빈 저장소를 복제한 다음 제공된 GitHub용 폴더 **안의 파일 전체**를 복사하세요. 숨김 항목 .github, .gitignore, .gitattributes를 포함하세요. 상위 작업 폴더, dist, .validation, 키, 실제 보고서는 제외합니다.
3. Changes에서 release-files.txt와 실제 목록을 대조합니다. 커밋하고 Push origin을 누른 뒤 해당 커밋 SHA를 기록합니다. 소스를 수정했으면 배포 파일도 새로 만듭니다.

## 2. 검토와 GitHub 설정

- Actions에서 Offline tests와 Release platforms를 확인합니다. main 푸시에서 실제 검사 도구 호환성 작업과 Ubuntu·macOS·Windows 작업이 모두 성공해야 합니다. 각 로그의 생략 항목도 읽습니다. Linux에서 링크 시험이 생략되면 원인을 확인하세요. 각 환경이 출력하는 Manifest SHA256을 아래 로컬 결과와 대조합니다. Signed release ledger는 별도 이력 관리 기능으로 기본적으로 공개 저장소에서 꺼져 있습니다.
- 저장소를 공개할 때 Settings → Advanced Security에서 Private vulnerability reporting을 활성화하고 Security → Advisories에서 신고 경로를 확인하세요. 관리자에게 알림이 오는지 확인합니다. [GitHub 공식 설명](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository)
- Settings의 브랜치 규칙으로 main 직접 변경을 제한하고 검토자와 필수 검사 항목을 지정하세요. 외부 검토자에게 고정된 커밋과 CONTRIBUTING.md를 전달하고 새 표본으로 평가를 요청하세요. 검토 의견과 해결 여부를 기록합니다. 실제 고객 자료는 사용하지 마세요.
- 심각한 미해결 문제, 검증 실패, 독립 검토 미완료 시 정식 공개를 보류하세요. 공개 시험이 필요하면 Pre-release로 표시하고 미검증 범위를 알리세요.

## 3. 최종 빌드

아래 PowerShell 예시는 복제한 저장소 최상위에서 실행합니다. Python 3.11 이상과 OpenSSH가 필요합니다. 각 단계의 오류가 있으면 중단하세요. 빌드 대상은 새 폴더여야 합니다. 기존 서명 파일을 덮어쓰지 않습니다.

```powershell
python -I -B -m unittest discover -s tests -v
python -I -B tests/evaluate.py tests/cloud.json
python -I -B tools/build.py dist/v1.0.0-rc.1
python -I -B tools/build.py dist/recheck
Get-FileHash dist/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1.json
```

두 빌드가 출력한 값과 Actions 세 환경의 값이 대소문자 차이를 제외하고 같아야 합니다. 다른 커밋·파일 목록·줄바꿈을 확인한 후 차이가 해결될 때까지 서명하지 마세요.

## 4. 향후 서명 배포용 키 준비와 서명

본인이 관리하는 안전한 PC에서만 진행하세요. 이미 공식 키가 있으면 새로 만들지 마세요. 아래는 처음 한 번만 수행합니다. 사용자 홈이 클라우드에 동기화되면 별도의 보호된 로컬 경로로 바꾸세요. 긴 고유 암호를 직접 입력하고 암호화된 오프라인 백업과 복구 절차를 준비하세요.

```powershell
$vault = Join-Path $HOME "ShieldSafe-publisher"
New-Item -ItemType Directory -Path $vault -ErrorAction Stop
$key = Join-Path $vault "publisher"
ssh-keygen -t ed25519 -f $key -C "ShieldSafe publisher"
ssh-keygen -lf "$key.pub" -E sha256
```

publisher는 개인키입니다. publisher.pub만 공개하세요. SHA256:으로 시작하는 지문 전체와 공개키를 별도 관리하는 공식 사이트 등으로 공지합니다. [검증 안내](skills/shield-safe/references/release.md)의 JSON 예시를 이용해 보호된 폴더에 trust.json을 UTF-8로 만들고 실제 지문을 입력합니다. 다른 사람이 제공한 trust.json을 그대로 사용하지 마세요.

```powershell
$vault = Join-Path $HOME "ShieldSafe-publisher"
$key = Join-Path $vault "publisher"
ssh-keygen -Y sign -f $key -n shieldsafe-release-v1 dist/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1.json
if ($LASTEXITCODE -ne 0) { throw "Signing failed" }
python -I -B skills/shield-safe/scripts/release.py verify dist/v1.0.0-rc.1 --public-key "$key.pub" --trust "$vault/trust.json"
if ($LASTEXITCODE -ne 0) { throw "Do not publish" }
```

## 5. 서명한 경우에만 적용하는 공개와 사후 확인

GitHub Releases에서 Draft a new release를 선택하고 검토한 커밋에 v1.0.0-rc.1 태그를 지정하세요. 다음 다섯 개를 첨부합니다.

- ShieldSafe-v1.0.0-rc.1-source.zip
- ShieldSafe-v1.0.0-rc.1-skill.zip
- ShieldSafe-v1.0.0-rc.1.cdx.json
- ShieldSafe-v1.0.0-rc.1.json
- ShieldSafe-v1.0.0-rc.1.json.sig

자동 생성되는 Source code 파일은 위에서 검증한 ZIP과 다릅니다. 릴리스 설명에 정확한 자산명, 커밋, 공개키 확인 경로, 검증 결과와 미확인 사항을 적으세요. 공개 후 새 폴더에 다섯 파일을 다시 내려받고 verify 명령의 dist/v1.0.0-rc.1을 그 폴더로 바꿔 확인하세요. 이상이 있으면 배포를 중단하고 SECURITY.md 및 키 폐기 절차를 따르세요.
