#!/usr/bin/env python3
"""
Split monolithic chapter HTML files into individual subchapter pages.

Usage:
    python scripts/split_chapters.py

Reads each chapters/<chapter>.html, extracts <h3> sections,
and writes:
  - chapters/<chapter>/index.html  (chapter overview + subchapter list)
  - chapters/<chapter>/<slug>.html  (individual subchapter page)

The original chapters/<chapter>.html is kept as-is for backward compat.
"""

import re
import os
import sys
from pathlib import Path
from html.parser import HTMLParser

CHAPTERS = {
    "tecnologia": {
        "emoji": "🤖",
        "color": "#1e40af",
        "gradient": "linear-gradient(135deg, #1e40af, #8b5cf6)",
        "title": "Tecnologia",
        "subtitle": "Robotica, AI e il futuro della mente",
    },
    "societa": {
        "emoji": "❤️",
        "color": "#dc2626",
        "gradient": "linear-gradient(135deg, #dc2626, #f43f5e)",
        "title": "Società",
        "subtitle": "Relazioni umane, comunità e il futuro della connessione",
    },
    "natura": {
        "emoji": "🌱",
        "color": "#16a34a",
        "gradient": "linear-gradient(135deg, #16a34a, #22c55e)",
        "title": "Natura",
        "subtitle": "Connessioni ecologiche e la frontiera tra naturale e artificiale",
    },
    "letture": {
        "emoji": "📚",
        "color": "#7c3aed",
        "gradient": "linear-gradient(135deg, #7c3aed, #a855f7)",
        "title": "Letture",
        "subtitle": "Riassunti, riflessioni e ispirazioni dai libri che plasmano il futuro",
    },
}

def slugify(text):
    """Convert Italian heading text to URL-safe slug."""
    text = text.lower().strip()
    # Common Italian replacements
    text = text.replace("à", "a").replace("è", "e").replace("é", "e")
    text = text.replace("ì", "i").replace("ò", "o").replace("ù", "u")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")[:60]

def extract_subchapters(html_path):
    """
    Extract subchapters from a chapter HTML file.
    Returns list of dicts: {id, title, content_html}
    """
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Find all <h3> tags and their content until next <h3> or end markers
    # Pattern: <h3 ...>Title</h3> ... (until next <h3> or chapter-nav or footer)
    h3_pattern = re.compile(
        r'<h3(?:\s+id="([^"]*)")?[^>]*>(.*?)</h3>(.*?)(?=<h3[\s>]|<div class="chapter-nav"|<div class="editorial-meta"|<div class="search-section"|</main>|$)',
        re.DOTALL
    )

    subchapters = []
    for match in h3_pattern.finditer(html):
        existing_id = match.group(1)
        title = re.sub(r"<[^>]+>", "", match.group(2)).strip()
        content = match.group(3).strip()

        slug = existing_id if existing_id else slugify(title)
        subchapters.append({
            "id": slug,
            "title": title,
            "content_html": content,
        })

    return subchapters


def render_subchapter_page(chapter_key, chapter_meta, subchapter, idx, total, prev_sc, next_sc):
    """Render a single subchapter page HTML."""
    nav_html = '<div class="subchapter-nav">\n'
    if prev_sc:
        nav_html += f'''  <a href="{prev_sc['id']}.html">
    <span class="nav-label">← Precedente</span>
    <span class="nav-title">{prev_sc['title']}</span>
  </a>\n'''
    if next_sc:
        nav_html += f'''  <a href="{next_sc['id']}.html" class="next">
    <span class="nav-label">Successivo →</span>
    <span class="nav-title">{next_sc['title']}</span>
  </a>\n'''
    nav_html += '</div>'

    return f'''<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subchapter['title']} — {chapter_meta['title']} — Futuro Fortissimo</title>
    <meta name="description" content="{subchapter['title']} — dal capitolo {chapter_meta['title']} di Futuro Fortissimo">
    <meta name="author" content="Michele Merelli">
    <meta name="robots" content="index, follow">
    <meta property="og:title" content="{subchapter['title']} — Futuro Fortissimo">
    <meta property="og:type" content="article">
    <link rel="stylesheet" href="../../css/style.css">
    <link rel="stylesheet" href="../../css/subchapter.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        .chapter-header {{
            background: {chapter_meta['gradient']};
            color: white;
            padding: var(--spacing-lg) 0;
            margin-bottom: var(--spacing-lg);
        }}
    </style>
</head>
<body>
    <div class="reading-progress"></div>
    <div class="container">
        <header class="header">
            <nav class="nav">
                <a href="../../" class="logo">Futuro Fortissimo</a>
                <div class="nav-links">
                    <a href="../../#chapters">Capitoli</a>
                    <a href="index.html">{chapter_meta['emoji']} {chapter_meta['title']}</a>
                </div>
            </nav>
        </header>

        <main class="main">
            <div class="subchapter-page">
                <div class="breadcrumb">
                    <a href="../../">Home</a>
                    <span class="separator">/</span>
                    <a href="index.html">{chapter_meta['title']}</a>
                    <span class="separator">/</span>
                    <span>{idx + 1} di {total}</span>
                </div>

                <h2>{subchapter['title']}</h2>

                {subchapter['content_html']}

                {nav_html}
            </div>
        </main>

        <footer class="footer">
            <div class="footer-content">
                <p>&copy; 2026 Michele Merelli. Tutti i diritti riservati.</p>
                <div class="footer-links">
                    <a href="https://fortissimo.substack.com" target="_blank" rel="noopener noreferrer">Newsletter</a>
                    <a href="https://linkedin.com/in/michelemerelli" target="_blank" rel="noopener noreferrer">LinkedIn</a>
                </div>
            </div>
        </footer>
    </div>
    <script src="../../js/main.js"></script>
    <script src="../../js/subchapter.js"></script>
</body>
</html>'''


def render_chapter_index(chapter_key, chapter_meta, subchapters):
    """Render chapter index page with subchapter grid."""
    cards = ""
    for i, sc in enumerate(subchapters):
        cards += f'''
        <a href="{sc['id']}.html" class="subchapter-card">
            <span class="sc-number">{i + 1}</span>
            <div>
                <div class="sc-title">{sc['title']}</div>
            </div>
        </a>'''

    return f'''<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{chapter_meta['emoji']} {chapter_meta['title']} — Futuro Fortissimo</title>
    <meta name="description" content="{chapter_meta['subtitle']}">
    <meta name="author" content="Michele Merelli">
    <meta name="robots" content="index, follow">
    <meta property="og:title" content="{chapter_meta['emoji']} {chapter_meta['title']} — Futuro Fortissimo">
    <meta property="og:type" content="website">
    <link rel="stylesheet" href="../../css/style.css">
    <link rel="stylesheet" href="../../css/subchapter.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        .chapter-header {{
            background: {chapter_meta['gradient']};
            color: white;
            padding: var(--spacing-xl) 0;
            margin-bottom: var(--spacing-lg);
        }}
        .chapter-title {{
            font-size: 3rem;
            margin-bottom: var(--spacing-sm);
            text-align: center;
        }}
        .chapter-subtitle {{
            font-size: 1.25rem;
            text-align: center;
            opacity: 0.9;
            max-width: 600px;
            margin: 0 auto;
        }}
        .sc-number {{ color: {chapter_meta['color']}; }}
        .subchapter-card:hover {{ border-color: {chapter_meta['color']}; }}
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <nav class="nav">
                <a href="../../" class="logo">Futuro Fortissimo</a>
                <div class="nav-links">
                    <a href="../../#chapters">Capitoli</a>
                </div>
            </nav>
        </header>

        <main class="main">
            <div class="chapter-header">
                <div class="chapter-container" style="max-width:800px;margin:0 auto;padding:0 1rem;">
                    <h1 class="chapter-title">{chapter_meta['emoji']} {chapter_meta['title']}</h1>
                    <p class="chapter-subtitle">{chapter_meta['subtitle']}</p>
                </div>
            </div>

            <div class="section-content" style="max-width:800px;margin:0 auto;">
                <p style="margin-bottom:var(--spacing-lg);color:var(--text-secondary);">
                    {len(subchapters)} sezioni &middot; Clicca per leggere una sezione alla volta
                </p>

                <a href="{subchapters[0]['id']}.html" class="btn btn-primary" style="margin-bottom:var(--spacing-xl);display:inline-block;">
                    Inizia a leggere →
                </a>

                <div class="subchapter-grid">{cards}
                </div>

                <div style="margin-top:var(--spacing-xl);text-align:center;">
                    <a href="../{chapter_key}.html" style="color:var(--text-secondary);font-size:0.9rem;">
                        Visualizza capitolo completo (pagina singola)
                    </a>
                </div>
            </div>
        </main>

        <footer class="footer">
            <div class="footer-content">
                <p>&copy; 2026 Michele Merelli. Tutti i diritti riservati.</p>
                <div class="footer-links">
                    <a href="https://fortissimo.substack.com" target="_blank" rel="noopener noreferrer">Newsletter</a>
                    <a href="https://linkedin.com/in/michelemerelli" target="_blank" rel="noopener noreferrer">LinkedIn</a>
                </div>
            </div>
        </footer>
    </div>
    <script src="../../js/main.js"></script>
</body>
</html>'''


def main():
    repo_root = Path(__file__).parent.parent
    chapters_dir = repo_root / "chapters"

    for chapter_key, meta in CHAPTERS.items():
        src = chapters_dir / f"{chapter_key}.html"
        if not src.exists():
            print(f"SKIP: {src} not found")
            continue

        subchapters = extract_subchapters(src)
        if not subchapters:
            print(f"WARN: no subchapters found in {chapter_key}")
            continue

        out_dir = chapters_dir / chapter_key
        out_dir.mkdir(exist_ok=True)

        # Write chapter index
        index_html = render_chapter_index(chapter_key, meta, subchapters)
        (out_dir / "index.html").write_text(index_html, encoding="utf-8")
        print(f"  {chapter_key}/index.html ({len(subchapters)} subchapters)")

        # Write each subchapter page
        for i, sc in enumerate(subchapters):
            prev_sc = subchapters[i - 1] if i > 0 else None
            next_sc = subchapters[i + 1] if i < len(subchapters) - 1 else None
            page_html = render_subchapter_page(
                chapter_key, meta, sc, i, len(subchapters), prev_sc, next_sc
            )
            (out_dir / f"{sc['id']}.html").write_text(page_html, encoding="utf-8")

        print(f"  >> {len(subchapters)} subchapter pages generated")

    print("\nDone. Original chapter files preserved for backward compatibility.")


if __name__ == "__main__":
    main()
