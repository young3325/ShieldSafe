<h1 align="center">🛡️ ShieldSafe</h1>
<p align="center"><strong>Minimum security checks before you ship an AI-built app</strong></p>
<p align="center"><kbd>v1.0.0-rc.1</kbd> <kbd>Python 3.11+</kbd> <kbd>Offline by default</kbd> <kbd>Apache-2.0</kbd></p>
<p align="center"><b>English</b> · <a href="README.ko.md">한국어</a> · <a href="GUIDE.md">User guide</a> · <a href="VALIDATION.md">Validation</a> · <a href="SECURITY.md">Report a security issue</a></p>

Built a web app with AI and wondering what to check first? ShieldSafe puts the settings it could check, the problems it found and the evidence still missing in one report. Run it in a terminal or install it as an Agent Skill.

> [!IMPORTANT]
> **Unsigned release candidate.** Start with reviewed source and a test project. Local checks need no API key or third-party Python packages.

[Quick start](#quick-start) · [Read the result](#read-the-result) · [Before you ship](#before-you-ship) · [More tools](#more-tools)

## Quick start

Extract the source ZIP and run this command from the directory containing the README with Python 3.11 or later.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang en
```

**Sample result**  ·  `INCOMPLETE`  ·  7 passed  ·  3 unverified

Seven local settings match the checks. Production evidence, a Gitleaks report and an OSV-Scanner report are missing. Exit code 3 is expected.

Replace `examples/app` with the absolute path to your app. Keep ShieldSafe outside the project you inspect.

```sh
python -I -B skills/shield-safe/scripts/audit.py "/home/me/my-app" --baseline --lang en
```

<details>
<summary>Use Codex, Claude Code or Gemini CLI</summary>

Follow the [installation guide](GUIDE.md#install-across-agents) to install a reviewed copy of the shield-safe folder. In a fresh session, try this request.

> Use ShieldSafe with --baseline on this project. Separate release blockers, priority fixes and missing evidence. Keep the review offline and leave my files unchanged.

Check the host's data sharing settings. Keep raw reports and private keys out of chat.

</details>

## Read the result

| Report | Next step |
|---|---|
| `HOLD` · 1 | Pause release, fix high-priority failures and rerun. |
| `INCOMPLETE` · 3 | Supply missing evidence and review unresolved items. |
| `ACCEPTED_RISK` · 4 | Check the owner and expiry of each accepted risk. |
| `REVIEW_COMPLETE` · 0 | Selected checks are complete. A human decides whether to ship. |
| Input or processing error · 2 | Correct the paths or data format and retry. |

## Before you ship

| Question | What ShieldSafe reviews |
|---|---|
| Did a secret enter the codebase? | A supplied [Gitleaks report](GUIDE.md#gitleaks-and-osv-scanner-reports). |
| Did a scanner flag vulnerable dependencies? | A separately generated OSV-Scanner report. |
| Are application settings appropriate? | Supported declarations in detected Next.js, Supabase and Vercel configs. |
| Did you test sign-in and data boundaries? | [Production evidence](GUIDE.md#release-evidence-example). Record actual tests that users cannot access one another's data. |
| Do AI tools have excessive access? | Declared permissions in supported local agent and MCP configurations. |

`--baseline` never installs or launches scanners. Put `gitleaks.json`, `osv.json` and `evidence.json` in a private directory. Supply it with `--inputs` and pass the matching numeric `--project` ID. [Inputs and policies](skills/shield-safe/references/audit.md)

## More tools

- [Docker and cloud](GUIDE.md#docker-and-cloud-storage-review) · Container privileges and storage snapshots
- [Hosted checks](GUIDE.md#read-only-hosted-project-checks) · Explicitly requested Supabase and Vercel management API reads
- [GitHub Actions](GUIDE.md#github-actions-and-signed-history) · Automated tests and recurrence tracking
- [Release verification](skills/shield-safe/references/release.md) · Signatures and SBOM

[Release notes](RELEASE.md) · [Contributing](CONTRIBUTING.md) · [Apache-2.0](LICENSE)
