# Contributing

Run `python -I -m unittest discover -s tests -v`. Use synthetic examples only. Explain the evidence required, likely false positives, official reference and expected status for each control change. Update both languages and regression tests. Do not add telemetry or automatic project execution.

합성 데이터로만 테스트하세요. 항목 변경 시 필요한 증빙, 오탐 가능성, 공식 출처와 판정 기준을 적고 양쪽 언어 및 테스트를 갱신하세요. 사용 기록 전송이나 프로젝트 자동 실행을 추가하지 마세요.
## Independent review · 독립 검토

Choose a commit before creating a separate labeled set. Keep it outside the source tree. Use the row format in tests/cloud.json with synthetic data only. Record the commit, dataset SHA-256, source for each label, all mismatches and deferred outcomes. A second person should review labels without seeing tool output. Run the following from trusted source with a local path, then submit aggregate results only.

평가자는 커밋을 먼저 고정하고 tests/cloud.json 형식으로 새 합성 표본을 저장소 밖에 준비하세요. 별도 검토자가 도구 출력을 보기 전에 정답과 근거를 확인합니다. 커밋, 표본 해시, 불일치와 판단 보류를 포함한 집계 결과만 공유하세요.

```sh
python -I -B tests/evaluate.py /absolute/path/to/held-out.json
```

Each row is [provider, rule, expected status, snapshot]. Exit 0 means all labels agreed, 1 indicates disagreement. Invalid sets also exit nonzero without a matrix. Review the matrix before accepting a result. Assess broader coverage and permissions manually using the PR template. Sensitive findings belong in [SECURITY.md](SECURITY.md)'s private channel.

각 행에는 제공자, 규칙, 기대 상태, 설정 사본을 순서대로 넣습니다. 0은 전부 일치, 1은 불일치 또는 입력 오류이므로 판정표가 생성됐는지 확인하세요. 권한 및 다른 모듈은 PR 양식에 따라 별도 검토하고 민감한 내용은 비공개로 신고하세요.

