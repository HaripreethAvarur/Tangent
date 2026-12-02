# Governance

Tangent started as a student project at the University of Michigan (CSE 598, Fall 2026) and is run in the open.

## Maintainers

| Name | GitHub | Focus |
|---|---|---|
| Haripreeth Avarur | [@HaripreethAvarur](https://github.com/HaripreethAvarur) | Project lead, backend, app |

Maintainers review and merge pull requests, triage issues, cut releases, and enforce the [Code of Conduct](CODE_OF_CONDUCT.md).

Core contributors so far include [@keisha9](https://github.com/keisha9), who built the first chat on a real device and found the keyboard and setup problems now fixed for everyone.

## How decisions are made

- **Small changes** (fixes, tests, docs, translations): any maintainer can approve and merge once CI passes.
- **Behaviour changes** (new features, new data, changed matching rules): open an issue with the feature template first. If no maintainer objects within a week, it is accepted (lazy consensus).
- **Anything touching privacy** (new data, longer retention, new ways for people to see each other): needs an update to [docs/PRIVACY.md](docs/PRIVACY.md) with tests, and approval from the project lead.

## Becoming a maintainer

Contributors who have made several good pull requests and helped others in issues can be invited by the existing maintainers.

## Releases

Releases follow [semantic versioning](https://semver.org): `MAJOR.MINOR.PATCH`. Changes are listed in [CHANGELOG.md](CHANGELOG.md), and each release is a git tag (`v2.1.0`).
