"""Complexity routing: choose Haiku / Sonnet / Opus for a question.

Two stages, cheapest first (the user asked to keep API spend modest):

1. A free, local heuristic scores the question against the subject's ``router_keywords``
   plus a few structural signals (proof requests, length). This handles the large majority
   of questions with no API call.
2. Only when the heuristic is genuinely undecided does an optional, tiny Haiku call act as a
   tie-breaker. It is gated by ``settings.use_classifier_tiebreak`` and silently skipped if
   no API key is configured.

The function returns the chosen tier, the concrete model id, and a short human-readable reason
that the UI shows ("Answered with Sonnet — calculus-level question").
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from app.config import settings
from app.subjects.registry import Subject, Topic

TIER_ORDER = {"haiku": 0, "sonnet": 1, "opus": 2}
TIER_LABEL = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus"}

# Structural signals that push difficulty up regardless of subject.
_PROOF_RE = re.compile(
    r"\b(prove|proof|derive|derivation|show that|rigor|why is|justify|theorem|lemma)\b",
    re.I,
)


@dataclass(frozen=True)
class Routing:
    tier: str
    model: str
    reason: str

    @property
    def label(self) -> str:
        return TIER_LABEL.get(self.tier, self.tier.capitalize())


def bump_for_attachments(routing: "Routing") -> "Routing":
    """Ensure at least the vision-capable Sonnet tier when files are attached."""
    if routing.tier == "haiku":
        return Routing("sonnet", _model_for("sonnet"), routing.reason + " · with attachment")
    return Routing(routing.tier, routing.model, routing.reason + " · with attachment")


def _model_for(tier: str) -> str:
    return {
        "haiku": settings.model_haiku,
        "sonnet": settings.model_sonnet,
        "opus": settings.model_opus,
    }.get(tier, settings.model_sonnet)


def _keyword_tier(text: str, subject: Subject | None) -> tuple[str | None, str | None]:
    """Highest-difficulty tier whose keywords appear in *text*. Returns (tier, matched)."""
    if subject is None:
        return None, None
    low = text.lower()
    # Check most-difficult first so "eigenvalue" wins over a stray "add".
    for tier in ("opus", "sonnet", "haiku"):
        for kw in subject.router_keywords.get(tier, []):
            if kw in low:
                return tier, kw
    return None, None


def classify(
    question: str,
    *,
    subject: Subject | None = None,
    topic: Topic | None = None,
) -> Routing:
    """Pick a tier for *question*. Pure-local unless a tie-break call is needed."""
    text = question.strip()

    kw_tier, matched = _keyword_tier(text, subject)
    proofy = bool(_PROOF_RE.search(text))
    longish = len(text) > 320  # multi-part / involved questions

    # Topic context is a strong prior (the student clicked "Ask" on a specific topic).
    prior = topic.tier if topic else None

    candidates: list[str] = []
    if kw_tier:
        candidates.append(kw_tier)
    if prior:
        candidates.append(prior)
    if proofy:
        candidates.append("opus")
    if longish and not candidates:
        candidates.append("sonnet")

    if candidates:
        tier = max(candidates, key=lambda t: TIER_ORDER[t])
        reason = _reason(tier, matched=matched, proofy=proofy, topic=topic)
        return Routing(tier, _model_for(tier), reason)

    # Heuristic is undecided — optionally consult a tiny Haiku classifier.
    if settings.use_classifier_tiebreak and settings.has_anthropic:
        tier = _classifier_tiebreak(text)
        if tier:
            return Routing(tier, _model_for(tier), f"Classified as {TIER_LABEL[tier]}-level")

    # Safe default: Sonnet handles most general questions well.
    return Routing("sonnet", _model_for("sonnet"), "General question")


def _reason(tier: str, *, matched: str | None, proofy: bool, topic: Topic | None) -> str:
    if proofy and tier == "opus":
        return "Proof / rigorous reasoning"
    if topic is not None:
        return f"{topic.name} question"
    if matched:
        return f"Recognised an advanced topic ({matched})" if tier == "opus" else (
            f"Intermediate topic ({matched})" if tier == "sonnet" else f"Basic arithmetic ({matched})"
        )
    return f"{TIER_LABEL[tier]}-level question"


def _classifier_tiebreak(text: str) -> str | None:
    """One cheap Haiku call returning 1/2/3 -> haiku/sonnet/opus. Best-effort."""
    try:
        from app.llm.client import get_client

        client = get_client()
        if client is None:
            return None
        msg = client.messages.create(
            model=settings.model_haiku,
            max_tokens=5,
            system=(
                "Rate the difficulty of a math question on a 1-3 scale and reply with ONLY the "
                "digit. 1 = arithmetic/basic algebra. 2 = calculus/trig/statistics/standard "
                "linear algebra. 3 = proofs, analysis, advanced/abstract linear algebra."
            ),
            messages=[{"role": "user", "content": text[:600]}],
        )
        digit = "".join(ch for ch in (msg.content[0].text if msg.content else "") if ch.isdigit())
        return {"1": "haiku", "2": "sonnet", "3": "opus"}.get(digit[:1] or "")
    except Exception:
        return None
