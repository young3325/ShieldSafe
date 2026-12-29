# ShieldSafe

[English](README.md) · [한국어](README.ko.md) · [Apache-2.0](LICENSE) · v1.0.0-rc.1

**Turn release evidence into a prioritized security review.**

ShieldSafe is an Agent Skill and Python CLI for small web teams. Its 33 controls cover common web security, Next.js, Supabase and Vercel. The report answers five questions. Should the release wait? What should I fix first? What passed? What remains unknown? Which fixes passed retesting?

## v1.0.0-rc.1 distribution

**The initial local build is unsigned.** Treat it as a candidate until the publisher, platform runs and external review are confirmed. The [verification guide](skills/shield-safe/references/release.md) covers separate fingerprint confirmation, offline revocation policy and OpenSSH verification. The v1 manifest binds both ZIPs and the CycloneDX 1.6 file inventory. Never use a verifier from an untrusted archive.

Build from a reviewed checkout into a new directory. Repeat with a different directory and compare the printed manifest SHA-256 across machines. Builds use release-files.txt, UTF-8 with normalized line endings, fixed ZIP metadata and no compression. The inventory covers shipped files and both archives. Python, system OpenSSH, agent hosts and external scanners are supplied separately.

```sh
python -I -B tools/build.py dist/v1.0.0-rc.1
python -I -B tests/evaluate.py tests/cloud.json
python -I -B -m unittest discover -s tests -v
```

Review [test results](VALIDATION.md), [independent evaluation instructions](CONTRIBUTING.md) and [private reporting](SECURITY.md). Before publishing, check the main branch workflows on Linux, macOS and Windows, obtain independent review, enable private reports, then sign and reverify the final files. [Korean publisher walkthrough](PUBLISH.ko.md)

## Unified project review

Includes v0.1–v0.9. Run with Python 3.11+ from a trusted distribution. The first command examines the project. The second includes private evidence and explicit policy. Replace examples/app with the application root.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --lang en
python -I -B skills/shield-safe/scripts/audit.py examples/app --project 7 --inputs examples/audit/inputs --policy examples/audit/policy.json --lang en --format html > report.html
```

The first example returns 3 for missing production evidence. The second returns 1 for a release hold with an expired exception. Exit 0 means selected checks complete, 2 error, 4 accepted risk. Deployment approval remains separate.

- File markers and dependencies select web, Docker and agent checks. Cloud and scanner snapshots come from an explicit input folder. No automatic network requests or tool installs.
- Use --format md, html or json. Save JSON privately and pass --previous with the same project number for change tracking. Prefer UTF-8 output with PowerShell 7.4+ or Bash.
- Policy adds required checks and priority levels. Risk decisions use an owner, evidence, reason and expiry while retaining the underlying failure. Never trust a project-supplied policy without independent review.
- Reports contain fixed labels and pseudonymous IDs. Keep them private. The Skill does not provide OS sandboxing.

[Example report](examples/audit/report-en.html) · [Audit and policy guide](skills/shield-safe/references/audit.md) · [Security review](SECURITY.md) · [Validation](VALIDATION.md)

## Docker and cloud storage review


Review Dockerfiles, normalized Docker Compose JSON and container inspect JSON for selected user, privilege, filesystem and host sharing policies. Check AWS S3 public access blocks, Azure Storage transport and access settings, and Google Cloud Storage public access prevention and uniform access. Requires Python 3.11+ with no extra packages.

```sh
python -I -B skills/shield-safe/scripts/infra.py dockerfile examples/infra/Dockerfile --lang en
python -I -B skills/shield-safe/scripts/infra.py compose examples/infra/compose.json --lang en
python -I -B skills/shield-safe/scripts/infra.py inspect examples/infra/inspect.json --lang en
python -I -B skills/shield-safe/scripts/infra.py aws examples/infra/aws.json --lang en
python -I -B skills/shield-safe/scripts/infra.py azure examples/infra/azure.json --lang en
python -I -B skills/shield-safe/scripts/infra.py gcs examples/infra/gcs.json --lang en
```

Replace the example paths with authorized snapshots. Compose expects JSON rendered from trusted YAML. The Compose example intentionally exits 3 because two settings were omitted. Append --json for automation.

This module is offline. It never starts containers or contacts cloud accounts. Matching configuration cannot prove effective access. Keep sensitive exports outside source control.

[Preparing inputs and policy details](skills/shield-safe/references/infra.md) · [Validation results](VALIDATION.md)

## AI agent permissions and installed Skill verification


Review one Codex config.toml, Claude Code settings.json or .mcp.json, or Gemini CLI settings.json at a time. This offline review never changes permissions or launches an MCP server.

```sh
python -I -B skills/shield-safe/scripts/agents.py codex examples/agents/codex.toml --policy examples/agents/policy.json --lang en
python -I -B skills/shield-safe/scripts/agents.py claude examples/agents/claude.json --lang en
python -I -B skills/shield-safe/scripts/agents.py gemini examples/agents/gemini.json --lang en --json
```

- --policy limits declared server and tool names. --baseline compares the full parsed configuration with an independently approved file. The examples intentionally return 3 because no approved baseline is supplied.
- Review automatic approvals, broad permissions and possible inline credentials. Raw values and server names are omitted. Manage actual grants in the host.
- provenance.py checks a publisher signature with an independently trusted Ed25519 public key, compares the expected repository, commit and path, then verifies SHA-256 for all installed files. Without signed evidence the origin remains unverified.

[Allowlist, signing and verification guide](skills/shield-safe/references/agents.md) · [Validation results](VALIDATION.md)

## read-only hosted project checks

Use Python 3.11+. Existing local checks remain offline. Only the dedicated command below sends HTTPS GET requests to selected management APIs. Replace the example IDs with those of your production project. Either provider can be used independently.

```sh
python -I skills/shield-safe/scripts/hosted.py --live --prompt --supabase-ref abcdefghijklmnopqrst --lang en
python -I skills/shield-safe/scripts/hosted.py --live --prompt --vercel-project prj_Example --vercel-team team_Example --lang en
```

- **Four Supabase checks** cover refresh token rotation, email confirmation, double confirmation of address changes and database SSL enforcement. Use a management token with auth_config_read and database_ssl_config_read.
- **Three Vercel checks** cover Git fork protection, configured authentication or password protection scope and presence of bypass entries. Use a short-lived token with project read access. Omit --vercel-team if unnecessary.
- Combine the provider flags for one report. --prompt reads hidden input in your own terminal. Never paste tokens into chat. For noninteractive runs omit --prompt and inject SHIELDSAFE_SUPABASE_TOKEN and SHIELDSAFE_VERCEL_TOKEN from a secret manager. Append --json for structured output.
- Exit 0 means selected settings match, 1 a violation, 2 an error and 3 incomplete review. Missing authorization never passes. Effective access, RLS and protection of every deployment URL require separate verification.

[API and policy guide](skills/shield-safe/references/hosted.md) · [Pre-release validation and limitations](VALIDATION.md)

## GitHub Actions and signed history

- [Regression workflow](.github/workflows/test.yml) runs on pushes and pull requests. Pushes to main also test synthetic inputs with checksum-pinned scanner releases.
- [Ledger workflow](.github/workflows/ledger.yml) checks signed history changes on main against the preceding push. Recurrences and returning alerts produce GitHub error annotations and a run summary. No external messages are sent.
- This workflow checks OpenSSH Ed25519 signatures on the combined JSON ledger. Verification checks a trusted public key and recomputes recurrence counts. Local ledger generation still accepts unsigned input.
- The offline and ledger Ubuntu jobs use read-only repository permissions. After checkout and downloads, test and verification processes run unprivileged with a clean environment in a separate network namespace. They do not have full filesystem isolation.
- **Only publish synthetic examples.** Monitor real reports in a private repository. Configure SHIELDSAFE_PROJECT and SHIELDSAFE_PUBLIC_KEY variables and push signed snapshots. Never upload the private key.

[Signing, GitHub setup and exit codes](skills/shield-safe/references/integrity.md)

### Install across agents

Place the complete shield-safe folder from the skill ZIP in the location below with SKILL.md directly inside. These paths follow vendor documentation. They have not all been tested in a live agent session.

|Agent|User / 사용자|Project / 프로젝트|
|---|---|---|
|[Codex](https://developers.openai.com/codex/skills/)|`~/.agents/skills/shield-safe/`|`.agents/skills/shield-safe/`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`~/.claude/skills/shield-safe/`|`.claude/skills/shield-safe/`|
|[Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/)|`~/.gemini/skills/shield-safe/`|`.gemini/skills/shield-safe/`|
|[DeepSeek via Deep Code](https://github.com/deepseek-ai/awesome-deepseek-agent/blob/main/docs/deepcode.md)|`~/.agents/skills/shield-safe/`|`.deepcode/skills/shield-safe/`|

Use an Agent Skills host with local Python 3.11+ execution permission. Ordinary chat or model APIs do not install skills automatically. Gemini CLI also recognizes ~/.agents/skills/. Avoid duplicate installs. The CLI works without a model.

### Reproduce real-tool compatibility checks

Verified Windows JSON output from Gitleaks 8.30.1 and OSV-Scanner 2.8.1 using a dedicated rule and synthetic local database. Replace both executable paths with trusted installations.

```sh
python -I tests/compat.py --gitleaks /path/to/gitleaks --osv /path/to/osv-scanner
```

## Gitleaks and OSV-Scanner reports

Combine existing JSON exports offline with Python 3.11+. ShieldSafe does not install or run scanners. The synthetic example reduces four observations to two alerts. The second command compares the preceding snapshot and marks the Gitleaks alert absent while the OSV alert stays open.

```sh
python -I skills/shield-safe/scripts/findings.py --project 7 --release 1 --gitleaks examples/scans/gitleaks.json --osv examples/scans/osv.json --lang en
python -I skills/shield-safe/scripts/findings.py --project 7 --release 2 --previous examples/scans/r1.json --gitleaks examples/scans/empty-gitleaks.json --osv examples/scans/osv.json --lang en
```

### Use your own reports

1. Store redacted Gitleaks JSON arrays and OSV-Scanner JSON exports privately. Replace the example paths. Repeat each tool option for additional files.
2. Allocate one project number per environment and scan scope. Append `--json > ledger-1.json` to the first command. For the next release use `--previous ledger-1.json` and a higher release number. Write a fresh UTF-8 file each time. Prefer PowerShell 7+ on Windows.
3. Absent alerts await confirmation. Record `--confirm FULL-ID=E-71` only after an operator checks remediation evidence. Later matches reopen that ID.

Both examples intentionally exit 1 for current alerts. Exit 0 means both reports have no current alerts or unresolved gaps, 2 indicates invalid input and 3 indicates incomplete review. Current alerts take precedence over missing reports. Exit 0 never approves deployment.

Reports use pseudonymous IDs and indexes in place of raw values, paths and descriptions. Keep reports and history private. Python rules compute the result and the agent explains it. Owners verify authenticity and coverage. The 33 release controls remain independent.

[Matching, confirmation example and limits](skills/shield-safe/references/findings.md) · [Reopened alert example](examples/findings-en.md)

## local configuration checks

Use Python 3.11+ with no dependencies. The following commands read the sample app. Replace `examples/app` with your application root. Quote paths containing spaces.

```sh
python -I skills/shield-safe/scripts/config.py examples/app --lang en
python -I skills/shield-safe/scripts/config.py examples/app --platform next --platform vercel --lang en --json
```

|Platform|Files|Checks|
|---|---|---|
|Next.js|next.config.js, .mjs, .ts, .mts|Production browser source maps and powered-by header|
|Supabase|supabase/config.toml or config.jsonc|Refresh token rotation, email confirmation and double confirmation of address changes|
|Vercel|vercel.json|Global X-Content-Type-Options and Referrer-Policy|

All platforms are selected by default. Combine or select `--platform next`, `--platform supabase` and `--platform vercel`. Agent example: “Use $shield-safe to review local settings in examples/app.”

The example yields seven matches and LOCAL_MATCH (0). Policy violations yield HOLD (1), input errors return 2 and missing or ambiguous settings yield INCOMPLETE (3). Errors take precedence for exit codes.

**Local matches do not approve a release.** No dynamic code runs and no provider accounts or networks are contacted. Effective RLS, server authorization, preview protection and deployed responses require separate evidence. The 33-control release review below remains independent.

[Seven rules and limitations](skills/shield-safe/references/config.md) · [Local report](examples/config-en.md)

## Release evidence example

From the repository root, use Python 3.11+ with no additional packages. Substitute python3 if needed.

```sh
python -I skills/shield-safe/scripts/review.py examples/current.json --previous examples/prior.json --lang en
```

Expected exit code 1. Admin MFA passed its retest. User data authorization remains open. The dependency check errored. The release stays on hold. [Sample report](examples/sample-en.md)

## Review your release

1. Print a blank manifest. Save a copy in a trusted private directory using UTF-8.
2. Follow the evidence guide. Replace the numeric project and release IDs, select the environment and fill only documented outcomes. Keep original evidence private.
3. Run the review. Add --json for structured output or --previous with the previous input file to compare releases.

```sh
python -I skills/shield-safe/scripts/review.py --template
python -I skills/shield-safe/scripts/review.py private/current.json --lang en
```

[Evidence guide](skills/shield-safe/references/evidence.md) · [33 controls](skills/shield-safe/references/controls.tsv)

|Exit|Decision|Meaning|
|---|---|---|
|1|HOLD|At least one failure or unresolved baseline issue|
|3|INCOMPLETE|Missing checks, no passes, or non-production scope|
|2|Input error|Fix the input before relying on a result|
|0|REVIEW_COMPLETE|Production review recorded with at least one pass and all other controls passed or scoped out. Owner decides whether to deploy.|

These codes apply to review runs. Keep unresolved findings across releases. A new reference cannot prove a fix by itself.

## Install the Skill

Extract the skill ZIP into your agent's skills directory or copy the entire skills/shield-safe folder. For Codex, a personal install can use ~/.agents/skills/shield-safe/SKILL.md. Avoid nesting the folder twice. Start a fresh session and try the following request.

> Use $shield-safe to review examples/current.json against examples/prior.json and explain open release risks.

Run this example from the source repository. The skill ZIP includes the runner and references. The agent host may process data remotely. Share only sanitized records.

## Development and references

```sh
python -I -m unittest discover -s tests -v
```

[Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Agent Skills](https://agentskills.io/specification) · [OWASP ASVS](https://asvs.owasp.org/) · [Next.js](https://nextjs.org/docs/app/guides/authentication) · [Supabase](https://supabase.com/docs/guides/api/securing-your-api) · [Vercel](https://vercel.com/docs/deployment-protection)

The checklist is project-specific. It does not establish compliance with any standard.
