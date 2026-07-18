# AGENTS.md — 115-1_FJU

## Build & preview

```sh
python scripts/build.py        # regenerate dist/
python -m http.server 8000 -d dist  # preview
```

## Key structure

| Path | Role |
|---|---|
| `notes/<subject>/<page>.md` | single source of content |
| `scripts/build.py` | only build script |
| `templates/` | Jinja2 templates (`base.html`, `homepage.html`, `subject.html`) |
| `static/` | CSS/JS – copied to `dist/static/` during build |
| `dist/` | generated output, never edit directly |

## Conventions

- First dir under `notes/` = subject slug used for grouping and URLs
- Filename `##-xxx.md` for ordering; `build.py` sorts by `week` then `title`
- Optional YAML front matter: `week`, `date`, `summary`, `course`, `title`, `tags`
- Without front matter `course`/`title`, build derives from folder name / first `#` heading
- `.presentation.md` alongside a note generates a "簡報版" link

## Theme toggle

- SVG sun/moon icons, stored in `static/script.js` as `innerHTML`
- Respects `localStorage['theme']`, falls back to `prefers-color-scheme`
- Button has `aria-label="Toggle theme"`

## Dependencies

- Python: `pip install markdown jinja2 pyyaml`
- npm: `minisearch` (client-side search on homepage)
- CDN: Prism (code highlighting), Mermaid (diagrams)

## Deployment

- Push to `main` → GitHub Actions builds + deploys `dist/` to Pages
- Workflow: `.github/workflows/pages.yml`
- Site URL: https://steven715.github.io/115-1_FJU
