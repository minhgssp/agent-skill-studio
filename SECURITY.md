# Security Policy

## Reporting a Vulnerability or Sensitive Data Leak

If you spot a security issue, unintended secret, or personal/internal data leak in this public repository, please open a **private security advisory** on GitHub or report it responsibly without posting secrets in public issues.

## Automated Safety Gate

Contributors should run the automated verification script before every pull request:

```bash
python scripts/verify_public_safety.py --json
```

All PRs and pushes to `main` are also checked by GitHub Actions (`.github/workflows/ci.yml`).
