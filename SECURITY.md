# Security and privacy policy

Tangent handles location, identity and private messages, so security and privacy reports are taken seriously and handled before anything else.

## Reporting a vulnerability

**Please do not open a public issue.** Use GitHub's private reporting instead:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability**.
3. Describe the problem, how to reproduce it, and what an attacker could learn or do.

Only the maintainers see the report. We aim to acknowledge it within **3 days**, share an assessment within **7 days**, and release a fix as soon as possible, crediting you if you wish.

Especially welcome:

- Any way to learn **who** another person is, or **where** they are, before both said yes
- Any way to read another person's chat, profile, friends, travel city or event membership
- Ways around the rate limits, login, logout, token expiry or account deletion
- Anything that keeps data longer than [docs/PRIVACY.md](docs/PRIVACY.md) promises

## Supported versions

| Version | Supported |
|---|---|
| `main` and the latest release | Yes |
| Older releases | No; please upgrade |

## Safe harbour

We will not take legal action against people who, in good faith, look for and report vulnerabilities, as long as they do not access other people's data beyond what is needed to show the problem, do not disrupt the service, and give us reasonable time to fix it before telling others. Please test against your own deployment (see [docs/SELF_HOSTING.md](docs/SELF_HOSTING.md)), not the public demo server.

## For maintainers

Turn on **private vulnerability reporting** in the repository settings (Settings, Code security), along with Dependabot alerts and secret scanning.
