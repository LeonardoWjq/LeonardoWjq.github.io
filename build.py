#!/usr/bin/env python3
"""
Zero-dependency static site builder for Jiuqi Wang's personal website.

Usage:
  python3 build.py            # Build index.html, publications/index.html, misc/index.html
  python3 build.py --serve    # Build, watch for edits, and serve at http://localhost:8000
"""

from __future__ import annotations

import argparse
import datetime
import html
import http.server
import json
import os
import re
import socketserver
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content"
PUBS_DIR = CONTENT_DIR / "publications"
TEMPLATES_DIR = ROOT / "templates"


# ---------------------------------------------------------------------------
# Lightweight Markdown & Frontmatter Parsers (stdlib only)
# ---------------------------------------------------------------------------

def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML-style --- frontmatter --- and return (meta, body)."""
    text = text.lstrip("\ufeff")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text.strip()

    lines = text.splitlines()
    meta: dict[str, str] = {}
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
        line = lines[idx]
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        meta[key] = val

    if end_idx is None:
        return {}, text.strip()
    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def render_inline_md(text: str) -> str:
    """Render inline Markdown (links, bold, italic, inline code) safely."""
    placeholders: list[str] = []

    def stash(fragment: str) -> str:
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(fragment)
        return token

    # 1. Inline code
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Links [label](url) — allow *italic* or **bold** inside link label
    def repl_link(m: re.Match[str]) -> str:
        label_raw, url = m.group(1), m.group(2).strip()
        label_html = render_inline_emphasis(html.escape(label_raw))
        attrs = ' target="_blank" rel="noopener"' if url.startswith(("http://", "https://")) else ""
        return stash(f'<a href="{html.escape(url, quote=True)}"{attrs}>{label_html}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Escape remaining raw HTML characters
    text = html.escape(text)
    text = render_inline_emphasis(text)

    for idx, fragment in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", fragment)
    return text


def render_inline_emphasis(escaped_text: str) -> str:
    """Apply **bold** and *italic* on already-escaped text."""
    escaped_text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped_text)
    escaped_text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", escaped_text)
    return escaped_text


def render_authors(raw: str) -> str:
    """Render publication author string cleanly, preserving * equal-contribution markers."""
    escaped = html.escape(raw)
    # Handle **Name*** (bold name followed immediately by equal-contribution *)
    escaped = re.sub(
        r"\*\*(.+?)\*\*\*",
        r'<strong>\1</strong><sup class="eq-contrib" aria-label="equal contribution">*</sup>',
        escaped,
    )
    # Handle **Name**
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    # Handle trailing * on co-authors
    escaped = re.sub(
        r"(?<=[\w\.\)])\*",
        r'<sup class="eq-contrib" aria-label="equal contribution">*</sup>',
        escaped,
    )
    return escaped


def render_markdown_blocks(md_text: str) -> str:
    """Render Markdown paragraphs, headings, lists, :::genres, and :::gallery blocks."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Custom :::genres block
        if stripped == ":::genres":
            i += 1
            cards: list[str] = []
            while i < n and lines[i].strip() != ":::":
                item = lines[i].strip()
                if item.startswith("- "):
                    content = item[2:].strip()
                    m = re.match(r"^\*\*(.+?)\*\*:\s*(.+)$", content)
                    if m:
                        genre = html.escape(m.group(1))
                        artists = render_inline_md(m.group(2))
                        cards.append(
                            f'<div class="genre-card">'
                            f'<h3 class="genre-name">{genre}</h3>'
                            f'<p class="genre-artists">{artists}</p>'
                            f"</div>"
                        )
                i += 1
            i += 1  # consume :::
            out.append(f'<div class="genre-grid">{"".join(cards)}</div>')
            continue

        # Custom :::gallery block
        if stripped == ":::gallery":
            i += 1
            figures: list[str] = []
            while i < n and lines[i].strip() != ":::":
                item = lines[i].strip()
                if item.startswith("- "):
                    m = re.match(r"^-\s*!\[([^\]]*)\]\(([^)]+)\)\s*\|\s*(.+)$", item)
                    if m:
                        alt, src, caption = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
                        figures.append(
                            '<figure class="gallery-card">'
                            f'<button type="button" class="gallery-trigger" '
                            f'data-lightbox-src="{html.escape(src, quote=True)}" '
                            f'data-lightbox-alt="{html.escape(alt, quote=True)}" '
                            f'data-lightbox-caption="{html.escape(caption, quote=True)}" '
                            f'aria-label="Enlarge photo: {html.escape(caption, quote=True)}">'
                            f'<img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy">'
                            "</button>"
                            f'<figcaption class="gallery-caption">{html.escape(caption)}</figcaption>'
                            "</figure>"
                        )
                i += 1
            i += 1  # consume :::
            out.append(f'<div class="cooking-gallery">{"".join(figures)}</div>')
            continue

        # Headings
        if stripped.startswith("## "):
            out.append(f"<h2>{render_inline_md(stripped[3:].strip())}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            out.append(f"<h3>{render_inline_md(stripped[4:].strip())}</h3>")
            i += 1
            continue

        # Blockquote / editorial callout
        if stripped.startswith("> "):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith("> "):
                quote_lines.append(lines[i].strip()[2:].strip())
                i += 1
            out.append(f'<blockquote class="editorial-callout"><p>{render_inline_md(" ".join(quote_lines))}</p></blockquote>')
            continue

        # Unordered list
        if stripped.startswith("- "):
            items: list[str] = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(f"<li>{render_inline_md(lines[i].strip()[2:].strip())}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while i < n and lines[i].strip() and not lines[i].strip().startswith(("#", "- ", "> ", ":::")):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline_md(' '.join(para_lines))}</p>")

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Content Loaders
# ---------------------------------------------------------------------------

def load_profile() -> dict[str, Any]:
    return json.loads((CONTENT_DIR / "profile.json").read_text(encoding="utf-8"))


def normalize_news_date(raw: str) -> str:
    """Normalize month names like 'Sept. 2026' or 'June 2025' to uniform 'Sep 2026' / 'Jun 2025'."""
    m = re.match(r"^([A-Za-z]+)\.?\s+(\d{4})$", raw.strip())
    if not m:
        return raw.strip()
    month = m.group(1)[:3].capitalize()
    return f"{month} {m.group(2)}"


def load_news() -> list[tuple[str, str]]:
    text = (CONTENT_DIR / "news.md").read_text(encoding="utf-8")
    items: list[tuple[str, str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        body = stripped[2:].strip()
        m = re.match(r"^\*\*(.+?)\*\*\s+(.+)$", body)
        if m:
            items.append((normalize_news_date(m.group(1)), render_inline_md(m.group(2).strip())))
        else:
            items.append(("", render_inline_md(body)))
    return items


def generate_bibtex(pub: dict[str, Any]) -> str:
    if pub.get("bibtex"):
        return pub["bibtex"]

    clean_authors = pub["authors"].replace("**", "").replace("*", "")
    bib_authors = " and ".join(a.strip() for a in clean_authors.split(",") if a.strip())
    first_author = bib_authors.split(" and ")[0].split()[-1].lower()
    first_author = re.sub(r"[^a-z]", "", first_author) or "wang"
    title_word = next(
        (
            w
            for w in re.findall(r"[a-zA-Z]+", pub["title"].lower())
            if w not in {"a", "an", "the", "on", "of", "for", "in", "to", "towards"}
        ),
        "paper",
    )
    key = f"{first_author}{pub['year']}{title_word}"
    venue = pub["venue"]
    year = pub["year"]

    if pub["category"] == "preprint":
        arxiv_match = re.search(r"(\d{4}\.\d{4,5})", pub.get("arxiv_url", "") or venue)
        arxiv_id = arxiv_match.group(1) if arxiv_match else ""
        extra = f",\n  eprint={{{arxiv_id}}},\n  archivePrefix={{arXiv}}" if arxiv_id else ""
        return (
            f"@article{{{key},\n"
            f"  title={{{pub['title']}}},\n"
            f"  author={{{bib_authors}}},\n"
            f"  journal={{arXiv preprint arXiv:{arxiv_id}}},\n"
            f"  year={{{year}}}{extra}\n"
            f"}}"
        )

    if "JMLR" in venue or "Journal" in venue:
        return (
            f"@article{{{key},\n"
            f"  title={{{pub['title']}}},\n"
            f"  author={{{bib_authors}}},\n"
            f"  journal={{{venue}}},\n"
            f"  year={{{year}}}\n"
            f"}}"
        )

    return (
        f"@inproceedings{{{key},\n"
        f"  title={{{pub['title']}}},\n"
        f"  author={{{bib_authors}}},\n"
        f"  booktitle={{{venue}}},\n"
        f"  year={{{year}}}\n"
        f"}}"
    )


def load_publications() -> list[dict[str, Any]]:
    pubs: list[dict[str, Any]] = []
    for path in sorted(PUBS_DIR.glob("*.md"), reverse=True):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        bib_block = ""
        bib_match = re.search(r"```bibtex\s*\n(.*?)\n```", body, re.S)
        if bib_match:
            bib_block = bib_match.group(1).strip()
            body = (body[: bib_match.start()] + body[bib_match.end() :]).strip()
        slug = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-")
        topics = [t.strip() for t in meta.get("topics", "").split(",") if t.strip()]
        pub: dict[str, Any] = {
            "id": slug,
            "title": meta.get("title", path.stem),
            "authors": meta.get("authors", ""),
            "venue": meta.get("venue", ""),
            "venue_short": meta.get("venue_short", meta.get("venue", "")),
            "year": int(meta.get("year", meta.get("date", "2025")[:4])),
            "date": meta.get("date", "2025-01-01"),
            "category": meta.get("category", "peer-reviewed").lower(),
            "topics": topics,
            "featured": meta.get("featured", "false").lower() == "true",
            "paper_url": meta.get("paper_url", ""),
            "arxiv_url": meta.get("arxiv_url", ""),
            "code_url": meta.get("code_url", ""),
            "note": meta.get("note", ""),
            "tldr": meta.get("tldr", ""),
            "abstract": body,
            "bibtex": bib_block or meta.get("bibtex", ""),
        }
        pub["bibtex_rendered"] = generate_bibtex(pub)
        pubs.append(pub)

    pubs.sort(key=lambda p: p["date"], reverse=True)
    return pubs


# ---------------------------------------------------------------------------
# HTML Component Renderers
# ---------------------------------------------------------------------------

EXT_ARROW_SVG = (
    '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
    '<path d="M5 11L11 5M6 5h5v5" stroke-linecap="round" stroke-linejoin="round"/>'
    "</svg>"
)

LINK_ICONS = {
    "Google Scholar": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<path d="M12 3L2 9l10 6 10-6-10-6z"/><path d="M6 12v5c0 1.66 2.69 3 6 3s6-1.34 6-3v-5"/>'
        "</svg>"
    ),
    "GitHub": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>'
        "</svg>"
    ),
    "LinkedIn": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 11v5M8 8v.01M12 16v-5m0 2a2 2 0 0 1 4 0v3"/>'
        "</svg>"
    ),
    "Email": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'
        "</svg>"
    ),
    "CV (PDF)": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>'
        "</svg>"
    ),
}


def render_pub_item(pub: dict[str, Any], id_prefix: str = "pub") -> str:
    badge_cls = "venue-badge venue-badge--preprint" if pub["category"] == "preprint" else "venue-badge"
    primary_url = pub["paper_url"] or pub["arxiv_url"]
    title_html = (
        f'<a href="{html.escape(primary_url, quote=True)}" target="_blank" rel="noopener">{html.escape(pub["title"])}</a>'
        if primary_url
        else html.escape(pub["title"])
    )

    tldr_html = f'<p class="pub-tldr">{html.escape(pub["tldr"])}</p>' if pub["tldr"] else ""
    note_html = f'<p class="pub-note">★ {html.escape(pub["note"])}</p>' if pub["note"] else ""

    actions: list[str] = []
    if pub["paper_url"]:
        actions.append(
            f'<a class="pub-btn" href="{html.escape(pub["paper_url"], quote=True)}" target="_blank" rel="noopener">'
            f"Paper {EXT_ARROW_SVG}</a>"
        )
    if pub["arxiv_url"]:
        actions.append(
            f'<a class="pub-btn" href="{html.escape(pub["arxiv_url"], quote=True)}" target="_blank" rel="noopener">'
            f"arXiv {EXT_ARROW_SVG}</a>"
        )
    if pub["code_url"]:
        actions.append(
            f'<a class="pub-btn" href="{html.escape(pub["code_url"], quote=True)}" target="_blank" rel="noopener">'
            f"Code {EXT_ARROW_SVG}</a>"
        )

    abs_id = f"{id_prefix}-abs-{pub['id']}"
    bib_id = f"{id_prefix}-bib-{pub['id']}"
    bib_code_id = f"{id_prefix}-bibcode-{pub['id']}"

    if pub["abstract"]:
        actions.append(
            f'<button type="button" class="pub-btn" data-drawer-target="{abs_id}" aria-expanded="false">Abstract</button>'
        )
    actions.append(
        f'<button type="button" class="pub-btn" data-drawer-target="{bib_id}" aria-expanded="false">BibTeX</button>'
    )

    abstract_drawer = (
        f'<div class="pub-drawer" id="{abs_id}"><p>{render_inline_md(pub["abstract"])}</p></div>'
        if pub["abstract"]
        else ""
    )
    bibtex_drawer = (
        f'<div class="pub-drawer" id="{bib_id}">'
        '<div class="bibtex-header">'
        '<span class="bibtex-label">BibTeX Citation</span>'
        f'<button type="button" class="copy-btn" data-copy-target="{bib_code_id}">Copy</button>'
        "</div>"
        f'<pre class="bibtex-code" id="{bib_code_id}">{html.escape(pub["bibtex_rendered"])}</pre>'
        "</div>"
    )

    search_blob = " ".join(
        [pub["title"], pub["authors"].replace("**", ""), pub["venue"], pub["venue_short"], str(pub["year"]), " ".join(pub["topics"])]
    )

    return (
        f'<article class="pub-item" '
        f'data-category="{html.escape(pub["category"], quote=True)}" '
        f'data-search="{html.escape(search_blob, quote=True)}">'
        '<div class="pub-meta-top">'
        f'<span class="{badge_cls}">{html.escape(pub["venue_short"])}</span>'
        "</div>"
        f'<h3 class="pub-title">{title_html}</h3>'
        f'<p class="pub-authors">{render_authors(pub["authors"])}</p>'
        f"{tldr_html}"
        f"{note_html}"
        f'<div class="pub-actions">{"".join(actions)}</div>'
        f"{abstract_drawer}"
        f"{bibtex_drawer}"
        "</article>"
    )


def build_home_content(profile: dict[str, Any], pubs: list[dict[str, Any]], news: list[tuple[str, str]]) -> str:
    about_html = render_markdown_blocks((CONTENT_DIR / "about.md").read_text(encoding="utf-8"))

    # Profile link chips
    chips: list[str] = []
    for idx, link in enumerate(profile["links"]):
        cls = "link-chip link-chip--primary" if link["label"] == "CV (PDF)" else "link-chip"
        attrs = ' target="_blank" rel="noopener"' if link.get("external") else ""
        icon = LINK_ICONS.get(link["label"], "")
        chips.append(
            f'<a href="{html.escape(link["url"], quote=True)}" class="{cls}"{attrs}>'
            f'{icon}<span>{html.escape(link["label"])}</span></a>'
        )

    interests_html = "".join(
        f'<span class="interest-tag">{html.escape(tag)}</span>' for tag in profile["research_interests"]
    )

    # Selected publications
    featured = [p for p in pubs if p["featured"]] or pubs[:4]
    selected_html = "\n".join(render_pub_item(p, id_prefix="home") for p in featured)

    # News rows (show first 7, collapse the rest)
    initial_news_count = 7
    news_rows: list[str] = []
    for idx, (date_str, body_html) in enumerate(news):
        is_extra = idx >= initial_news_count
        extra_attr = ' data-extra="true"' if is_extra else ""
        cls = "news-row is-collapsed" if is_extra else "news-row"
        news_rows.append(
            f'<li class="{cls}"{extra_attr}>'
            f'<span class="news-date">{html.escape(date_str)}</span>'
            f'<span class="news-body">{body_html}</span>'
            "</li>"
        )

    expand_btn = ""
    if len(news) > initial_news_count:
        label = f"Show all {len(news)} updates"
        expand_btn = (
            f'<button type="button" class="expand-btn" id="news-expand-btn" '
            f'data-collapsed-label="{html.escape(label, quote=True)}" aria-expanded="false">{label}</button>'
        )

    # Experience rows
    exp_rows: list[str] = []
    for item in profile["experience"]:
        org_html = (
            f'<a class="exp-org-link" href="{html.escape(item["org_url"], quote=True)}" target="_blank" rel="noopener">{html.escape(item["org"])}</a>'
            if item.get("org_url")
            else html.escape(item["org"])
        )
        exp_rows.append(
            '<div class="timeline-row">'
            f'<span class="timeline-period">{html.escape(item["period"])}</span>'
            "<div>"
            f'<h3 class="timeline-heading">{html.escape(item["role"])} · <span class="timeline-org">{org_html}</span>'
            f'<span class="timeline-loc">{html.escape(item["location"])}</span></h3>'
            f'<p class="timeline-desc">{html.escape(item["summary"])}</p>'
            "</div>"
            "</div>"
        )

    # Education rows
    edu_rows: list[str] = []
    for item in profile["education"]:
        inst_html = (
            f'<a class="exp-org-link" href="{html.escape(item["institution_url"], quote=True)}" target="_blank" rel="noopener">{html.escape(item["institution"])}</a>'
            if item.get("institution_url")
            else html.escape(item["institution"])
        )
        edu_rows.append(
            '<div class="timeline-row">'
            f'<span class="timeline-period">{html.escape(item["period"])}</span>'
            "<div>"
            f'<h3 class="timeline-heading">{html.escape(item["degree"])} · <span class="timeline-org">{inst_html}</span>'
            f'<span class="timeline-loc">{html.escape(item["location"])}</span></h3>'
            f'<p class="timeline-desc">{html.escape(item["details"])}</p>'
            "</div>"
            "</div>"
        )

    teaching_items = "".join(
        f'<li><span><strong>{html.escape(t["course"])}</strong> · {html.escape(t["institution"])}</span>'
        f'<span class="compact-meta">{html.escape(t["period"])}</span></li>'
        for t in profile["teaching"]
    )
    honor_items = "".join(
        f'<li><span>{html.escape(h["title"])}</span>'
        f'<span class="compact-meta">{html.escape(h["period"])}</span></li>'
        for h in profile["honors"]
    )
    review_items = "".join(
        f'<li><span><strong>{html.escape(r["venue"])}</strong></span>'
        f'<span class="compact-meta">{html.escape(r["years"])}</span></li>'
        for r in profile["reviewing"]
    )

    return f"""
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <h1 class="hero-name">{html.escape(profile["name"])}</h1>
          <div class="prose">
            {about_html}
          </div>
          <div class="profile-links">
            {"".join(chips)}
          </div>
        </div>

        <aside class="hero-aside" aria-label="Profile overview">
          <div class="portrait-frame">
            <img src="{html.escape(profile["avatar"], quote=True)}" alt="{html.escape(profile["avatar_alt"], quote=True)}">
          </div>
          <div class="aside-card">
            <p class="aside-label">Research Focus</p>
            <div class="interest-tags">
              {interests_html}
            </div>
            <div class="aside-meta">
              <span>{html.escape(profile["location"])}</span>
              <a href="mailto:{html.escape(profile["email"], quote=True)}">{html.escape(profile["email"])}</a>
            </div>
          </div>
        </aside>
      </div>
    </section>

    <section class="section" id="news">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">News</h2>
        </div>
        <ul class="news-list">
          {"".join(news_rows)}
        </ul>
        {expand_btn}
      </div>
    </section>

    <section class="section" id="education">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">Education</h2>
          <a href="{html.escape(profile["cv_url"], quote=True)}" class="section-link" target="_blank" rel="noopener">Full CV (PDF) ↗</a>
        </div>
        <div class="timeline-list">
          {"".join(edu_rows)}
        </div>
      </div>
    </section>

    <section class="section" id="industry-experience">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">Industry Experience</h2>
        </div>
        <div class="timeline-list">
          {"".join(exp_rows)}
        </div>
      </div>
    </section>

    <section class="section" id="selected-publications">
      <div class="container">
        <div class="section-header">
          <div>
            <h2 class="section-title">Selected Publications</h2>
            <p class="section-subtitle">Recent highlights across RL theory, in-context learning, continual plasticity, and deep research agents.</p>
          </div>
          <a href="/publications/" class="section-link">View all {len(pubs)} publications →</a>
        </div>
        <div class="pub-list">
          {selected_html}
        </div>
      </div>
    </section>

    <section class="section" id="service">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">Honors, Teaching &amp; Service</h2>
        </div>
        <div class="service-grid">
          <div class="service-stack">
            <div class="service-card">
              <h3>Honors &amp; Awards</h3>
              <ul class="compact-list">
                {honor_items}
              </ul>
            </div>
            <div class="service-card">
              <h3>Teaching Assistantships</h3>
              <ul class="compact-list">
                {teaching_items}
              </ul>
            </div>
          </div>
          <div class="service-card">
            <h3>Peer Review</h3>
            <ul class="compact-list compact-list--divided">
              {review_items}
            </ul>
          </div>
        </div>
      </div>
    </section>
    """


def build_publications_content(profile: dict[str, Any], pubs: list[dict[str, Any]]) -> str:
    peer_count = sum(1 for p in pubs if p["category"] == "peer-reviewed")
    preprint_count = sum(1 for p in pubs if p["category"] == "preprint")

    pub_cards = "\n".join(render_pub_item(p, id_prefix="arch") for p in pubs)

    return f"""
    <section class="page-hero" style="padding-bottom: 1.75rem;">
      <div class="container">
        <h1 class="page-title">Publications</h1>
        <div class="page-stats" style="margin-top: 0.75rem;">
          <span><strong>{len(pubs)}</strong> Total</span>
          <span><strong>{peer_count}</strong> Peer-Reviewed</span>
          <span><strong>{preprint_count}</strong> Preprints</span>
          <span><sup class="eq-contrib">*</sup> indicates equal contribution</span>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top: 1.5rem;">
      <div class="container">
        <div class="pub-list" id="pub-archive">
          {pub_cards}
        </div>
      </div>
    </section>
    """


def build_misc_content() -> str:
    misc_md = (CONTENT_DIR / "misc.md").read_text(encoding="utf-8")
    misc_html = render_markdown_blocks(misc_md)
    return f"""
    <section class="page-hero" style="padding-bottom: 1.5rem;">
      <div class="container">
        <h1 class="page-title" style="margin-bottom: 0;">Miscellaneous</h1>
      </div>
    </section>

    <section class="section" style="padding-top: 2.25rem;">
      <div class="container misc-content">
        {misc_html}
      </div>
    </section>
    """


def render_page(
    template: str,
    profile: dict[str, Any],
    *,
    page_title: str,
    active_nav: str,
    main_content: str,
) -> str:
    asset_ver = str(
        int(
            max(
                (ROOT / "assets" / "css" / "style.css").stat().st_mtime,
                (ROOT / "assets" / "js" / "main.js").stat().st_mtime,
            )
        )
    )
    replacements = {
        "{{page_title}}": html.escape(page_title),
        "{{meta_description}}": html.escape(profile["description"]),
        "{{site_name}}": html.escape(profile["name"]),
        "{{cv_url}}": html.escape(profile["cv_url"], quote=True),
        "{{nav_home_active}}": " is-active" if active_nav == "home" else "",
        "{{nav_pubs_active}}": " is-active" if active_nav == "publications" else "",
        "{{nav_misc_active}}": " is-active" if active_nav == "misc" else "",
        "{{main_content}}": main_content,
        "{{year}}": str(datetime.date.today().year),
        "{{location}}": html.escape(profile["location"]),
        "{{email}}": html.escape(profile["email"]),
        "{{asset_ver}}": asset_ver,
    }
    output = template
    for key, val in replacements.items():
        output = output.replace(key, val)
    return output


def build_site() -> None:
    t0 = time.perf_counter()
    template = (TEMPLATES_DIR / "base.html").read_text(encoding="utf-8")
    profile = load_profile()
    pubs = load_publications()
    news = load_news()

    pages = [
        (
            ROOT / "index.html",
            render_page(
                template,
                profile,
                page_title=profile["title"],
                active_nav="home",
                main_content=build_home_content(profile, pubs, news),
            ),
        ),
        (
            ROOT / "publications" / "index.html",
            render_page(
                template,
                profile,
                page_title=f"Publications — {profile['name']}",
                active_nav="publications",
                main_content=build_publications_content(profile, pubs),
            ),
        ),
        (
            ROOT / "misc" / "index.html",
            render_page(
                template,
                profile,
                page_title=f"Misc — {profile['name']}",
                active_nav="misc",
                main_content=build_misc_content(),
            ),
        ),
    ]

    for out_path, content in pages:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"[build] Generated {len(pages)} pages ({len(pubs)} publications, {len(news)} news items) in {elapsed_ms:.1f}ms")


# ---------------------------------------------------------------------------
# Local Preview Server with Live Auto-Rebuild
# ---------------------------------------------------------------------------

def snapshot_mtimes() -> dict[str, float]:
    watch_dirs = [CONTENT_DIR, TEMPLATES_DIR, ROOT / "assets"]
    mtimes: dict[str, float] = {}
    for d in watch_dirs:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                try:
                    mtimes[str(p)] = p.stat().st_mtime
                except OSError:
                    pass
    return mtimes


def watch_loop(stop_event: threading.Event) -> None:
    prev = snapshot_mtimes()
    while not stop_event.is_set():
        time.sleep(0.8)
        curr = snapshot_mtimes()
        if curr != prev:
            prev = curr
            try:
                build_site()
            except Exception as exc:
                print(f"[build] Error during rebuild: {exc}")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[serve] {self.address_string()} - {format % args}")


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def serve_site(port: int) -> None:
    build_site()
    stop_event = threading.Event()
    watcher = threading.Thread(target=watch_loop, args=(stop_event,), daemon=True)
    watcher.start()

    with ReusableThreadingTCPServer(("127.0.0.1", port), QuietHandler) as httpd:
        print(f"[serve] Preview live at http://localhost:{port} (watching content/, templates/, assets/)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[serve] Shutting down.")
        finally:
            stop_event.set()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and preview Jiuqi Wang's website.")
    parser.add_argument("--serve", action="store_true", help="Serve locally and auto-rebuild on file edits.")
    parser.add_argument("--port", type=int, default=8000, help="Port for --serve (default: 8000).")
    args = parser.parse_args()

    if args.serve:
        serve_site(args.port)
    else:
        build_site()


if __name__ == "__main__":
    main()
