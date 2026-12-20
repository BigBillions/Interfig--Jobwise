# Security

This is a prototype. Please report any vulnerability privately to **[add your official email]** instead of opening a public issue.
Never commit real secrets: `.env` is git-ignored. In demo mode no real emails, payments or outside calls are made.

Built-in protections: hashed passwords, login lockout, email confirmation, optional two-factor login with single-use backup codes,
single-use password-reset links, CSRF protection on every form, signed Flutterwave payment verification, per-user data isolation,
no execution of user-submitted code in the Learn labs, and (in production mode) enforced HTTPS, HSTS, secure cookies and a strict content security policy.
