from __future__ import annotations

import json
import re
import shutil
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import markdown
from markdown.extensions.toc import TocExtension
import yaml
from jinja2 import Template


ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
DIST_DIR = ROOT / "dist"
SITE_TITLE = "115-1_FJU"
SITE_DESCRIPTION = "本學期作業與課程筆記"
SITE_URL = "https://steven715.github.io/115-1_FJU"


def slug_to_title(slug: str) -> str:
    return slug.replace("-", " ").replace("_", " ").title()


def extract_title_from_markdown(body: str, fallback: str) -> str:
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("# "):
            return line[2:].strip()
    return slug_to_title(fallback)


def convert_mermaid_blocks(body: str) -> str:
    return re.sub(
        r"```mermaid\s*\n(.*?)```",
        r'<div class="mermaid">\1</div>',
        body,
        flags=re.DOTALL,
    )


def parse_toc_tokens(toc_tokens, level=0):
    """Recursively build a flat list of {id, text, level} from toc_tokens."""
    result = []
    for entry in toc_tokens:
        children = entry.get("children", [])
        if entry["level"] >= 2:
            result.append({
                "level": entry["level"],
                "id": entry["id"],
                "text": re.sub(r"<[^>]+>", "", entry["name"]).strip(),
            })
            result.extend(parse_toc_tokens(children, level + 1))
        else:
            result.extend(parse_toc_tokens(children, level + 1))
    return result


def headings_to_toc_html(headings):
    if not headings:
        return ""
    parts = ["<ul>"]
    for h in headings:
        indent = (h["level"] - 2) * 12
        parts.append(f'<li style="padding-left:{indent}px"><a href="#{h["id"]}">{h["text"]}</a></li>')
    parts.append("</ul>")
    return "\n".join(parts)


def extract_first_paragraph(body: str) -> str:
    para = []
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped:
            if para:
                break
            continue
        if stripped.startswith("#") or stripped.startswith("```"):
            continue
        para.append(stripped)
    return " ".join(para)[:200]


def parse_markdown_file(md_path: Path):
    text = md_path.read_text(encoding="utf-8")
    meta = {}
    body = text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            _, fm, body = parts
            meta = yaml.safe_load(fm) or {}
    body = convert_mermaid_blocks(body)

    def _toc_slugify(text, sep):
        return re.sub(r"[^\w\s\u4e00-\u9fff-]", "", text).strip().lower().replace(" ", sep)

    md_obj = markdown.Markdown(
        extensions=["fenced_code", "tables", TocExtension(slugify=_toc_slugify)],
        output_format="html5",
    )
    html = md_obj.convert(body)
    toc_tokens = getattr(md_obj, "toc_tokens", [])
    headings = parse_toc_tokens(toc_tokens)

    return meta, body, html, headings


def build_site():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)

    base_tpl = Template(
        (TEMPLATES_DIR / "base.html").read_text(encoding="utf-8")
    )
    homepage_tpl = Template(
        (TEMPLATES_DIR / "homepage.html").read_text(encoding="utf-8")
    )
    subject_tpl = Template(
        (TEMPLATES_DIR / "subject.html").read_text(encoding="utf-8")
    )

    subjects = defaultdict(list)
    all_tags_set = set()

    for md_file in sorted(NOTES_DIR.rglob("*.md")):
        if ".presentation" in md_file.stem:
            continue
        rel = md_file.relative_to(NOTES_DIR)
        parts = rel.parts
        if len(parts) < 2:
            continue
        subject_slug = parts[0]
        page_slug = md_file.stem

        meta, body, html, headings = parse_markdown_file(md_file)

        course = meta.get("course") or slug_to_title(subject_slug)
        title = meta.get("title") or extract_title_from_markdown(body, page_slug)
        week = meta.get("week", "")
        date = meta.get("date", "")
        if not isinstance(date, str):
            date = date.isoformat() if date else ""
        summary = meta.get("summary", "") or extract_first_paragraph(body)
        tags = meta.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",")]
        for t in tags:
            all_tags_set.add(t)

        toc_html = headings_to_toc_html(headings)
        sidebar_toc = [{"id": h["id"], "text": h["text"]} for h in headings if h["level"] <= 3]

        pres_path = md_file.with_name(f"{md_file.stem}.presentation.md")
        has_presentation = pres_path.exists()

        subjects[subject_slug].append(
            {
                "title": title,
                "course": course,
                "week": week,
                "date": date,
                "summary": summary,
                "tags": tags,
                "slug": page_slug,
                "html": html,
                "has_presentation": has_presentation,
                "toc_html": toc_html,
                "sidebar_toc": sidebar_toc,
            }
        )

    # Sort pages per subject
    for slug in subjects:
        subjects[slug].sort(key=lambda x: (str(x.get("week", "")), x["title"]))

    # Render article pages
    for subject_slug, pages in subjects.items():
        for i, page in enumerate(pages):
            out_dir = DIST_DIR / subject_slug / page["slug"]
            out_dir.mkdir(parents=True, exist_ok=True)
            prev_page = pages[i - 1] if i > 0 else None
            next_page = pages[i + 1] if i < len(pages) - 1 else None

            rendered = base_tpl.render(
                title=page["title"],
                course=page["course"],
                week=page["week"],
                date=page["date"],
                tags=page["tags"],
                content=page["html"],
                toc_html=page["toc_html"],
                sidebar_toc=page["sidebar_toc"],
                has_presentation=page["has_presentation"],
                presentation_link=f"./{page['slug']}.presentation.md",
                prev_title=prev_page["title"] if prev_page else None,
                prev_link=f"../{prev_page['slug']}/" if prev_page else None,
                next_title=next_page["title"] if next_page else None,
                next_link=f"../{next_page['slug']}/" if next_page else None,
                home_link="../../index.html",
                subject_link="../index.html",
                static_root="../../static/",
                site_title=SITE_TITLE,
            )
            (out_dir / "index.html").write_text(rendered, encoding="utf-8")

    # Render subject pages
    for subject_slug, pages in subjects.items():
        subject_title = pages[0]["course"]
        rendered = subject_tpl.render(
            subject_title=subject_title,
            pages=[
                {
                    "title": p["title"],
                    "link": f"./{p['slug']}/",
                    "week": p["week"],
                    "date": p["date"],
                    "summary": p["summary"],
                    "tags": p["tags"],
                }
                for p in pages
            ],
            all_tags=sorted(all_tags_set),
        )
        subject_dir = DIST_DIR / subject_slug
        subject_dir.mkdir(parents=True, exist_ok=True)
        (subject_dir / "index.html").write_text(rendered, encoding="utf-8")

    # Build search index
    search_docs = []
    for idx, (slug, pages) in enumerate(sorted(subjects.items())):
        for p in pages:
            body_text = re.sub(r"<[^>]+>", "", p["html"]).strip()
            search_docs.append({
                "id": f"{slug}-{p['slug']}",
                "title": p["title"],
                "summary": p["summary"],
                "tags": " ".join(p["tags"]),
                "content": body_text,
                "url": f"./{slug}/{p['slug']}/",
            })

    # Render homepage
    homepage_rendered = homepage_tpl.render(
        site_title=SITE_TITLE,
        description=SITE_DESCRIPTION,
        subjects=[
            {
                "title": pages[0]["course"],
                "link": f"./{slug}/",
                "count": len(pages),
                "recent": [
                    {
                        "title": p["title"],
                        "link": f"./{slug}/{p['slug']}/",
                        "date": p["date"],
                    }
                    for p in pages[-5:]
                ][::-1],
            }
            for slug, pages in sorted(subjects.items())
        ],
        search_index=json.dumps(search_docs, ensure_ascii=False),
    )
    (DIST_DIR / "index.html").write_text(homepage_rendered, encoding="utf-8")

    # Copy static assets
    if STATIC_DIR.exists():
        shutil.copytree(STATIC_DIR, DIST_DIR / "static", dirs_exist_ok=True)

    # RSS feed
    _generate_rss(subjects, DIST_DIR)

    total = sum(len(v) for v in subjects.values())
    print(f"Built {total} pages across {len(subjects)} subjects.")


def _generate_rss(subjects, dist_dir):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = SITE_TITLE
    ET.SubElement(channel, "link").text = SITE_URL
    ET.SubElement(channel, "description").text = SITE_DESCRIPTION
    ET.SubElement(channel, "language").text = "zh-TW"
    ET.SubElement(channel, "lastBuildDate").text = datetime.now(timezone.utc).strftime(
        "%a, %d %b %Y %H:%M:%S +0000"
    )

    all_pages = []
    for slug, pages in subjects.items():
        for p in pages:
            all_pages.append((p.get("date", ""), p["title"], f"{SITE_URL}/{slug}/{p['slug']}/", p["summary"]))
    all_pages.sort(key=lambda x: x[0] or "", reverse=True)

    for date_str, title, link, summary in all_pages[:50]:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = title
        ET.SubElement(item, "link").text = link
        ET.SubElement(item, "guid").text = link
        ET.SubElement(item, "description").text = escape(summary)
        if date_str:
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                ET.SubElement(item, "pubDate").text = dt.strftime(
                    "%a, %d %b %Y %H:%M:%S +0000"
                )
            except ValueError:
                pass

    tree = ET.ElementTree(rss)
    tree.write(str(dist_dir / "feed.xml"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    build_site()
