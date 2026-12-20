# Security

Interfig Jobwise is a capstone prototype. It has not yet undergone an independent security audit and should not be treated as production-ready.

## Reporting a vulnerability

Please do not publish exploit details, credentials or personal data in a public issue. If GitHub private vulnerability reporting is enabled for this repository, use that channel. Otherwise, contact the repository owner privately through the GitHub profile at https://github.com/BigBillions.

## Secret handling

- Never commit a real `.env` file, API key, password, SMTP credential, payment key or webhook secret.
- The repository's `.gitignore` excludes `.env` and local instance data.
- `.env.example` contains placeholders only. Replace them locally; do not put real values in tracked files.
- If a credential is accidentally committed, revoke or rotate it immediately. Deleting it in a later commit does not remove it from Git history.

## Prototype protections

The code includes password hashing, login lockout, email confirmation, optional two-factor login with single-use backup codes, timed password-reset links, CSRF protection, per-user record checks, server-side Flutterwave transaction verification, and production-mode HTTPS/security-header settings.

The Learn virtual labs use constrained application logic and are not intended to execute arbitrary user-submitted code.

These controls do not replace a professional security assessment. Review authentication, authorisation, session handling, deployment configuration, dependency vulnerabilities, data retention and privacy before using real users or production credentials.

## Demo mode

With `DEMO_MODE=1`, Jobwise uses bundled sample jobs and disables real email and payment operations. AI is disabled by default in demo mode. Sample listings are fictional and must not be presented as real vacancies.
