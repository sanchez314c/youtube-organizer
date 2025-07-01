# Documentation Index

## Core Docs

| File | Description |
|---|---|
| [README.md](../README.md) | Project overview, features, quick usage |
| [SETUP.md](../SETUP.md) | Step-by-step Google Cloud + OAuth setup guide |
| [ARCHITECTURE.md](../ARCHITECTURE.md) | System design, pipeline stages, data flow |
| [PRD.md](PRD.md) | Product requirements document |

## Reference

| File | Description |
|---|---|
| [API_REFERENCE.md](API_REFERENCE.md) | CLI commands, environment variables, exit codes |
| [CONFIGURATION.md](CONFIGURATION.md) | Environment variables, directory layout, constants |
| [DATA_MODEL.md](DATA_MODEL.md) | JSON schemas for exports, analysis, proposals |
| [TECHSTACK.md](TECHSTACK.md) | Full technology stack with versions |

## Development

| File | Description |
|---|---|
| [DEVELOPMENT.md](DEVELOPMENT.md) | Dev setup, code organization, extension guide |
| [TESTING.md](TESTING.md) | Test structure, strategy, fixtures |
| [ERROR_HANDLING.md](ERROR_HANDLING.md) | Error categories, handling strategy, edge cases |
| [PERFORMANCE.md](PERFORMANCE.md) | API efficiency, rate limiting, quota budgeting |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Common issues and diagnostic commands |
| [CHANGELOG_GUIDE.md](CHANGELOG_GUIDE.md) | Changelog format and conventions |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Installation, platform scripts, security |

## Project Files

| File | Description |
|---|---|
| [../VERSION_MAP.md](../VERSION_MAP.md) | Version history and dependency versions |
| [../AGENTS.md](../AGENTS.md) | AI agent guidance for working in this codebase |
| [../CLAUDE.md](../CLAUDE.md) | Claude-specific project context |
| [../CONTRIBUTING.md](../CONTRIBUTING.md) | Contribution guidelines |
| [../CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) | Community standards |
| [../SECURITY.md](../SECURITY.md) | Security policy and vulnerability reporting |
| [../AUDIT_REPORT.md](../AUDIT_REPORT.md) | Code quality audit with findings and fixes |

## Pipeline Reference

| Stage | Command | Docs |
|---|---|---|
| Auth | `python yt_organizer.py auth` | SETUP.md |
| Export | `python yt_organizer.py export` | ARCHITECTURE.md, API_REFERENCE.md |
| Analyze | `python yt_organizer.py analyze` | ARCHITECTURE.md, DATA_MODEL.md |
| Propose | `python yt_organizer.py propose` | ARCHITECTURE.md, DATA_MODEL.md |
| Execute | `python yt_organizer.py execute` | ARCHITECTURE.md, API_REFERENCE.md |
| Status | `python yt_organizer.py status` | README.md |

## Run Scripts

| Script | Platform |
|---|---|
| `run-source-linux.sh` | Linux |
| `run-source-mac.sh` | macOS |
| `run-source-windows.bat` | Windows |
| `run-day2.sh` | Any (resume after API quota reset) |
