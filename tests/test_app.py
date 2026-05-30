"""Unit + integration tests for MathTutor's core guarantees.

Covered: complexity routing, SymPy verification (the anti-hallucination backstop), guide
rendering with math/Desmos protection, account round-trip, and forum full-text search.
"""
from __future__ import annotations

from app.llm import verify
from app.llm.router import classify
from app.subjects.registry import registry


# --- Complexity routing ----------------------------------------------------------
def test_routing_arithmetic_is_haiku():
    math = registry.get("math")
    r = classify("What is 7 times 8 plus 2?", subject=math)
    assert r.tier == "haiku"


def test_routing_statistics_is_sonnet():
    math = registry.get("math")
    r = classify("How do I run a hypothesis test on this sample?", subject=math)
    assert r.tier == "sonnet"


def test_routing_proof_is_opus():
    math = registry.get("math")
    r = classify("Prove that the square root of 2 is irrational.", subject=math)
    assert r.tier == "opus"


def test_routing_linear_algebra_is_opus():
    math = registry.get("math")
    r = classify("Find the eigenvalues of this matrix.", subject=math)
    assert r.tier == "opus"


# --- SymPy verification (anti-hallucination) -------------------------------------
def test_verify_correct_derivative():
    answer = "The derivative is $2x$.\n```verify\n{\"op\":\"diff\",\"expr\":\"x**2\",\"var\":\"x\",\"claim\":\"2*x\"}\n```"
    res = verify.verify(answer)
    assert res is not None and res.status == verify.OK


def test_verify_catches_wrong_answer():
    answer = "```verify\n{\"op\":\"diff\",\"expr\":\"x**2\",\"var\":\"x\",\"claim\":\"x\"}\n```"
    res = verify.verify(answer)
    assert res is not None and res.status == verify.CONTRADICTION


def test_verify_solve_set():
    answer = "```verify\n{\"op\":\"solve\",\"expr\":\"x**2 - x - 2\",\"var\":\"x\",\"claim\":\"[2, -1]\"}\n```"
    res = verify.verify(answer)
    assert res is not None and res.status == verify.OK


def test_verify_none_when_absent():
    assert verify.verify("Just prose, no checkable claim.") is None


def test_strip_directive_removes_block():
    answer = "Answer.\n```verify\n{\"op\":\"equal\",\"expr\":\"1\",\"claim\":\"1\"}\n```"
    assert "verify" not in verify.strip_directive(answer)


# --- Guides ----------------------------------------------------------------------
def test_guide_renders_with_math_and_desmos():
    from app.guides import load_guide

    g = load_guide("math", "derivatives")
    assert g is not None
    assert "data-desmos" in g.html          # interactive graph survived rendering
    assert "$$" in g.html or "f'(x)" in g.html  # math delimiters preserved for KaTeX


def test_guide_rejects_path_traversal():
    from app.guides import load_guide

    assert load_guide("math", "../config") is None


# --- Pages ------------------------------------------------------------------------
def test_landing_and_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/healthz").json()["status"] == "ok"
    assert client.get("/chat").status_code == 200
    assert client.get("/learn/math/guide/derivatives").status_code == 200


def test_chat_stream_offline_emits_meta_and_error(client):
    # With no API key, the stream should still route + emit a graceful error event.
    r = client.post("/api/chat", json={"question": "What is 7 plus 8 times 2?", "subject": "math"})
    assert r.status_code == 200
    assert '"type": "meta"' in r.text
    assert "Haiku" in r.text          # arithmetic keywords route to the cheap tier
    assert '"type": "error"' in r.text  # offline -> graceful error, not a crash


# --- Accounts ---------------------------------------------------------------------
def test_account_register_login_and_save_chat(client):
    client.post("/account/register", data={"username": "alice", "password": "secret1"})
    # Logged in -> can create a chat and add a message.
    cid = client.post("/api/chats", json={"subject": "math"}).json()["id"]
    client.post(f"/api/chats/{cid}/messages", json={"role": "user", "content": "Hello"})
    got = client.get(f"/api/chats/{cid}").json()
    assert got["messages"][0]["content"] == "Hello"
    # Sharing mints a public link.
    token = client.post(f"/api/chats/{cid}/share").json()["token"]
    assert client.get(f"/s/{token}").status_code == 200


def test_chats_require_auth(client):
    fresh = client  # same client, but logout first
    fresh.post("/account/logout")
    assert fresh.get("/api/chats").status_code == 401


# --- Attachments ------------------------------------------------------------------
def test_attachment_clean_and_blocks():
    import base64

    from app.llm import attachments as a

    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\n fake").decode()
    txt_b64 = base64.b64encode(b"col1,col2\n1,2").decode()
    files = a.clean([
        {"name": "p.png", "media_type": "image/png", "data": png_b64},
        {"name": "d.csv", "media_type": "text/csv", "data": txt_b64},
        {"name": "evil.exe", "media_type": "application/octet-stream", "data": png_b64},  # dropped
    ])
    kinds = sorted(f.kind for f in files)
    assert kinds == ["image", "text"]               # exe rejected
    blocks, notes = a.to_blocks(files)
    assert any(b["type"] == "image" for b in blocks)  # image -> content block
    assert "col1,col2" in notes                       # text file inlined


def test_attachment_bumps_routing_to_sonnet(client):
    import base64

    png = base64.b64encode(b"\x89PNG\r\n\x1a\n fake").decode()
    r = client.post("/api/chat", json={
        "question": "What does this show?", "subject": "math",
        "attachments": [{"name": "x.png", "media_type": "image/png", "data": png}],
    })
    assert '"tier": "sonnet"' in r.text and "with attachment" in r.text


# --- Forum + FTS search -----------------------------------------------------------
def test_forum_post_and_search(client):
    client.post(
        "/forum",
        data={"title": "Why does eigenvalue decomposition work?", "body": "diagonalization", "subject": "math"},
        follow_redirects=False,
    )
    results = client.get("/api/forum/search", params={"q": "eigenvalue"}).json()
    assert any("eigenvalue" in r["title"].lower() for r in results)
