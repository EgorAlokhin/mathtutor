# MathTutor

A website that helps students *understand* mathematics — from arithmetic to analysis — with
clear explanations, honest proofs, worked examples, real-world applications, and interactive
visualizations. Built to expand to other subjects (physics, chemistry, CS, economics, finance)
without touching the core.

## Design goals

- **No hallucinations.** The tutor declines when it is not confident instead of guessing.
  Answers are defended by several independent layers (see *Anti-hallucination* below).
- **The right model for the job.** A free local heuristic routes each question to Claude
  **Haiku** (simple), **Sonnet** (intermediate), or **Opus** (advanced/proofs), keeping
  answers fast and API usage modest.
- **Show, don't just tell.** Interactive Desmos graphs/3D/matrix tools + server-rendered
  matplotlib plots sit next to the explanations.
- **Plain, legible design** (Desmos-like), fully responsive, no emojis.
- **Open by default.** Unlimited questions with no account; optional accounts (username +
  password, *no email*) save and share chats; a public forum needs no account to post.

## Quick start

```bash
cp .env.example .env       # then edit .env and add your keys
./run.sh                   # creates the venv, installs deps, starts the server
# open http://127.0.0.1:8000
```

> **Security:** API keys live only in `.env` (git-ignored). If a key has ever been pasted into
> a chat, email, or terminal that others can see, **rotate it** at
> <https://console.anthropic.com/>. Generate a session secret with
> `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

## Architecture

```
app/
  main.py            FastAPI app factory (rarely changes as the site grows)
  config.py          settings from .env (keys, model IDs, feature flags)
  templating.py      shared Jinja environment + globals
  subjects/
    registry.py      Subject/Topic types + auto-discovery  <-- backbone of expandability
    math/__init__.py the Mathematics subject (topics, router hints, system prompt)
    math/guides/      Markdown guides (KaTeX math + interactive viz)
  llm/               Anthropic client, complexity router, prompts, SymPy verifier
  routes/            pages, chat, accounts, forum, share, viz
  templates/         Jinja templates (base, nav, landing, subject, guide, chat, forum, ...)
  static/            css (design system), js (vanilla modules), img
```

### Adding a subject

Create `app/subjects/<name>/__init__.py` exposing a `SUBJECT = Subject(...)`. The registry
discovers it automatically; nav, landing cards, and routes appear with no other changes.

## Anti-hallucination (layers)

1. A strict teacher system prompt: correctness over completeness; decline rather than invent.
2. Extended thinking on the harder tiers.
3. **SymPy verification** — computational answers (derivatives, integrals, limits, solving,
   matrices) are recomputed deterministically and compared.
4. **Web-search grounding** for advanced topics, with citations shown in the UI.
5. Confidence gating — low confidence renders an explicit "not sure" instead of a guess.

## License

Private project scaffold. Not for redistribution.
