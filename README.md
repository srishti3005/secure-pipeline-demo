# Secure CI/CD Pipeline Demo

A small, **intentionally vulnerable** Flask application wired up with an
automated security scanning pipeline (SAST, dependency scanning, secret
scanning) using **free, open-source tools**: [Semgrep](https://semgrep.dev/),
[Trivy](https://aquasecurity.github.io/trivy/), and
[Gitleaks](https://github.com/gitleaks/gitleaks) — all run via GitHub Actions.

## Why this project exists

This is a portfolio project demonstrating how security gets built into an
SDLC pipeline rather than bolted on afterward: every push/PR to `main`
automatically triggers static analysis, dependency vulnerability scanning,
and secret detection, and the build **fails** if high-severity issues are
found.

## What's inside

| File | Purpose |
|---|---|
| `app.py` | Deliberately vulnerable Flask app (SQLi, hardcoded secret, insecure deserialization, command injection, debug mode) |
| `requirements.txt` | Pinned to older dependency versions with known CVEs, for Trivy to catch |
| `.github/workflows/security-scan.yml` | CI pipeline: Semgrep (SAST) + Trivy (dependency/fs scan) + Gitleaks (secret scan) |

## Vulnerabilities deliberately included

| # | Vulnerability | OWASP Top 10 Category | Where |
|---|---|---|---|
| 1 | SQL Injection | A03:2021 – Injection | `get_user()` |
| 2 | Hardcoded secret | A02:2021 – Cryptographic Failures | `API_SECRET_KEY` |
| 3 | Insecure Deserialization | A08:2021 – Software & Data Integrity Failures | `load_session()` |
| 4 | Command Injection | A03:2021 – Injection | `ping_host()` |
| 5 | Debug mode enabled | A05:2021 – Security Misconfiguration | `app.run(debug=True)` |

Each of these is caught by the pipeline (Semgrep flags 1–5 via static rules,
Trivy flags outdated/CVE-affected dependencies, Gitleaks flags the hardcoded
key pattern).

## How the pipeline works

On every push or pull request to `main`, three parallel jobs run:

1. **Semgrep** — runs the OWASP Top 10, security-audit, and secrets rulesets
   against the codebase.
2. **Trivy** — scans the filesystem/dependencies for known CVEs and fails
   the build on CRITICAL/HIGH severity findings.
3. **Gitleaks** — scans the full git history for accidentally committed
   secrets/credentials.

Results appear directly in the **Actions** tab of the repo and as a
downloadable artifact for Semgrep findings.

## Running it locally

```bash
# Install tools
pip install semgrep
brew install trivy      # or see trivy docs for your OS
brew install gitleaks    # or see gitleaks docs for your OS

# Run scans
semgrep --config p/owasp-top-ten --config p/security-audit --config p/secrets .
trivy fs .
gitleaks detect
```

## What I'd do next (roadmap)

- Add SARIF upload so findings show up natively in GitHub's Security tab
- Add a `docker-compose.yml` + Trivy image scanning stage
- Fix each vulnerability in a follow-up commit with before/after diffs, to
  show remediation as well as detection

---
*This app is intentionally insecure and exists solely for demonstrating a
security scanning pipeline. Do not deploy it.*
