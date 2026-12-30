# Changelog

## [Unreleased]

## 2026-12-30

### Fixed
- With a model configured, the model picked the vibe and the score, so the verdict changed between runs. Rules decide both now.
- A repository that does not exist was given a vibe. It is now an error.

### Added
- This changelog.
- First architecture decision record: the vibe is computed; only the jokes are written.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.
