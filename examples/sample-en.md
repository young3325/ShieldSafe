# ShieldSafe v1.0.0-rc.1

P7 · R2 · production

## 1. Should I deploy?
**HOLD** — Resolve open failures before release.

Reported evidence only. No security guarantee.

PASS 1 · FAIL 1 · REVIEW_REQUIRED 1 · NOT_VERIFIED 26 · ERROR 1 · SKIPPED 1 · NOT_APPLICABLE 2

## 2. What needs fixing first?

|ID|Priority|Status|Required evidence / ref|Control or next action|
|---|---|---|---|---|
|ACCESS01|HIGH|FAIL|test / E-4|Confirm users can access only authorized records|

## 3. What passed?

|ID|Priority|Status|Required evidence / ref|Control or next action|
|---|---|---|---|---|
|AUTH01|HIGH|PASS|settings / E-3|Enforce MFA for privileged accounts|

## 4. What remains unverified?

|ID|Priority|Status|Required evidence / ref|Control or next action|
|---|---|---|---|---|
|AUTH02|HIGH|NOT_VERIFIED|test / -|Confirm logout and suspension revoke access|
|AUTH03|HIGH|NOT_VERIFIED|settings / -|Restrict OAuth redirects to approved destinations|
|ACCESS02|HIGH|NOT_VERIFIED|test / -|Verify organization boundaries for shared data|
|ACCESS03|HIGH|NOT_VERIFIED|test / -|Enforce privileged actions on the server|
|DATA01|HIGH|NOT_VERIFIED|settings / -|Restrict private file storage permissions|
|DATA03|HIGH|NOT_VERIFIED|settings / -|Require encrypted transport for sensitive data|
|WEB01|HIGH|NOT_VERIFIED|test / -|Validate submitted data on the server|
|WEB02|HIGH|NOT_VERIFIED|test / -|Ensure browser output is encoded for its context|
|WEB03|HIGH|NOT_VERIFIED|test / -|Protect cookie-based changes against CSRF|
|WEB05|HIGH|NOT_VERIFIED|test / -|Deny access when permission checks fail unexpectedly|
|BILL01|HIGH|NOT_VERIFIED|test / -|Verify prices and entitlements on the server|
|BILL02|HIGH|NOT_VERIFIED|test / -|Verify webhook signatures and prevent duplicate processing|
|DEP01|HIGH|ERROR|scan / -|Resolve confirmed high-risk dependency alerts for the release|
|DEP02|HIGH|NOT_VERIFIED|scan / -|Resolve confirmed secret exposures and rotate exposed keys|
|CI01|HIGH|NOT_VERIFIED|settings / -|Restrict CI permissions and isolate untrusted contributions|
|OPS01|HIGH|NOT_VERIFIED|record / -|Confirm a successful recovery drill for current backups|
|OPS03|HIGH|NOT_VERIFIED|record / -|Review access removal for former team members|
|NEXT01|HIGH|NOT_VERIFIED|test / -|Enforce authorization in Server Actions and Route Handlers|
|NEXT02|HIGH|NOT_VERIFIED|test / -|Exclude secrets and other users' data from client payloads and caches|
|SUPA01|HIGH|NOT_VERIFIED|settings / -|Confirm exposed schemas and role grants match policy|
|SUPA02|HIGH|NOT_VERIFIED|test / -|Confirm row policies enforce the intended access matrix|
|SUPA03|HIGH|NOT_VERIFIED|record / -|Keep secret and service_role credentials server-side|
|VERCEL01|HIGH|NOT_VERIFIED|settings / -|Separate preview and production secrets|
|DATA02|MEDIUM|NOT_VERIFIED|record / -|Document retention and deletion of personal data|
|WEB04|MEDIUM|REVIEW_REQUIRED|settings / -|Limit request rates and payload sizes|
|WEB06|MEDIUM|NOT_VERIFIED|test / -|Keep internal error details out of responses|
|DEP03|MEDIUM|NOT_VERIFIED|record / -|Review lockfile changes and dependency provenance|
|OPS02|MEDIUM|SKIPPED|test / -|Verify alert delivery without sensitive log data|
|VERCEL02|MEDIUM|NOT_VERIFIED|settings / -|Restrict access to non-public preview deployments|

## Out of scope

|ID|Priority|Status|Required evidence / ref|Control or next action|
|---|---|---|---|---|
|AI01|HIGH|NOT_APPLICABLE|scope / E-5|Require approval for sensitive agent actions|
|AI02|MEDIUM|NOT_APPLICABLE|scope / E-5|Set per-user model quotas and budget limits|

## 5. Did the fixes pass retesting?

R1 → R2
- AUTH01 · RETEST_PASS
- ACCESS01 · OPEN
