# ShieldSafe v1.0.0-rc.1

P7 · R2 · production

## 1. 지금 배포해도 될까요?
**HOLD** — 미해결 문제로 배포 보류를 권고합니다.

제출한 증빙 기록 기준이며 안전을 보증하지 않습니다.

PASS 1 · FAIL 1 · REVIEW_REQUIRED 1 · NOT_VERIFIED 26 · ERROR 1 · SKIPPED 1 · NOT_APPLICABLE 2

## 2. 무엇을 먼저 수정해야 할까요?

|ID|우선순위|상태|필요 증빙 / 번호|확인 기준 또는 다음 조치|
|---|---|---|---|---|
|ACCESS01|HIGH|FAIL|test / E-4|허용된 사용자 데이터만 접근 가능한지 확인하세요|

## 3. 어떤 항목이 통과했나요?

|ID|우선순위|상태|필요 증빙 / 번호|확인 기준 또는 다음 조치|
|---|---|---|---|---|
|AUTH01|HIGH|PASS|settings / E-3|관리자 계정에 다중 인증을 강제하세요|

## 4. 무엇이 아직 미확인인가요?

|ID|우선순위|상태|필요 증빙 / 번호|확인 기준 또는 다음 조치|
|---|---|---|---|---|
|AUTH02|HIGH|NOT_VERIFIED|test / -|로그아웃과 계정 정지 후 접근 차단을 확인하세요|
|AUTH03|HIGH|NOT_VERIFIED|settings / -|OAuth 이동 주소를 승인된 대상으로 제한하세요|
|ACCESS02|HIGH|NOT_VERIFIED|test / -|조직 간 공유 데이터의 접근 범위를 검증하세요|
|ACCESS03|HIGH|NOT_VERIFIED|test / -|서버에서 관리자 작업 권한을 확인하세요|
|DATA01|HIGH|NOT_VERIFIED|settings / -|비공개 파일 저장소 권한을 제한하세요|
|DATA03|HIGH|NOT_VERIFIED|settings / -|민감정보 전송 시 암호화 연결을 강제하세요|
|WEB01|HIGH|NOT_VERIFIED|test / -|서버에서 입력값의 형식과 범위를 검증하세요|
|WEB02|HIGH|NOT_VERIFIED|test / -|브라우저 출력 위치에 맞는 인코딩을 확인하세요|
|WEB03|HIGH|NOT_VERIFIED|test / -|쿠키 인증을 사용하는 변경 요청에 CSRF 방어를 적용하세요|
|WEB05|HIGH|NOT_VERIFIED|test / -|권한 확인 중 오류가 발생하면 접근을 차단하세요|
|BILL01|HIGH|NOT_VERIFIED|test / -|서버에서 결제 가격과 이용 권한을 검증하세요|
|BILL02|HIGH|NOT_VERIFIED|test / -|웹훅 서명 검증과 중복 처리 방지를 확인하세요|
|DEP01|HIGH|ERROR|scan / -|릴리스 의존성의 확인된 고위험 경고를 해결하세요|
|DEP02|HIGH|NOT_VERIFIED|scan / -|확인된 비밀정보 노출을 제거하고 키를 교체하세요|
|CI01|HIGH|NOT_VERIFIED|settings / -|CI 권한을 제한하고 외부 기여 코드 실행을 격리하세요|
|OPS01|HIGH|NOT_VERIFIED|record / -|현재 백업의 복구 훈련 성공 기록을 확인하세요|
|OPS03|HIGH|NOT_VERIFIED|record / -|퇴사자와 계약 종료자의 권한 회수 기록을 검토하세요|
|NEXT01|HIGH|NOT_VERIFIED|test / -|Server Actions와 Route Handlers에서 권한을 확인하세요|
|NEXT02|HIGH|NOT_VERIFIED|test / -|클라이언트 응답과 캐시에서 비밀정보와 타인 데이터를 제외하세요|
|SUPA01|HIGH|NOT_VERIFIED|settings / -|외부 공개 스키마와 역할별 권한을 정책에 맞추세요|
|SUPA02|HIGH|NOT_VERIFIED|test / -|행 수준 정책이 역할별 접근 범위를 지키는지 확인하세요|
|SUPA03|HIGH|NOT_VERIFIED|record / -|secret 및 service_role 키를 서버에서만 사용하세요|
|VERCEL01|HIGH|NOT_VERIFIED|settings / -|미리보기와 운영 환경의 비밀정보를 분리하세요|
|DATA02|MEDIUM|NOT_VERIFIED|record / -|개인정보 보관 기한과 삭제 절차를 기록하세요|
|WEB04|MEDIUM|REVIEW_REQUIRED|settings / -|요청 빈도와 본문 크기를 제한하세요|
|WEB06|MEDIUM|NOT_VERIFIED|test / -|오류 응답에서 내부 정보를 제외하세요|
|DEP03|MEDIUM|NOT_VERIFIED|record / -|잠금 파일 변경과 패키지 출처를 검토하세요|
|OPS02|MEDIUM|SKIPPED|test / -|로그에 민감정보가 없는지와 경보 전달을 확인하세요|
|VERCEL02|MEDIUM|NOT_VERIFIED|settings / -|비공개 미리보기 배포의 접근 권한을 제한하세요|

## 적용 제외

|ID|우선순위|상태|필요 증빙 / 번호|확인 기준 또는 다음 조치|
|---|---|---|---|---|
|AI01|HIGH|NOT_APPLICABLE|scope / E-5|에이전트의 민감한 작업에 승인 절차를 적용하세요|
|AI02|MEDIUM|NOT_APPLICABLE|scope / E-5|사용자별 모델 사용량과 비용을 제한하세요|

## 5. 수정 후 재검증을 통과했나요?

R1 → R2
- AUTH01 · RETEST_PASS
- ACCESS01 · OPEN
