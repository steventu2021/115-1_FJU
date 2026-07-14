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
    html = markdown.markdown(body, extensions=["fenced_code", "tables", "toc"])
    return meta, html

def main():
    if DIST_DIR.exists():
      shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    template = Template(TEMPLATE_FILE.read_text(encoding="utf-8"))

    for md_file in NOTES_DIR.rglob("*.md"):
        meta, html = parse_markdown_file(md_file)

        rel = md_file.relative_to(NOTES_DIR).with_suffix("")
        out_dir = DIST_DIR / rel
        out_dir.mkdir(parents=True, exist_ok=True)

        rendered = template.render(
            title=meta.get("title", md_file.stem),
            course=meta.get("course", "Unknown Course"),
            week=meta.get("week", ""),
            date=meta.get("date", ""),
            content=html
        )

        (out_dir / "index.html").write_text(rendered, encoding="utf-8")

    index_items = []
    for html_file in DIST_DIR.rglob("index.html"):
        if html_file == DIST_DIR / "index.html":
            continue
        rel_link = html_file.relative_to(DIST_DIR).parent.as_posix() + "/"
        title = rel_link.strip("/")
        index_items.append(f'<li><a href="{rel_link}">{title}</a></li>')

    index_html = f"""
    <html>
    <head><meta charset="UTF-8"><title>School Work</title></head>
    <body>
      <h1>School Work</h1>
      <ul>
        {''.join(index_items)}
      </ul>
    </body>
    </html>
    """
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")

if __name__ == "__main__":
    main()