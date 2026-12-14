"""Markdown → ATS-friendly PDF via WeasyPrint (SPEC-12).

Cursor / MCP write Markdown; this module only renders. Same path for CVs and
cover letters (shorter Markdown is fine).
"""

from __future__ import annotations

import argparse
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


class MissingMarkdownError(FileNotFoundError):
    """Raised when the input Markdown path does not exist."""


def _load_css(css_path: Path | None = None) -> CSS:
    path = css_path or _DEFAULT_CSS
    if not path.is_file():
        raise FileNotFoundError(f"CSS not found: {path}")
    return CSS(filename=str(path))


def markdown_to_html(md_text: str, *, title: str = "Document") -> str:
    """Convert Markdown to a full HTML document for WeasyPrint."""
    body = markdown.markdown(md_text, extensions=_MD_EXTENSIONS)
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
