"""Markdown → ATS-friendly PDF via WeasyPrint (SPEC-12).

Cursor / MCP write Markdown; this module only renders. Same path for CVs and
cover letters (shorter Markdown is fine).

The header block under the name is restacked into labeled lines (Location,
Phone, Email, and links) so a pipe- or dot-separated contact line does not
render as one cluttered paragraph.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

_ASSETS_DIR = Path(__file__).resolve().parent / "pdf_assets"
_DEFAULT_CSS = _ASSETS_DIR / "ats.css"

_MD_EXTENSIONS = [
    "markdown.extensions.extra",
    "markdown.extensions.sane_lists",
    "markdown.extensions.nl2br",
]

# Header contact is everything after the name until the first blank line.
# Generators often join those fields with "|" or "·"; the PDF shows one field per line.
_H1_RE = re.compile(r"^#\s+\S")
_CONTACT_SPLIT_RE = re.compile(r"\s*(?:\||·|•)\s*")
_BULLET_PREFIX_RE = re.compile(r"^[-*]\s+")
_LABEL_RE = re.compile(
    r"^(location|phone|mobile|email|e-mail|linkedin|website|portfolio|github|gitlab)\s*:\s*(.+)$",
    re.IGNORECASE,
)
_PHONE_RE = re.compile(r"^\+?[\d\s().-]{8,}$")
_URL_HINT_RE = re.compile(
    r"(https?://|www\.|linkedin\.com|github\.com|gitlab\.com)",
    re.IGNORECASE,
)
_LABELS = {
    "location": "Location",
    "phone": "Phone",
    "mobile": "Phone",
    "email": "Email",
    "e-mail": "Email",
    "linkedin": "LinkedIn",
    "website": "Website",
    "portfolio": "Website",
    "github": "GitHub",
    "gitlab": "GitLab",
}
_CONTACT_PROOF = {"Email", "Phone", "LinkedIn", "GitHub", "GitLab", "Website"}


class MissingMarkdownError(FileNotFoundError):
    """Raised when the input Markdown path does not exist."""


def _load_css(css_path: Path | None = None) -> CSS:
    path = css_path or _DEFAULT_CSS
    if not path.is_file():
        raise FileNotFoundError(f"CSS not found: {path}")
    return CSS(filename=str(path))


def _clean_contact_value(value: str) -> str:
    value = value.strip().strip("*").strip()
    autolink = re.fullmatch(r"<([^>]+)>", value)
    if autolink:
        return autolink.group(1).strip()
    md_link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", value)
    if md_link:
        return md_link.group(2).strip()
    return value


def _looks_like_phone(value: str) -> bool:
    if "@" in value or "http" in value.lower() or "/" in value:
        return False
    digits = re.sub(r"\D", "", value)
    if len(digits) < 8 or len(digits) > 15:
        return False
    return bool(_PHONE_RE.match(value.strip()))


def _classify_contact_segment(segment: str) -> tuple[str, str] | None:
    segment = _BULLET_PREFIX_RE.sub("", segment.strip())
    if not segment:
        return None
    labeled = _LABEL_RE.match(segment)
    if labeled:
        label = _LABELS[labeled.group(1).lower()]
        return label, _clean_contact_value(labeled.group(2))

    value = _clean_contact_value(segment)
    lowered = value.lower()
    if "@" in value and " " not in value:
        return "Email", value
    if _looks_like_phone(value):
        return "Phone", value
    if _URL_HINT_RE.search(value):
        if "linkedin.com" in lowered:
            return "LinkedIn", value
        if "github.com" in lowered:
            return "GitHub", value
        if "gitlab.com" in lowered:
            return "GitLab", value
        return "Website", value
    # A short unlabeled fragment in a contact header is the location.
    if len(value) <= 80 and value.count(" ") <= 8 and not value.endswith("."):
        return "Location", value
    return None


def _contact_items(block_lines: list[str]) -> list[tuple[str, str]] | None:
    """Return labeled contact fields, or None when the block is not a header."""
    segments: list[str] = []
    for line in block_lines:
        cleaned = _BULLET_PREFIX_RE.sub("", line.strip())
        if not cleaned:
            continue
        parts = [part.strip() for part in _CONTACT_SPLIT_RE.split(cleaned) if part.strip()]
        segments.extend(parts)
    if not segments or len(segments) > 8:
        return None

    items: list[tuple[str, str]] = []
    for segment in segments:
        classified = _classify_contact_segment(segment)
        if classified is None:
            return None
        items.append(classified)
    labels = {label for label, _ in items}
    if not (labels & _CONTACT_PROOF):
        return None
    return items


def _format_contact_value(value: str) -> str:
    escaped = _escape_html(value)
    lowered = value.lower()
    if "@" in value and " " not in value and "/" not in value:
        href = f"mailto:{escaped}"
    elif re.match(r"^(https?://|mailto:)", value, re.IGNORECASE):
        href = escaped
    elif lowered.startswith("www.") or any(
        host in lowered for host in ("linkedin.com", "github.com", "gitlab.com")
    ):
        href = _escape_html(f"https://{value}")
    else:
        return escaped
    return f'<a href="{href}">{escaped}</a>'


def _contact_html(items: list[tuple[str, str]]) -> list[str]:
    lines = ['<ul class="contact">']
    for label, value in items:
        lines.append(
            f"<li><strong>{_escape_html(label)}:</strong> {_format_contact_value(value)}</li>"
        )
    lines.append("</ul>")
    return lines


def normalize_header_contact(md_text: str) -> str:
    """Turn the header contact line into a vertical labeled list.

    Leaves the rest of the document unchanged. A block that is not contact
    info (a cover-letter greeting, a tagline) stays as written.
    """
    lines = md_text.splitlines()
    h1_idx = next((i for i, line in enumerate(lines) if _H1_RE.match(line)), None)
    if h1_idx is None:
        return md_text

    start = h1_idx + 1
    while start < len(lines) and not lines[start].strip():
        start += 1
    end = start
    while end < len(lines) and lines[end].strip() and not lines[end].startswith("#"):
        end += 1
    if end == start:
        return md_text

    items = _contact_items(lines[start:end])
    if not items:
        return md_text

    new_lines = lines[:start]
    while new_lines and not new_lines[-1].strip():
        new_lines.pop()
    new_lines.append("")
    new_lines.extend(_contact_html(items))
    new_lines.append("")
    new_lines.extend(lines[end:])
    text = "\n".join(new_lines)
    if md_text.endswith("\n"):
        text += "\n"
    return text


def markdown_to_html(md_text: str, *, title: str = "Document") -> str:
    """Convert Markdown to a full HTML document for WeasyPrint."""
    body = markdown.markdown(normalize_header_contact(md_text), extensions=_MD_EXTENSIONS)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        f"  <title>{_escape_html(title)}</title>\n"
        "</head>\n"
        f"<body>\n{body}\n</body>\n"
        "</html>\n"
    )


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_cv_pdf(
    md_path: Path | str,
    pdf_path: Path | str,
    *,
    css_path: Path | str | None = None,
) -> Path:
    """
    Render Markdown at ``md_path`` to an ATS-friendly PDF at ``pdf_path``.

    Creates parent directories for ``pdf_path`` as needed.
    Raises ``MissingMarkdownError`` if the Markdown file is missing.
    """
    md_file = Path(md_path).expanduser().resolve()
    out_file = Path(pdf_path).expanduser().resolve()

    if not md_file.is_file():
        raise MissingMarkdownError(f"markdown not found: {md_file}")

    md_text = md_file.read_text(encoding="utf-8")
    html = markdown_to_html(md_text, title=md_file.stem)
    css = _load_css(Path(css_path) if css_path else None)

    out_file.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html, base_url=str(md_file.parent)).write_pdf(
        target=str(out_file),
        stylesheets=[css],
    )
    return out_file


def _cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render Markdown CV/cover letter to ATS PDF (WeasyPrint).",
    )
    parser.add_argument("md_path", type=Path, help="Input Markdown path")
    parser.add_argument("pdf_path", type=Path, help="Output PDF path")
    args = parser.parse_args(argv)
    try:
        out = render_cv_pdf(args.md_path, args.pdf_path)
    except MissingMarkdownError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
