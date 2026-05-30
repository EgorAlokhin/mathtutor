"""Validate and convert user uploads into Claude content blocks.

The browser sends each attachment as ``{name, media_type, data}`` where ``data`` is base64
(no data: prefix). We:
  * allow only safe, model-supported types (images, PDFs, and small text files);
  * cap count and size so a request stays bounded;
  * turn images/PDFs into base64 content blocks and inline small text files as fenced text.

Everything is defensive — a malformed or oversized attachment is dropped, never fatal.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass

_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
_PDF_TYPE = "application/pdf"
_TEXT_TYPES = {
    "text/plain", "text/csv", "text/markdown", "text/x-python",
    "application/json", "application/xml", "text/xml",
}

MAX_FILES = 5
MAX_BYTES = 5 * 1024 * 1024          # per file
MAX_TEXT_CHARS = 20_000              # inlined text-file budget


@dataclass(frozen=True)
class Attachment:
    name: str
    media_type: str
    data: str          # base64
    kind: str          # "image" | "pdf" | "text"

    @property
    def nbytes(self) -> int:
        return (len(self.data) * 3) // 4


def _kind(media_type: str, name: str) -> str | None:
    mt = (media_type or "").lower()
    if mt in _IMAGE_TYPES:
        return "image"
    if mt == _PDF_TYPE:
        return "pdf"
    if mt in _TEXT_TYPES or name.lower().rsplit(".", 1)[-1] in (
        "txt", "csv", "md", "json", "xml", "py", "tex"
    ):
        return "text"
    return None


def clean(raw: list[dict] | None) -> list[Attachment]:
    out: list[Attachment] = []
    for item in (raw or [])[:MAX_FILES]:
        if not isinstance(item, dict):
            continue
        data = (item.get("data") or "").strip()
        media_type = (item.get("media_type") or "").strip()
        name = (item.get("name") or "file")[:120]
        if not data:
            continue
        kind = _kind(media_type, name)
        if kind is None:
            continue
        att = Attachment(name=name, media_type=media_type, data=data, kind=kind)
        if att.nbytes > MAX_BYTES:
            continue
        # Reject anything that isn't valid base64.
        try:
            decoded = base64.b64decode(data, validate=True)
        except Exception:
            continue
        if kind == "text":
            # Re-encode the (truncated) text inline rather than as a block.
            text = decoded.decode("utf-8", errors="replace")[:MAX_TEXT_CHARS]
            att = Attachment(name=name, media_type="text/plain",
                             data=base64.b64encode(text.encode()).decode(), kind="text")
        out.append(att)
    return out


def to_blocks(files: list[Attachment]) -> tuple[list[dict], str]:
    """Return (content_blocks, text_notes). Images/PDFs become blocks; text is inlined."""
    blocks: list[dict] = []
    notes: list[str] = []
    for f in files:
        if f.kind == "image":
            blocks.append({
                "type": "image",
                "source": {"type": "base64", "media_type": f.media_type, "data": f.data},
            })
        elif f.kind == "pdf":
            blocks.append({
                "type": "document",
                "source": {"type": "base64", "media_type": _PDF_TYPE, "data": f.data},
            })
        elif f.kind == "text":
            text = base64.b64decode(f.data).decode("utf-8", errors="replace")
            notes.append(f"Contents of attached file '{f.name}':\n```\n{text}\n```")
    return blocks, "\n\n".join(notes)
