from __future__ import annotations

import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

_TEMPLATE_DIR = Path(__file__).parent / "templates"
_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def _safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("_") or "sample"


def render_report(data: dict, output_dir: Path, sample_id: str) -> tuple[Path, Path]:
    """Render the same report data to HTML and A4 PDF."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = _safe_name(sample_id)
    html_path = output_dir / f"{stem}.html"
    pdf_path = output_dir / f"{stem}.pdf"

    template = _ENV.get_template("report.html")
    html = template.render(**data)
    html_path.write_text(html, encoding="utf-8")
    HTML(string=html, base_url=str(_TEMPLATE_DIR)).write_pdf(str(pdf_path))
    return html_path, pdf_path
