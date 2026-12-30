"""Vibe analyzer — classifies repo vibe with rules; a model may write the commentary."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, replace

from vibecheck.collector import RepoData

VIBES = [
    "chaotic genius",
    "enterprise bureaucracy",
    "solo founder at 2am",
    "over-engineered side project",
    "quiet professionalism",
    "abandoned dreams",
    "tutorial graveyard",
    "hype-driven development",
    "obsessive perfectionist",
    "corporate open-source theatre",
    "passionate amateur",
    "burnout in progress",
]


@dataclass
class VibeReport:
    repo: str
    vibe: str
    score: int
    summary: str
    evidence: list[str]
    roast: str
    rating: str


def analyze(data: RepoData) -> VibeReport:
    """Classify with rules, then let a model write better jokes if one is configured.

    The vibe, score, evidence and rating always come from the rules, so the same
    repository gets the same verdict with or without a key.
    """
    report = _rule_analyze(data)
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    return _with_commentary(data, report, api_key) if api_key else report


def _with_commentary(data: RepoData, report: VibeReport, api_key: str) -> VibeReport:
    """Replace the summary and roast with model prose. Any failure keeps the originals."""
    try:
        from openai import OpenAI

        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)

        prompt = f"""You are a brutally honest but funny senior engineer. A rule-based tool has already
classified this GitHub repo. Write the commentary for its verdict. Do not change the verdict.

Repo: {data.repo}
Verdict: {report.vibe} ({report.score}/100)
Evidence: {"; ".join(report.evidence)}
Description: {data.description or "none"}
Language: {data.language}

Recent commit messages:
{chr(10).join(f"- {m}" for m in data.commit_messages[:15])}

PR titles:
{chr(10).join(f"- {t}" for t in data.pr_titles[:8])}

Issue titles:
{chr(10).join(f"- {t}" for t in data.issue_titles[:8])}

README excerpt:
{data.readme_excerpt[:800]}

Respond with EXACTLY this format (no other text):
SUMMARY: <one punchy sentence describing the overall vibe>
ROAST: <one savage but affectionate roast line about this repo>"""

        response = client.chat.completions.create(
            model="openrouter/free",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        return _apply_commentary(report, response.choices[0].message.content or "")
    except Exception:  # noqa: BLE001 - the verdict stands on its own without the prose
        return report


def _apply_commentary(report: VibeReport, text: str) -> VibeReport:
    """Take the summary and roast from model output, and nothing else."""
    found = dict(re.findall(r"^\s*(SUMMARY|ROAST):\s*(\S.*)$", text, re.MULTILINE))
    return replace(
        report,
        summary=found.get("SUMMARY", report.summary).strip(),
        roast=found.get("ROAST", report.roast).strip(),
    )


def _rule_analyze(data: RepoData) -> VibeReport:
    """Rule-based vibe detection without LLM."""
    evidence = []
    scores: dict[str, int] = {v: 0 for v in VIBES}

    if data.days_since_last_commit > 365:
        scores["abandoned dreams"] += 40
        evidence.append(f"Last commit was {data.days_since_last_commit} days ago")
    elif data.days_since_last_commit > 90:
        scores["abandoned dreams"] += 20

    night_commits = sum(1 for h in data.commit_hours if h >= 22 or h <= 4)
    if data.commit_hours and night_commits / len(data.commit_hours) > 0.4:
        scores["solo founder at 2am"] += 35
        evidence.append(f"{night_commits}/{len(data.commit_hours)} commits after 10pm")

    bad_msgs = sum(
        1
        for m in data.commit_messages
        if m.lower() in ["fix", "wip", "update", "changes", "test", "asdf", ".", "misc"]
    )
    if bad_msgs > 5:
        scores["chaotic genius"] += 30
        evidence.append(f"{bad_msgs} commit messages with zero information content")

    if (
        any(t in ["kubernetes", "microservices", "distributed"] for t in data.topics)
        and data.stars < 50
    ):
        scores["over-engineered side project"] += 35
        evidence.append("Kubernetes topology for a project with fewer stars than my age")

    if data.contributor_count == 1 and data.stars > 100:
        scores["obsessive perfectionist"] += 25
        evidence.append(f"One contributor, {data.stars} stars — someone is very dedicated")

    if not evidence:
        scores["quiet professionalism"] += 30
        evidence.append("Suspiciously well-maintained — no red flags detected")

    top_vibe = max(scores, key=lambda k: scores[k])
    score = min(scores[top_vibe] + 50, 100)

    roasts = {
        "abandoned dreams": "The README has more ambition than the git log.",
        "solo founder at 2am": "The git blame is just one person slowly losing their mind.",
        "chaotic genius": "This code works and nobody knows why, including the author.",
        "over-engineered side project": (
            "A Dockerfile that could run a bank, for a project three people use."
        ),
        "quiet professionalism": "Distressingly normal. Seek help.",
        "obsessive perfectionist": "The kind of repo that makes you feel bad about your own repos.",
    }

    return VibeReport(
        repo=data.repo,
        vibe=top_vibe,
        score=score,
        summary=f"This repo is giving strong '{top_vibe}' energy.",
        evidence=[e for e in evidence if e][:3],
        roast=roasts.get(top_vibe, "Vibes are complicated here."),
        rating=f"{score // 20}/5 {top_vibe.split()[0]} moments",
    )
