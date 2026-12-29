# ShieldSafe v1.0.0 정식 배포 절차

[예행연습](RELEASE.md) 후 승인한 정식 버전 커밋에서 진행하세요. RC 파일의 이름만 바꿔서 사용하지 마세요.

## 1. 최종 소스 확정

최종 PR에서 Skill, 스크립트, 예제 및 검증 안내의 버전이 모두 1.0.0인지 확인합니다. 기존 RC 기록은 유지하세요. 승인한 커밋을 새 폴더에 체크아웃하고 `git status --porcelain` 출력이 비어 있는지 확인합니다. `git rev-parse HEAD`와 검토 기록을 보관하세요. 키와 암호를 채팅이나 저장소에 전달하지 마세요.

## 2. 검토와 GitHub 설정

- Actions에서 Offline tests와 Release platforms를 확인합니다. main 푸시에서 실제 검사 도구 호환성 작업과 Ubuntu·macOS·Windows 작업이 모두 성공해야 합니다. 각 로그의 생략 항목도 읽습니다. Linux에서 링크 시험이 생략되면 원인을 확인하세요. 각 환경이 출력하는 Manifest SHA256을 아래 로컬 결과와 대조합니다. Signed release ledger는 별도 이력 관리 기능으로 기본적으로 공개 저장소에서 꺼져 있습니다.
- 저장소를 공개할 때 Settings → Advanced Security에서 Private vulnerability reporting을 활성화하고 Security → Advisories에서 신고 경로를 확인하세요. 관리자에게 알림이 오는지 확인합니다. [GitHub 공식 설명](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository)
- Settings의 브랜치 규칙으로 main 직접 변경을 제한하고 검토자와 필수 검사 항목을 지정하세요. 외부 검토자에게 고정된 커밋과 CONTRIBUTING.md를 전달하고 새 표본으로 평가를 요청하세요. 검토 의견과 해결 여부를 기록합니다. 실제 고객 자료는 사용하지 마세요.
- 심각한 미해결 문제나 검증 실패 시 정식 공개를 보류하세요. v1.0.0은 배포자 결정에 따라 외부 독립 검토 미완료를 공지하고 CI와 공식 서명 검증 후 공개합니다. 공개 시험이 필요하면 Pre-release로 표시하고 미검증 범위를 알리세요.

## 3. 최종 빌드

아래 PowerShell 예시는 복제한 저장소 최상위에서 실행합니다. Python 3.11 이상과 OpenSSH가 필요합니다. 각 단계의 오류가 있으면 중단하세요. 빌드 대상은 새 폴더여야 합니다. 기존 서명 파일을 덮어쓰지 않습니다.

```powershell
python -I -B -m unittest discover -s tests -v
python -I -B tests/evaluate.py tests/cloud.json
python -I -B tools/build.py dist/v1.0.0
python -I -B tools/preflight.py rehearse dist/v1.0.0
Get-FileHash dist/v1.0.0/ShieldSafe-v1.0.0.json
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

publisher는 개인키입니다. publisher.pub만 공개하세요. SHA256:으로 시작하는 지문 전체와 공개키를 별도 관리하는 공식 사이트 등으로 공지합니다. [검증 안내](skills/shield-safe/references/release.md)의 JSON 예시를 이용해 보호된 폴더에 trust.json을 UTF-8로 만들고 버전 1.0.0과 실제 지문을 입력합니다. 다른 사람이 제공한 trust.json을 그대로 사용하지 마세요.

```powershell
$vault = Join-Path $HOME "ShieldSafe-publisher"
$key = Join-Path $vault "publisher"
ssh-keygen -Y sign -f $key -n shieldsafe-release-v1 dist/v1.0.0/ShieldSafe-v1.0.0.json
if ($LASTEXITCODE -ne 0) { throw "Signing failed" }
python -I -B tools/preflight.py stable dist/v1.0.0 --public-key "$key.pub" --trust "$vault/trust.json"
if ($LASTEXITCODE -ne 0) { throw "Do not publish" }
```

## 5. 서명한 경우에만 적용하는 공개와 사후 확인

GitHub Releases에서 Draft a new release를 선택하고 검토한 커밋에 v1.0.0 태그를 지정하세요. 다음 다섯 개를 첨부합니다.

- ShieldSafe-v1.0.0-source.zip
- ShieldSafe-v1.0.0-skill.zip
- ShieldSafe-v1.0.0.cdx.json
- ShieldSafe-v1.0.0.json
- ShieldSafe-v1.0.0.json.sig

자동 생성되는 Source code 파일은 위에서 검증한 ZIP과 다릅니다. 릴리스 설명에 정확한 자산명, 커밋, 공개키 확인 경로, 검증 결과와 미확인 사항을 적으세요. 공개 후 새 폴더에 다섯 파일을 다시 내려받고 stable 명령의 dist/v1.0.0을 그 폴더로 바꿔 확인하세요. 이상이 있으면 배포를 중단하고 SECURITY.md 및 키 폐기 절차를 따르세요.
