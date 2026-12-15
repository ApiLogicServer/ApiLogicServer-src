"""
The Admin App's landing page shows what THIS system is: ui/admin/home.js frames /project_summary.

/project_summary renders the readme's TL;DR, the project convention (Dec 2026): the first <blockquote> in readme.md, its
"What it is" paragraph and its key image (the first image or Mermaid diagram), floated right. App users don't need
"How it's created" (that is for the Requirements Traceability Report) or "What to learn from it" (samples only). Edit the readme, and the page follows (refresh the browser).

The same TL;DR opens the Requirements Traceability Report (test/api_logic_server_behave/requirements_traceability_report.py).

curl http://localhost:5656/project_summary
"""

import html
import logging
import re
from pathlib import Path
from flask import send_from_directory, abort

app_logger = logging.getLogger(__name__)

MERMAID_JS = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"
""" loaded by the browser to draw a Mermaid key diagram; offline, the diagram's text is shown instead """

PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  body {{ font-family: Roboto, Helvetica, Arial, sans-serif; color: rgba(0,0,0,0.75); margin: 0.5em 1em; line-height: 1.5; }}
  h2 {{ font-weight: 500; margin: 0 0 0.6em 0; }}
  .figure {{ float: right; width: 420px; max-width: 50%; margin: 0 0 0.5em 1.5em; }}
  .figure img {{ width: 100%; cursor: zoom-in; }}
  code {{ background: #f3f3f3; padding: 0 0.25em; border-radius: 3px; font-size: 0.9em; }}
  a {{ color: #3f51b5; }}
  .missing {{ color: rgba(0,0,0,0.5); }}
</style></head>
<body>
<h2>{title}</h2>
{figure}
{body}
<div style="clear: both;"></div>
{script}
</body></html>"""


def _inline(text: str) -> str:
    """ the markdown a TL;DR paragraph uses: **bold**, *italic*, `code`, [link](url) """
    out = html.escape(text, quote=False)
    out = re.sub(r'`([^`]+)`', r'<code>\1</code>', out)
    out = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', out)
    out = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', out)
    out = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', out)
    return out


def _paragraph(lines: list, label: str) -> str:
    for i, line in enumerate(lines):
        if re.match(rf"^\s*\*\*{re.escape(label)}:?\*\*", line, re.I):
            para = []
            for each in lines[i:]:
                if not each.strip():
                    break
                para.append(each.strip())
            return " ".join(para)
    return ""


def _figure(lines: list):
    """ (html, is_mermaid) for the first image or Mermaid diagram, or ("", False) """
    for i, line in enumerate(lines):
        s = line.strip()
        m = re.match(r'^\[?!\[([^\]]*)\]\(([^)\s]+)\)', s)
        if m:
            alt, src = m.group(1), m.group(2)
            if not re.match(r'^(https?:|/)', src):
                src = f"/project_summary/file/{src}"      # a project-relative image
            return (f'<div class="figure"><a href="{html.escape(src)}" target="_blank">'
                    f'<img src="{html.escape(src)}" alt="{html.escape(alt)}"></a></div>'), False
        if s.startswith("<img"):
            return f'<div class="figure">{s}</div>', False
        if s.startswith("```mermaid"):
            src = []
            for each in lines[i + 1:]:
                if each.strip().startswith("```"):
                    break
                src.append(each.rstrip())
            return f'<div class="figure"><pre class="mermaid">{html.escape(chr(10).join(src))}</pre></div>', True
    return "", False


def summary_page(project_dir: Path) -> str:
    title = project_dir.name
    for name in ("readme.md", "readme_standard.md"):
        path = project_dir / name
        if not path.is_file():
            continue
        m = re.search(r'^<blockquote>\s*$(.*?)^</blockquote>', path.read_text(encoding="utf-8"), re.S | re.M)
        if not m:
            continue
        lines = m.group(1).splitlines()
        what = _paragraph(lines, "What it is")
        if not what or "TLDR_WHAT_IT_IS" in what:      # the base readme's token, not yet filled by create
            continue
        figure, is_mermaid = _figure(lines)
        body = f"<p>{_inline(what)}</p>"
        script = (f'<script type="module">import mermaid from "{MERMAID_JS}"; '
                  f'mermaid.initialize({{ startOnLoad: true }});</script>') if is_mermaid else ""
        return PAGE.format(title=html.escape(title), figure=figure, body=body, script=script)
    body = ('<p class="missing">This system has no summary yet. Add a TL;DR to the top of <code>readme.md</code>: '
            'a <code>&lt;blockquote&gt;</code> with a <b>What it is:</b> paragraph, and a key image. '
            'Your AI assistant writes it when it implements the requirements.</p>')
    return PAGE.format(title=html.escape(title), figure="", body=body, script="")


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    project_dir = Path(project_dir)

    @app.route('/project_summary', methods=['GET'])
    def project_summary():
        """ the readme's TL;DR, as a page for the Admin App's home (ui/admin/home.js) """
        return summary_page(project_dir)

    @app.route('/project_summary/file/<path:path>', methods=['GET'])
    def project_summary_file(path):
        """ an image the TL;DR names by a project-relative path; only files under docs/ are served """
        if not path.startswith("docs/") or ".." in Path(path).parts:
            abort(404)
        return send_from_directory(project_dir, path)

    app_logger.debug("..project_summary: /project_summary (Admin App home)")
