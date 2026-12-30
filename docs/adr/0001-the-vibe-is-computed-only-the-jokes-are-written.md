# ADR 0001: The vibe is computed; only the jokes are written

**Status:** Accepted
**Date:** 2026-12-30

## Context

Two runs on the same repository should not disagree about its vibe.

## Decision

1. The vibe, score and evidence come from commit times, commit messages, topics and activity.
2. A model, when configured, writes the summary and the roast, and cannot change the verdict.

## Consequences

The score is exactly as scientific as it sounds.
