from pathlib import Path
import shutil
import re
import markdown
import yaml
from jinja2 import Template
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
TEMPLATE_FILE = ROOT / "templates" / "base.html"
DIST_DIR = ROOT / "dist"

def slug_to_title(slug: str) -> str:
    return slug.replace("-", " ").replace("_", " ").title()

def extract_title_from_markdown(body: str, fallback: str) -> str:
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("# "):
            return line[2:].strip()
    return slug_to_title(fallback)

def parse_markdown_file(md_path: Path):
    text = md_path.read_text(encoding="utf-8")
    meta = {}
    body = text

    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            _, fm, body = parts
            meta = yaml.safe_load(fm) or {}

    html = markdown.markdown(
        body,
        extensions=["fenced_code", "tables", "toc"]
    )
    return meta, body, html

def render_html(template_text: str, **context):
    template = Template(template_text)
    return template.render(**context)

def build_site():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    base_template = TEMPLATE_FILE.read_text(encoding="utf-8")
    subjects = defaultdict(list)

    for md_file in NOTES_DIR.rglob("*.md"):
        rel = md_file.relative_to(NOTES_DIR)
        parts = rel.parts

        if len(parts) < 2:
            continue

        subject_slug = parts[0]
        page_slug = md_file.stem

        meta, body, html = parse_markdown_file(md_file)

        course = meta.get("course") or slug_to_title(subject_slug)
        title = meta.get("title") or extract_title_from_markdown(body, page_slug)
        week = meta.get("week", "")
        date = meta.get("date", "")
        summary = meta.get("summary", "")

        out_dir = DIST_DIR / subject_slug / page_slug
        out_dir.mkdir(parents=True, exist_ok=True)

        rendered = render_html(
            base_template,
            title=title,
            course=course,
            week=week,
            date=date,
            content=html,
            home_link="../../index.html",
            subject_link="../index.html"
        )

        (out_dir / "index.html").write_text(rendered, encoding="utf-8")

        subjects[subject_slug].append({
            "title": title,
            "course": course,
            "week": week,
            "date": date,
            "summary": summary,
            "slug": page_slug,
            "link": f"./{page_slug}/",
        })

    for subject_slug, pages in subjects.items():
        pages.sort(key=lambda x: (str(x.get("week", "")), x["title"]))

        subject_title = pages[0]["course"] if pages else slug_to_title(subject_slug)

        items = "\n".join(
            f"""
            <li>
              <h3><a href="{page['link']}">{page['title']}</a></h3>
              <div>{'Week ' + str(page['week']) if page['week'] else ''} {'| ' + str(page['date']) if page['date'] else ''}</div>
              <p>{page['summary']}</p>
            </li>
            """
            for page in pages
        )

        subject_index_html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{subject_title}</title>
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
    a {{ color: #0b57d0; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    li {{ margin-bottom: 1.5rem; }}
    .back {{ margin-bottom: 1.5rem; display: inline-block; }}
  </style>
</head>
<body>
  <a class="back" href="../index.html">← 回首頁</a>
  <h1>{subject_title}</h1>
  <ul>
    {items}
  </ul>
</body>
</html>
"""
        subject_dir = DIST_DIR / subject_slug
        subject_dir.mkdir(parents=True, exist_ok=True)
        (subject_dir / "index.html").write_text(subject_index_html, encoding="utf-8")

    subject_cards = []
    for subject_slug, pages in subjects.items():
        subject_title = pages[0]["course"] if pages else slug_to_title(subject_slug)
        subject_cards.append(
            f"""
            <li>
              <h2><a href="./{subject_slug}/">{subject_title}</a></h2>
              <p>{len(pages)} 篇筆記</p>
            </li>
            """
        )

    homepage_html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>115-1_FJU</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      max-width: 960px;
      margin: 0 auto;
      padding: 2rem;
      line-height: 1.8;
      background: #fafafa;
      color: #222;
    }}
    a {{ color: #0b57d0; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    ul {{ list-style: none; padding: 0; }}
    li {{
      padding: 1.25rem;
      margin-bottom: 1rem;
      border: 1px solid #ddd;
      border-radius: 10px;
      background: white;
    }}
  </style>
</head>
<body>
  <h1>115-1_FJU</h1>
  <p>本學期作業與課程筆記。</p>
  <ul>
    {''.join(subject_cards)}
  </ul>
</body>
</html>
"""
    (DIST_DIR / "index.html").write_text(homepage_html, encoding="utf-8")

if __name__ == "__main__":
    build_site()