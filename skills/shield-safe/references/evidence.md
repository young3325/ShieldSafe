# Evidence contract · 증빙 작성 기준

Use a trusted private register. Each E-number points to one reviewed artifact or review record. Keep owner, date, environment, exact release, scope, method, observed outcome and location there. Never include private material in the manifest. Use fresh records for each release. A single record may support multiple controls if it covers each explicitly.

비공개 증빙 대장에 담당자, 확인일, 환경, 릴리스, 범위, 확인 방법, 결과, 원본 위치를 기록합니다. JSON에는 대장 번호만 적습니다. 오래된 자료나 환경이 다른 자료로 통과 처리하지 마세요. 증빙의 진위와 최신성은 검토자가 판단합니다.

|Source|Minimum evidence / 최소 증빙|
|---|---|
|settings|Reviewed effective settings for the target environment / 대상 환경에서 실제 적용 중인 설정|
|test|Approved test record with expected and observed results / 승인된 테스트의 기대 결과와 실제 결과|
|scan|Completed external tool report with version, coverage and reviewed alerts / 외부 도구 버전·범위·완료 여부·경고 검토 기록|
|record|Dated owner review or operational record / 날짜가 있는 담당자 검토 또는 운영 기록|
|scope|Documented reason why the feature is absent / 기능이 없어 적용되지 않는 근거|

For Next.js, review authorization at the data boundary and server operations. UI visibility alone is insufficient. For Supabase verify effective grants, exposed schemas and row policies separately. Publishable and legacy anon keys can be public. Secret and service_role keys must remain on the server. Confirm Vercel preview settings independently of production.

Next.js는 화면 표시 여부와 서버 권한을 구분합니다. Supabase는 공개 스키마, 실제 권한, 행 정책을 별도로 확인합니다. 공개용 키와 기존 anon 키만으로 유출을 단정하지 않습니다. Vercel 미리보기와 운영 설정은 각각 검토합니다.

## JSON

UTF-8, at most 128 KiB. No additional fields or duplicate keys. Use positive integers up to 99999999 for project and release. Environment is local, staging or production. Checks are keyed by the IDs in controls.tsv. Omitted controls become NOT_VERIFIED.

UTF-8 JSON 최대 128 KiB입니다. 추가 필드와 중복 키는 허용하지 않습니다. project와 release는 1~99999999 범위의 정수입니다. environment는 local, staging, production 중 선택합니다. 누락 항목은 NOT_VERIFIED입니다.

```json
{
  "project": 7, "release": 2, "environment": "production",
  "checks": {
    "AUTH01": {"status":"PASS", "source":"settings", "ref":"E-12"},
    "ACCESS01": {"status":"FAIL", "source":"test", "ref":"E-13"},
    "AI01": {"status":"NOT_APPLICABLE", "source":"scope", "ref":"E-14"},
    "DEP01": {"status":"ERROR"}
  }
}
```

PASS and FAIL require the exact source from the catalog and E- followed by 1–6 digits without leading zeros. NOT_APPLICABLE requires scope and a reference. For all other states provide status only.

PASS와 FAIL은 목록의 source와 증빙 번호(E- 뒤 숫자 1~6자리)가 필요합니다. NOT_APPLICABLE은 scope와 증빙 번호가 필요합니다. 나머지는 status만 입력합니다.

- REVIEW_REQUIRED — ambiguous evidence / 판단 보류
- NOT_VERIFIED — no evidence / 증빙 부족
- ERROR — collection failed / 확인 과정 오류
- SKIPPED — intentionally omitted / 의도적으로 생략

Compare only a lower release number from the same project and environment. A prior FAIL remains OPEN unless a current PASS supplies a different evidence ID. Only one baseline is compared. Carry unresolved FAIL entries forward in your register and manifest until retested. Without a baseline no historical closure is assessed. HIGH and MEDIUM indicate triage order, not measured impact.

동일 프로젝트·환경의 더 낮은 릴리스 번호와 비교합니다. 기존 FAIL은 다른 증빙 번호로 PASS를 기록해야 재검증 통과입니다. 한 번에 이전 파일 하나만 비교하므로 미해결 FAIL은 대장과 다음 입력에도 유지하세요. 이전 파일이 없으면 과거 문제 해결을 판정하지 않습니다. HIGH와 MEDIUM은 검토 순서입니다.
