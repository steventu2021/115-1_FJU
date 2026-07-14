from pathlib import Path
import shutil
import markdown
import yaml
from jinja2 import Template

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
TEMPLATE_FILE = ROOT / "templates" / "base.html"
DIST_DIR = ROOT / "dist"

def parse_markdown_file(md_path: Path):
    text = md_path.read_text(encoding="utf-8")
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        meta = yaml.safe_load(fm)
    else:
        meta = {}
        body = text

    html = markdown.markdown(
        body,
        extensions=["fenced_code", "tables", "toc"]
    )
    return meta, html

def build_site():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    template = Template(TEMPLATE_FILE.read_text(encoding="utf-8"))

    pages = []

    for md_file in NOTES_DIR.rglob("*.md"):
        meta, html = parse_markdown_file(md_file)

        rel = md_file.relative_to(NOTES_DIR).with_suffix("")
        out_dir = DIST_DIR / rel
        out_dir.mkdir(parents=True, exist_ok=True)

        title = meta.get("title", md_file.stem)
        course = meta.get("course", "Unknown Course")
        week = meta.get("week", "")
        date = meta.get("date", "")

        rendered = template.render(
            title=title,
            course=course,
            week=week,
            date=date,
            content=html
        )

        (out_dir / "index.html").write_text(rendered, encoding="utf-8")

        pages.append({
            "title": title,
            "link": rel.as_posix() + "/",
            "course": course
        })

    index_items = "\n".join(
        f'<li><a href="{p["link"]}">{p["course"]} - {p["title"]}</a></li>'
        for p in pages
    )

    index_html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>115-1_FJU</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      max-width: 900px;
      margin: 0 auto;
      padding: 2rem;
      line-height: 1.8;
      background: #fafafa;
      color: #222;
    }}
    h1 {{ margin-bottom: 1rem; }}
    li {{ margin-bottom: 0.75rem; }}
    a {{ color: #0b57d0; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>115-1_FJU</h1>
  <p>本學期作業與課程筆記。</p>
  <ul>
    {index_items}
  </ul>
</body>
</html>
"""
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")

if __name__ == "__main__":
    build_site()