# Signed release ledger · 서명된 릴리스 이력

Requires Python 3.11+ and OpenSSH with ssh-keygen -Y. The optional check covers exact bytes of findings.py --json output. Other reports and input files are unsigned. Keep the dedicated signing key offline and outside the repository. Use a passphrase. Never share it with the agent or CI. Verify the signer's public key via a separate trusted channel.

Python 3.11 이상과 ssh-keygen -Y를 지원하는 OpenSSH가 필요합니다. 서명 범위는 findings.py --json 출력 파일의 전체 바이트입니다. 원본 검사 파일과 다른 보고서는 포함되지 않습니다. 전용 개인키는 저장소 밖에서 암호로 보호하고 에이전트나 CI에 제공하지 마세요. 공개키는 별도 신뢰 경로로 확인하세요.

## Local example · 로컬 예시

Use Bash or PowerShell 7.4+ from the source root. Generate the key once in an existing private directory. Use an unused filename. The example contains synthetic alerts and returns 1 after successful verification.

소스 루트에서 Bash 또는 PowerShell 7.4 이상으로 실행합니다. 개인 폴더에 사용 중이지 않은 이름으로 키를 한 번만 만드세요. 예시는 합성 경고가 있어 검증에 성공해도 1이 반환됩니다.

```sh
ssh-keygen -t ed25519 -f "$HOME/shieldsafe_signer"
mkdir private
cp examples/scans/r1.json private/r1.json
ssh-keygen -Y sign -f "$HOME/shieldsafe_signer" -n shieldsafe-ledger-v1 private/r1.json
python -I skills/shield-safe/scripts/integrity.py private/r1.json --public-key "$HOME/shieldsafe_signer.pub" --project 7 --initial
```

For the next release verify the previous signed snapshot before passing it to findings.py. Save a new file and sign it after checking the inputs and proposed changes. Keep the matching .sig next to each JSON. Replace --initial with --previous private/r1.json and pass the new ledger as the first argument. Both signatures and the entire run prefix are checked. Exactly one release must be appended. Without either flag only the current file is verified. findings.py by itself still accepts unsigned input.

다음 릴리스는 직전 파일의 서명을 먼저 확인한 뒤 findings.py에 전달하세요. 새 파일을 만들고 근거와 변경 내역을 검토한 후 서명하세요. 각 JSON 옆에 .sig를 유지하세요. 첫 인수는 새 파일로, --initial은 --previous private/r1.json으로 바꾸세요. 양쪽 서명과 과거 이력 전체가 일치하고 릴리스 한 건만 추가됐는지 확인합니다. 두 옵션 모두 생략하면 현재 파일만 검증합니다. findings.py 자체는 서명을 강제하지 않습니다.

## GitHub Actions

1. Use a private monitoring repository with these workflows, scripts and .gitattributes. Protect main and require review of workflow, policy, signer and history changes. Do not use an untrusted runner. Create main before pushing the first ledger.
2. In Settings → Secrets and variables → Actions → Variables set SHIELDSAFE_PUBLIC_KEY to the single public key line and SHIELDSAFE_PROJECT to the numeric project ID. Never upload the private key.
3. Commit only the reviewed signed snapshot as .shieldsafe/ledger.json and .shieldsafe/ledger.json.sig together. Push one new release per push to main. Do not commit raw scanner output. The workflow reads the preceding push from Git history. A manual run checks the latest snapshot only.
4. The run summary lists counts. Exit 4 emits an error annotation for REOPENED or RETURNED. Also expect failed checks for 1 current alerts, 2 invalid input/signature, 3 incomplete review. Exit 0 means no pending scanner alerts. Configure GitHub Actions notifications separately. No Slack, email service or issue creation is built in.

1. 비공개 모니터링 저장소에 워크플로, 스크립트와 .gitattributes를 넣으세요. main을 보호하고 워크플로·정책·서명자·이력 변경은 리뷰를 요구하세요. main 생성 후 첫 이력을 별도 푸시하세요.
2. 저장소 Settings → Secrets and variables → Actions → Variables에서 SHIELDSAFE_PUBLIC_KEY에 공개키 한 줄, SHIELDSAFE_PROJECT에 프로젝트 번호를 넣으세요. 개인키는 등록하지 마세요.
3. 검토한 서명본만 .shieldsafe/ledger.json과 .shieldsafe/ledger.json.sig로 함께 커밋합니다. main 푸시당 한 릴리스씩 추가하세요. 원본 스캐너 보고서는 커밋하지 마세요. 직전 푸시와 비교하며 수동 실행은 현재 파일만 확인합니다.
4. 실행 요약에는 건수만 표시합니다. 재발 또는 재탐지 시 종료 코드 4와 오류 알림을 생성합니다. 현재 경고 1, 입력·서명 오류 2, 불완전한 검토 3도 실패 처리합니다. 0은 대기 중인 스캐너 경고가 없다는 의미입니다. GitHub Actions 알림 설정은 별도입니다. Slack이나 외부 메일 발송, 이슈 자동 등록은 없습니다.

Public repositories skip the ledger job unless SHIELDSAFE_PUBLIC_DEMO=true. Use only synthetic records there. Skipping a job cannot hide committed data. Git history is persistent. Signatures do not prevent deletion, branch rewriting, signer compromise or inaccurate claims. Key rotation needs a reviewed migration since both snapshots use one key.

공개 저장소는 SHIELDSAFE_PUBLIC_DEMO=true일 때만 이력 작업을 실행합니다. 합성 예시만 사용하세요. 작업을 건너뛰어도 커밋한 데이터는 공개됩니다. 서명은 파일 삭제·브랜치 재작성·키 탈취·잘못된 진술을 방지하지 않습니다. 양쪽 파일에 같은 키가 필요하므로 키 교체 시 별도 이관 검토가 필요합니다.
