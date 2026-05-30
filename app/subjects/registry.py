"""Subject registry — the backbone of the site's expandability.

A *subject* (math, and later physics/chemistry/CS/econ/finance) is a self-contained
plugin. Each subject package under ``app/subjects/`` defines a module-level
``SUBJECT = Subject(...)``. At startup ``registry.discover()`` imports every
subpackage and collects its ``SUBJECT``. Navigation, landing-page cards, routes and
guide pages are all generated from the registry, so adding a subject requires no
changes to the core app.
"""
from __future__ import annotations

import importlib
import pkgutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

SUBJECTS_PACKAGE = "app.subjects"

# Complexity tiers map to Claude models in app/llm/router.py.
TIERS = ("haiku", "sonnet", "opus")


@dataclass(frozen=True)
class Topic:
    """One teachable topic within a subject."""

    slug: str
    name: str
    tier: str = "sonnet"        # default routing tier when this topic is in context
    blurb: str = ""
    guide: Optional[str] = None  # slug of a pre-made guide, if one exists
    level: str = "core"          # "intro" | "core" | "advanced" — for grouping in the UI


@dataclass
class Subject:
    """A subject plugin. See module docstring."""

    slug: str
    name: str
    tagline: str
    description: str
    icon_path: str = ""                       # SVG path 'd' (inline, no emoji/images)
    topics: list[Topic] = field(default_factory=list)
    system_prompt: str = ""                   # subject-specific guidance for the tutor
    router_keywords: dict[str, list[str]] = field(default_factory=dict)  # tier -> keywords
    verifiers: list[str] = field(default_factory=list)  # e.g. ["sympy"] for deterministic checks
    enabled: bool = True
    module_name: str = ""                     # set during discovery

    @property
    def guides_dir(self) -> Path:
        module = importlib.import_module(self.module_name)
        assert module.__file__ is not None
        return Path(module.__file__).resolve().parent / "guides"

    def topics_by_level(self) -> dict[str, list[Topic]]:
        groups: dict[str, list[Topic]] = {"intro": [], "core": [], "advanced": []}
        for t in self.topics:
            groups.setdefault(t.level, []).append(t)
        return {k: v for k, v in groups.items() if v}

    def topic(self, slug: str) -> Optional[Topic]:
        return next((t for t in self.topics if t.slug == slug), None)


class Registry:
    def __init__(self) -> None:
        self._subjects: dict[str, Subject] = {}
        self._discovered = False

    def register(self, subject: Subject) -> None:
        self._subjects[subject.slug] = subject

    def all(self) -> list[Subject]:
        return [s for s in self._subjects.values() if s.enabled]

    def get(self, slug: str) -> Optional[Subject]:
        s = self._subjects.get(slug)
        return s if (s and s.enabled) else None

    def discover(self, force: bool = False) -> None:
        """Import every subpackage of app.subjects and register its SUBJECT."""
        if self._discovered and not force:
            return
        package = importlib.import_module(SUBJECTS_PACKAGE)
        for info in pkgutil.iter_modules(package.__path__):
            if not info.ispkg:
                continue
            module = importlib.import_module(f"{SUBJECTS_PACKAGE}.{info.name}")
            subject = getattr(module, "SUBJECT", None)
            if isinstance(subject, Subject):
                subject.module_name = module.__name__
                self.register(subject)
        self._discovered = True


registry = Registry()
