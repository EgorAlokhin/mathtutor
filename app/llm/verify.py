"""Deterministic verification of the tutor's computational claims with SymPy.

The model may emit a fenced ```verify block (see app/llm/prompts.py). We parse it and
re-compute the result independently. The point is anti-hallucination: a confident answer
that fails an independent symbolic check is flagged to the student instead of trusted.

Everything here is defensive — any parse/compute error yields an "unchecked" status, never a
crash. A wrong claim yields "contradiction", which the UI surfaces prominently.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

_VERIFY_BLOCK_RE = re.compile(r"```verify\s*(\{.*?\})\s*```", re.S)

# Status values, in order of severity for the UI.
OK = "verified"
CONTRADICTION = "contradiction"
UNCHECKED = "unchecked"


@dataclass(frozen=True)
class VerifyResult:
    status: str          # OK | CONTRADICTION | UNCHECKED
    detail: str          # short human-readable explanation
    op: str = ""

    @property
    def checked(self) -> bool:
        return self.status in (OK, CONTRADICTION)


def extract_directive(answer: str) -> dict[str, Any] | None:
    """Return the parsed verify directive from a model answer, or None."""
    m = _VERIFY_BLOCK_RE.search(answer)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
        return d if isinstance(d, dict) else None
    except json.JSONDecodeError:
        return None


def strip_directive(answer: str) -> str:
    """Remove the verify block so it is not shown to the student."""
    return _VERIFY_BLOCK_RE.sub("", answer).strip()


def verify(answer: str) -> VerifyResult | None:
    """Check the answer's verify directive, if any. None means there was nothing to check."""
    directive = extract_directive(answer)
    if directive is None:
        return None
    op = str(directive.get("op", "")).lower()
    try:
        return _dispatch(op, directive)
    except Exception as exc:  # never let a checker crash a response
        return VerifyResult(UNCHECKED, f"Could not verify automatically ({type(exc).__name__}).", op)


def _dispatch(op: str, d: dict[str, Any]) -> VerifyResult:
    import sympy as sp
    from sympy.parsing.sympy_parser import parse_expr

    def P(s: Any):
        return parse_expr(str(s), evaluate=True)

    if op == "diff":
        expr, var, claim = P(d["expr"]), sp.Symbol(str(d["var"])), P(d["claim"])
        ok = sp.simplify(sp.diff(expr, var) - claim) == 0
        return _result(op, ok, "derivative")

    if op == "integrate":
        expr, var, claim = P(d["expr"]), sp.Symbol(str(d["var"])), P(d["claim"])
        # Antiderivative is defined up to a constant: compare derivatives instead.
        ok = sp.simplify(sp.diff(claim, var) - expr) == 0
        return _result(op, ok, "antiderivative")

    if op == "limit":
        expr, var, claim = P(d["expr"]), sp.Symbol(str(d["var"])), P(d["claim"])
        point = P(d.get("point", "0"))
        ok = sp.simplify(sp.limit(expr, var, point) - claim) == 0
        return _result(op, ok, "limit")

    if op == "solve":
        expr, var = P(d["expr"]), sp.Symbol(str(d["var"]))
        claim = d["claim"]
        claimed = {sp.nsimplify(P(x)) for x in (claim if isinstance(claim, list) else json.loads(claim))}
        found = {sp.nsimplify(s) for s in sp.solve(expr, var)}
        ok = claimed == found
        return _result(op, ok, "solution set")

    if op in ("simplify", "equal"):
        expr, claim = P(d["expr"]), P(d["claim"])
        ok = sp.simplify(expr - claim) == 0
        return _result(op, ok, "expression")

    return VerifyResult(UNCHECKED, f"Unknown check '{op}'.", op)


def _result(op: str, ok: bool, noun: str) -> VerifyResult:
    if ok:
        return VerifyResult(OK, f"Independently verified the {noun} with SymPy.", op)
    return VerifyResult(
        CONTRADICTION,
        f"A symbolic check disagrees with the stated {noun}. Treat this answer with caution.",
        op,
    )
