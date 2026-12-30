# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/vibe-check-cli/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

Reads public repository metadata from GitHub. `GITHUB_TOKEN` is optional and only raises rate limits. With `OPENROUTER_API_KEY` set, commit messages, pull request and issue titles and README text are sent to OpenRouter, a third party.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
