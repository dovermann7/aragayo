#!/usr/bin/env python3
"""
aragayo.com Static Site Generator
Zero-dependency Python 3.12 SSG for Obsidian Markdown -> Bilingual (KO/EN) Static Site
Features:
- Light-first Observatory Library design with dark mode toggle
- Bilingual KO/EN routing with paired translation switcher
- Obsidian [[wikilinks]], Backlinks, and Hover Preview data
- Tufte-style Sidenotes from Markdown footnotes [^1]
- Protected LaTeX math ($...$, $$...$$) for KaTeX rendering
- Interactive Knowledge Graph JSON, Search Index JSON, RSS, Sitemap
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import http.server
import json
import os
import re
import shutil
import socketserver
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
VAULT_DIR = ROOT / "vault"
SRC_DIR = ROOT / "src"
DIST_DIR = ROOT / "dist"
SITE_URL = "https://aragayo.com"

DOMAINS = {
    "cosmology": {
        "ko": "우주론 · 양자역학",
        "en": "Cosmology & Quantum",
        "color": "#3B5998",
        "badge_bg": "rgba(59, 89, 152, 0.10)",
    },
    "mathematics": {
        "ko": "위상수학 · 공간대수학",
        "en": "Topology & Geometric Algebra",
        "color": "#9A5B25",
        "badge_bg": "rgba(154, 91, 37, 0.11)",
    },
    "humanities": {
        "ko": "문학 · 철학 · 역사",
        "en": "Literature, Philosophy & History",
        "color": "#2E6F5E",
        "badge_bg": "rgba(46, 111, 94, 0.10)",
    },
    "synthesis": {
        "ko": "융합 사유",
        "en": "Synthesis",
        "color": "#7A3E65",
        "badge_bg": "rgba(122, 62, 101, 0.10)",
    },
}

STAGES = {
    "seed": {"ko": "씨앗", "en": "Seed", "symbol": "◦"},
    "budding": {"ko": "새싹", "en": "Budding", "symbol": "◐"},
    "evergreen": {"ko": "상록수", "en": "Evergreen", "symbol": "●"},
}

UI = {
    "ko": {
        "site_title": "aragayo — 알아가요",
        "tagline": "우주론·양자역학·위상수학·공간대수학과 문학·철학·역사가 만나는 사유의 서재",
        "nav_home": "서재",
        "nav_essays": "에세이",
        "nav_garden": "지식 가든",
        "nav_graph": "지식 그래프",
        "nav_atlas": "아틀라스 · 랩",
        "nav_about": "소개",
        "search_placeholder": "개념, 수식, 에세이 검색… (Ctrl+K)",
        "search_btn": "검색",
        "hero_kicker": "OBSERVATORY LIBRARY · ARAGAYO.COM",
        "hero_title": "수식과 서사 사이,<br />세계를 <em>알아가요</em>.",
        "hero_desc": "우주론과 양자역학의 시공간, 위상수학과 공간대수학의 구조, 그리고 문학·철학·역사가 남긴 인간의 질문을 하나의 지식 지도 위에 기록합니다.",
        "hero_cta_essays": "에세이 읽기",
        "hero_cta_graph": "지식 그래프 탐색",
        "featured_essays": "대표 에세이",
        "recent_garden": "자라나는 지식 가든",
        "view_all": "전체 보기 →",
        "all_domains": "전체 영역",
        "backlinks_title": "이 문서를 가리키는 연결 (Backlinks)",
        "no_backlinks": "아직 이 문서를 참조하는 다른 노트가 없습니다.",
        "toc_title": "목차",
        "reading_time": "분 읽기",
        "updated": "수정",
        "published": "발행",
        "graph_title": "지식 그래프",
        "graph_desc": "에세이와 지식 가든 노트 사이의 개념 연결망을 탐색하세요. 노드를 드래그하거나 클릭해 해당 문서로 이동할 수 있습니다.",
        "atlas_title": "아틀라스 & 인터랙티브 랩",
        "atlas_desc": "과학사·철학사·역사의 교차 연표와 위상수학·공간대수학·양자 파동을 직접 조작해 보는 실험실입니다.",
        "essays_desc": "수리·물리학과 인문학의 경계에서 완성된 호흡으로 써 내려간 장문 에세이입니다.",
        "garden_desc": "완결된 논문보다 살아 움직이는 사유의 노트를 기록합니다. 개념은 씨앗에서 상록수로 자라납니다.",
        "about_title": "aragayo.com에 대하여",
        "footer_note": "Obsidian에서 집필하고 Git으로 발행하는 융합 지식 서재.",
        "theme_toggle": "테마 전환",
        "lang_switch": "EN",
        "close": "닫기",
        "no_results": "검색 결과가 없습니다.",
    },
    "en": {
        "site_title": "aragayo — Observatory Library",
        "tagline": "An interdisciplinary library connecting cosmology, quantum mechanics, topology, geometric algebra, literature, philosophy, and history.",
        "nav_home": "Library",
        "nav_essays": "Essays",
        "nav_garden": "Garden",
        "nav_graph": "Graph",
        "nav_atlas": "Atlas & Lab",
        "nav_about": "About",
        "search_placeholder": "Search concepts, essays, notes… (Ctrl+K)",
        "search_btn": "Search",
        "hero_kicker": "OBSERVATORY LIBRARY · ARAGAYO.COM",
        "hero_title": "Between equations and narrative,<br />we <em>come to know</em>.",
        "hero_desc": "Mapping spacetime in cosmology and quantum mechanics, structure in topology and geometric algebra, and human inquiry across literature, philosophy, and history.",
        "hero_cta_essays": "Read Essays",
        "hero_cta_graph": "Explore Knowledge Graph",
        "featured_essays": "Featured Essays",
        "recent_garden": "Growing in the Garden",
        "view_all": "View all →",
        "all_domains": "All Domains",
        "backlinks_title": "Connected Notes (Backlinks)",
        "no_backlinks": "No other notes link here yet.",
        "toc_title": "Contents",
        "reading_time": "min read",
        "updated": "Updated",
        "published": "Published",
        "graph_title": "Knowledge Graph",
        "graph_desc": "Explore how essays and garden notes connect across disciplines. Drag nodes or click any node to open its document.",
        "atlas_title": "Atlas & Interactive Lab",
        "atlas_desc": "A cross-disciplinary timeline of science, philosophy, and history alongside interactive experiments in topology, geometric algebra, and quantum waves.",
        "essays_desc": "Long-form essays written at the intersection of mathematical physics and the humanities.",
        "garden_desc": "Living notes rather than static posts. Ideas grow from Seed to Budding to Evergreen through interconnected links.",
        "about_title": "About aragayo.com",
        "footer_note": "An interdisciplinary knowledge library authored in Obsidian and published via Git.",
        "theme_toggle": "Toggle theme",
        "lang_switch": "한국어",
        "close": "Close",
        "no_results": "No matching documents found.",
    },
}


@dataclass
class Doc:
    slug: str
    lang: str
    collection: str  # 'essays' or 'garden'
    title: str
    summary: str
    domain: str
    stage: str
    date: str
    updated: str
    tags: List[str]
    pair: str
    body_md: str
    html_content: str = ""
    toc: List[Tuple[int, str, str]] = field(default_factory=list)
    outgoing_links: List[str] = field(default_factory=list)
    backlinks: List[str] = field(default_factory=list)
    reading_minutes: int = 3

    @property
    def url(self) -> str:
        return f"/{self.lang}/{self.collection}/{self.slug}/"


def parse_frontmatter(raw: str) -> Tuple[Dict[str, object], str]:
    raw = raw.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw
    parts = re.split(r"^---\s*$", raw, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return {}, raw
    fm_block, body = parts[1], parts[2].strip()
    meta: Dict[str, object] = {}
    for line in fm_block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            items = [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
            meta[k] = items
        else:
            meta[k] = v.strip('"').strip("'")
    return meta, body


def slugify_heading(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text).strip().lower()
    clean = re.sub(r"[^\w\s가-힣-]", "", clean)
    clean = re.sub(r"\s+", "-", clean)
    return clean or "section"


def estimate_reading_time(md: str, lang: str) -> int:
    plain = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]+\$|`[^`]+`|\[([^\]]+)\]\([^)]+\)", r"\1", md)
    if lang == "ko":
        chars = len(re.sub(r"\s+", "", plain))
        return max(1, round(chars / 450))
    words = len(plain.split())
    return max(1, round(words / 210))


def render_markdown(
    md: str,
    lang: str,
    slug_map: Dict[str, Doc],
) -> Tuple[str, List[Tuple[int, str, str]], List[str]]:
    # 1. Extract footnote definitions [^id]: text
    footnotes: Dict[str, str] = {}
    body_lines: List[str] = []
    fn_pattern = re.compile(r"^\[\^([^\]]+)\]:\s*(.+)$")
    for line in md.splitlines():
        m = fn_pattern.match(line)
        if m:
            footnotes[m.group(1).strip()] = m.group(2).strip()
        else:
            body_lines.append(line)
    text = "\n".join(body_lines)

    # 2. Protect fenced code blocks and math blocks
    placeholders: Dict[str, str] = {}

    def stash(content: str) -> str:
        key = f"@@PH{len(placeholders)}@@"
        placeholders[key] = content
        return key

    def replace_code_block(m: re.Match[str]) -> str:
        code_lang = html.escape(m.group(1) or "")
        code_body = html.escape(m.group(2))
        cls = f' class="language-{code_lang}"' if code_lang else ""
        return stash(f"<pre><code{cls}>{code_body}</code></pre>")

    text = re.sub(r"```([a-zA-Z0-9_-]*)\n([\s\S]*?)```", replace_code_block, text)

    def replace_display_math(m: re.Match[str]) -> str:
        expr = html.escape(m.group(1).strip())
        return stash(f'<div class="math-display">\\[{expr}\\]</div>')

    text = re.sub(r"\$\$([\s\S]*?)\$\$", replace_display_math, text)

    def replace_inline_math(m: re.Match[str]) -> str:
        expr = html.escape(m.group(1).strip())
        return stash(f'<span class="math-inline">\\({expr}\\)</span>')

    text = re.sub(r"(?<!\\)\$([^\n$]+?)(?<!\\)\$", replace_inline_math, text)

    outgoing: List[str] = []
    toc: List[Tuple[int, str, str]] = []
    sidenote_counter = 0

    def render_inline(s: str) -> str:
        nonlocal sidenote_counter
        # Inline code
        s = re.sub(
            r"`([^`]+)`",
            lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"),
            s,
        )
        # Escape remaining raw HTML except our placeholders
        s = html.escape(s)

        # Obsidian wikilinks [[target]] or [[target|label]]
        def replace_wikilink(m: re.Match[str]) -> str:
            inner = m.group(1)
            if "|" in inner:
                target, label = inner.split("|", 1)
            else:
                target, label = inner, inner
            target_key = target.strip().lower()
            doc = slug_map.get(target_key)
            if doc:
                if doc.slug not in outgoing:
                    outgoing.append(doc.slug)
                display = label.strip() if "|" in inner else doc.title
                return (
                    f'<a class="wikilink" href="{doc.url}" '
                    f'data-preview-slug="{html.escape(doc.slug)}">{display}</a>'
                )
            return f'<span class="wikilink-missing">{label.strip()}</span>'

        s = re.sub(r"\[\[([^\]]+)\]\]", replace_wikilink, s)

        # Standard markdown links [label](url)
        s = re.sub(
            r"\[([^\]]+)\]\(([^)]+)\)",
            lambda m: f'<a href="{m.group(2)}" class="ext-link">{m.group(1)}</a>',
            s,
        )

        # Footnotes -> Tufte sidenotes [^id]
        def replace_fn(m: re.Match[str]) -> str:
            nonlocal sidenote_counter
            fn_id = m.group(1).strip()
            note_text = footnotes.get(fn_id)
            if not note_text:
                return ""
            sidenote_counter += 1
            rendered_note = html.escape(note_text)
            rendered_note = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered_note)
            rendered_note = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", rendered_note)
            cb_id = f"sn-{sidenote_counter}"
            return (
                f'<label for="{cb_id}" class="margin-toggle sidenote-number" '
                f'aria-label="Sidenote {sidenote_counter}">{sidenote_counter}</label>'
                f'<input type="checkbox" id="{cb_id}" class="margin-toggle" />'
                f'<span class="sidenote"><span class="sidenote-idx">{sidenote_counter}.</span> {rendered_note}</span>'
            )

        s = re.sub(r"\[\^([^\]]+)\]", replace_fn, s)

        # Bold & Italic
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        return s

    # 3. Block-level parsing
    lines = text.splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Standalone placeholder (code block or display math)
        if re.fullmatch(r"@@PH\d+@@", stripped):
            out.append(stripped)
            i += 1
            continue

        # Horizontal rule
        if re.fullmatch(r"(-{3,}|\*{3,})", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            anchor = slugify_heading(raw_title)
            if level in (2, 3):
                toc.append((level, anchor, raw_title))
            out.append(f'<h{level} id="{anchor}">{render_inline(raw_title)}</h{level}>')
            i += 1
            continue

        # Blockquote / Callout
        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            first = q_lines[0] if q_lines else ""
            cm = re.match(r"^\[!(note|quote|tip|insight)\]\s*(.*)$", first, re.IGNORECASE)
            if cm:
                ctype = cm.group(1).lower()
                ctitle = cm.group(2).strip() or ctype.capitalize()
                cbody = "<br />".join(render_inline(x) for x in q_lines[1:] if x.strip())
                out.append(
                    f'<aside class="callout callout-{ctype}">'
                    f'<div class="callout-title">{html.escape(ctitle)}</div>'
                    f"<p>{cbody}</p></aside>"
                )
            else:
                qbody = "<br />".join(render_inline(x) for x in q_lines if x.strip())
                out.append(f"<blockquote><p>{qbody}</p></blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(render_inline(re.sub(r"^[-*]\s+", "", lines[i].strip())))
                i += 1
            out.append("<ul>" + "".join(f"<li>{it}</li>" for it in items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(render_inline(re.sub(r"^\d+\.\s+", "", lines[i].strip())))
                i += 1
            out.append("<ol>" + "".join(f"<li>{it}</li>" for it in items) + "</ol>")
            continue

        # Paragraph
        p_lines = []
        while i < len(lines):
            cur = lines[i].strip()
            if (
                not cur
                or re.match(r"^(#{1,4})\s+", cur)
                or cur.startswith(">")
                or re.match(r"^[-*]\s+", cur)
                or re.match(r"^\d+\.\s+", cur)
                or re.fullmatch(r"(-{3,}|\*{3,})", cur)
                or re.fullmatch(r"@@PH\d+@@", cur)
            ):
                break
            p_lines.append(cur)
            i += 1
        out.append(f"<p>{render_inline(' '.join(p_lines))}</p>")

    html_out = "\n".join(out)
    # Restore placeholders (multiple passes in case of nested inline code)
    for _ in range(3):
        for k, v in placeholders.items():
            html_out = html_out.replace(k, v)

    return html_out, toc, outgoing


def load_vault() -> List[Doc]:
    docs: List[Doc] = []
    for collection in ("essays", "garden"):
        for lang in ("ko", "en"):
            folder = VAULT_DIR / collection / lang
            if not folder.exists():
                continue
            for md_file in sorted(folder.glob("*.md")):
                raw = md_file.read_text(encoding="utf-8")
                meta, body = parse_frontmatter(raw)
                slug = str(meta.get("slug") or md_file.stem).strip()
                title = str(meta.get("title") or slug).strip()
                summary = str(meta.get("summary") or "").strip()
                domain = str(meta.get("domain") or "synthesis").strip()
                if domain not in DOMAINS:
                    domain = "synthesis"
                stage = str(meta.get("stage") or "evergreen").strip()
                if stage not in STAGES:
                    stage = "evergreen"
                date = str(meta.get("date") or "2026-12-04").strip()
                updated = str(meta.get("updated") or date).strip()
                tags = meta.get("tags") if isinstance(meta.get("tags"), list) else []
                pair = str(meta.get("pair") or slug).strip()
                doc = Doc(
                    slug=slug,
                    lang=lang,
                    collection=collection,
                    title=title,
                    summary=summary,
                    domain=domain,
                    stage=stage,
                    date=date,
                    updated=updated,
                    tags=[str(t) for t in tags],
                    pair=pair,
                    body_md=body,
                    reading_minutes=estimate_reading_time(body, lang),
                )
                docs.append(doc)

    # Render markdown per language with wikilink lookup
    for lang in ("ko", "en"):
        lang_docs = [d for d in docs if d.lang == lang]
        slug_map: Dict[str, Doc] = {}
        for d in lang_docs:
            slug_map[d.slug.lower()] = d
            slug_map[d.title.lower()] = d
        for d in lang_docs:
            html_content, toc, outgoing = render_markdown(d.body_md, lang, slug_map)
            d.html_content = html_content
            d.toc = toc
            d.outgoing_links = outgoing

        # Compute backlinks
        by_slug = {d.slug: d for d in lang_docs}
        for d in lang_docs:
            for target_slug in d.outgoing_links:
                if target_slug in by_slug and d.slug not in by_slug[target_slug].backlinks:
                    by_slug[target_slug].backlinks.append(d.slug)

    return docs


def domain_badge(domain_key: str, lang: str) -> str:
    d = DOMAINS.get(domain_key, DOMAINS["synthesis"])
    return (
        f'<span class="domain-badge" style="--badge-color:{d["color"]};--badge-bg:{d["badge_bg"]}">'
        f'{html.escape(d[lang])}</span>'
    )


def stage_badge(stage_key: str, lang: str) -> str:
    s = STAGES.get(stage_key, STAGES["evergreen"])
    return f'<span class="stage-badge" data-stage="{stage_key}">{s["symbol"]} {html.escape(s[lang])}</span>'


def render_shell(
    *,
    lang: str,
    title: str,
    description: str,
    active_nav: str,
    alt_url: str,
    body_html: str,
    canonical_path: str,
    extra_scripts: str = "",
) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    full_title = f"{title} · aragayo.com" if title else t["site_title"]

    def nav_cls(key: str) -> str:
        return ' class="active"' if active_nav == key else ""

    return f"""<!DOCTYPE html>
<html lang="{lang}" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <link rel="canonical" href="{SITE_URL}{canonical_path}" />
  <link rel="alternate" hreflang="{other_lang}" href="{SITE_URL}{alt_url}" />
  <link rel="alternate" type="application/rss+xml" title="aragayo.com RSS ({lang.upper()})" href="/rss-{lang}.xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Noto+Serif+KR:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <link rel="stylesheet" href="/assets/styles.css" />
  <script>
    (function () {{
      var saved = localStorage.getItem('aragayo-theme');
      var theme = saved || 'light';
      document.documentElement.setAttribute('data-theme', theme);
    }})();
  </script>
</head>
<body data-lang="{lang}">
  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="/{lang}/">
        <span class="brand-mark" aria-hidden="true">◎</span>
        <span class="brand-name">aragayo</span>
        <span class="brand-sub">.com</span>
      </a>

      <nav class="site-nav" aria-label="Main navigation">
        <a href="/{lang}/"{nav_cls("home")}>{t["nav_home"]}</a>
        <a href="/{lang}/essays/"{nav_cls("essays")}>{t["nav_essays"]}</a>
        <a href="/{lang}/garden/"{nav_cls("garden")}>{t["nav_garden"]}</a>
        <a href="/{lang}/graph/"{nav_cls("graph")}>{t["nav_graph"]}</a>
        <a href="/{lang}/atlas/"{nav_cls("atlas")}>{t["nav_atlas"]}</a>
        <a href="/{lang}/about/"{nav_cls("about")}>{t["nav_about"]}</a>
      </nav>

      <div class="header-actions">
        <button type="button" class="icon-btn" id="open-search-btn" aria-label="{t["search_btn"]}" title="{t["search_placeholder"]}">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
          <span class="kbd-hint">⌘K</span>
        </button>
        <a class="lang-btn" href="{alt_url}" hreflang="{other_lang}">{t["lang_switch"]}</a>
        <button type="button" class="icon-btn" id="theme-toggle-btn" aria-label="{t["theme_toggle"]}" title="{t["theme_toggle"]}">
          <span class="theme-icon-light" aria-hidden="true">☀</span>
          <span class="theme-icon-dark" aria-hidden="true">☾</span>
        </button>
      </div>
    </div>
  </header>

  <main class="site-main">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>
        <div class="footer-brand">aragayo.com</div>
        <p class="footer-note">{t["footer_note"]}</p>
      </div>
      <div class="footer-links">
        <a href="/{lang}/essays/">{t["nav_essays"]}</a>
        <a href="/{lang}/garden/">{t["nav_garden"]}</a>
        <a href="/{lang}/graph/">{t["nav_graph"]}</a>
        <a href="/{lang}/atlas/">{t["nav_atlas"]}</a>
        <a href="/rss-{lang}.xml">RSS</a>
      </div>
    </div>
  </footer>

  <!-- Search Dialog (native <dialog> with light dismiss) -->
  <dialog id="search-dialog" class="search-dialog" aria-label="{t["search_btn"]}">
    <div class="search-modal-inner">
      <div class="search-input-row">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input type="search" id="search-input" placeholder="{t["search_placeholder"]}" autocomplete="off" />
        <button type="button" id="close-search-btn" class="close-btn">{t["close"]}</button>
      </div>
      <div id="search-results" class="search-results" data-empty="{html.escape(t["no_results"])}"></div>
    </div>
  </dialog>

  <!-- Wikilink Hover Preview Popover -->
  <div id="link-preview" class="link-preview" role="tooltip" hidden></div>

  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>
  <script defer src="/assets/app.js"></script>
  {extra_scripts}
</body>
</html>
"""


def render_doc_card(doc: Doc, show_stage: bool = False) -> str:
    stage_html = stage_badge(doc.stage, doc.lang) if show_stage else ""
    t = UI[doc.lang]
    return f"""
    <article class="doc-card" data-domain="{doc.domain}">
      <div class="doc-card-meta">
        {domain_badge(doc.domain, doc.lang)}
        {stage_html}
        <time datetime="{doc.date}">{doc.date}</time>
      </div>
      <h3 class="doc-card-title"><a href="{doc.url}">{html.escape(doc.title)}</a></h3>
      <p class="doc-card-summary">{html.escape(doc.summary)}</p>
      <div class="doc-card-foot">
        <span class="read-time">{doc.reading_minutes}{t["reading_time"]}</span>
        <div class="tag-row">
          {"".join(f'<span class="tag">#{html.escape(tag)}</span>' for tag in doc.tags[:3])}
        </div>
      </div>
    </article>
    """


def build_home(lang: str, docs: List[Doc]) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    essays = sorted([d for d in docs if d.lang == lang and d.collection == "essays"], key=lambda x: x.date, reverse=True)
    garden = sorted([d for d in docs if d.lang == lang and d.collection == "garden"], key=lambda x: x.updated, reverse=True)

    domain_pills = "".join(
        f'<a class="domain-pill" href="/{lang}/garden/?domain={k}" style="--pill-color:{v["color"]}">'
        f'<span class="dot"></span>{html.escape(v[lang])}</a>'
        for k, v in DOMAINS.items()
    )

    body = f"""
    <section class="hero">
      <div class="hero-copy">
        <div class="hero-kicker">{t["hero_kicker"]}</div>
        <h1 class="hero-title">{t["hero_title"]}</h1>
        <p class="hero-desc">{t["hero_desc"]}</p>
        <div class="hero-actions">
          <a class="btn-primary" href="/{lang}/essays/">{t["hero_cta_essays"]}</a>
          <a class="btn-secondary" href="/{lang}/graph/">{t["hero_cta_graph"]}</a>
        </div>
        <div class="domain-strip">{domain_pills}</div>
      </div>
      <div class="hero-visual" aria-label="Interactive mini knowledge constellation">
        <canvas id="hero-constellation" width="460" height="360"></canvas>
        <div class="hero-visual-caption">aragayo.com · {len(essays) + len(garden)} interconnected nodes</div>
      </div>
    </section>

    <section class="home-section">
      <div class="section-head">
        <h2>{t["featured_essays"]}</h2>
        <a class="section-more" href="/{lang}/essays/">{t["view_all"]}</a>
      </div>
      <div class="card-grid card-grid-2">
        {"".join(render_doc_card(d, show_stage=False) for d in essays[:4])}
      </div>
    </section>

    <section class="home-section">
      <div class="section-head">
        <h2>{t["recent_garden"]}</h2>
        <a class="section-more" href="/{lang}/garden/">{t["view_all"]}</a>
      </div>
      <div class="card-grid card-grid-3">
        {"".join(render_doc_card(d, show_stage=True) for d in garden[:6])}
      </div>
    </section>
    """

    return render_shell(
        lang=lang,
        title="",
        description=t["tagline"],
        active_nav="home",
        alt_url=f"/{other_lang}/",
        body_html=body,
        canonical_path=f"/{lang}/",
        extra_scripts='<script defer src="/assets/hero-constellation.js"></script>',
    )


def build_collection_page(lang: str, collection: str, docs: List[Doc]) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    items = sorted([d for d in docs if d.lang == lang and d.collection == collection], key=lambda x: x.date, reverse=True)
    heading = t["nav_essays"] if collection == "essays" else t["nav_garden"]
    desc = t["essays_desc"] if collection == "essays" else t["garden_desc"]

    filter_btns = f'<button type="button" class="filter-btn active" data-filter="all">{t["all_domains"]}</button>' + "".join(
        f'<button type="button" class="filter-btn" data-filter="{k}">{html.escape(v[lang])}</button>'
        for k, v in DOMAINS.items()
    )

    grid_cls = "card-grid-2" if collection == "essays" else "card-grid-3"
    body = f"""
    <section class="page-header">
      <h1>{heading}</h1>
      <p class="page-lead">{desc}</p>
      <div class="filter-bar" role="group" aria-label="Domain filter">{filter_btns}</div>
    </section>
    <section class="card-grid {grid_cls}" id="filterable-grid">
      {"".join(render_doc_card(d, show_stage=(collection == "garden")) for d in items)}
    </section>
    """

    return render_shell(
        lang=lang,
        title=heading,
        description=desc,
        active_nav=collection,
        alt_url=f"/{other_lang}/{collection}/",
        body_html=body,
        canonical_path=f"/{lang}/{collection}/",
    )


def build_doc_page(doc: Doc, all_docs: List[Doc]) -> str:
    t = UI[doc.lang]
    other_lang = "en" if doc.lang == "ko" else "ko"
    paired = next(
        (d for d in all_docs if d.lang == other_lang and d.collection == doc.collection and d.pair == doc.pair),
        None,
    )
    alt_url = paired.url if paired else f"/{other_lang}/{doc.collection}/"

    by_slug = {d.slug: d for d in all_docs if d.lang == doc.lang}
    backlink_cards = ""
    if doc.backlinks:
        cards = []
        for bs in doc.backlinks:
            bdoc = by_slug.get(bs)
            if not bdoc:
                continue
            cards.append(
                f'<a class="backlink-card" href="{bdoc.url}">'
                f'<span class="backlink-title">{html.escape(bdoc.title)}</span>'
                f'<span class="backlink-summary">{html.escape(bdoc.summary)}</span>'
                f"</a>"
            )
        backlink_cards = f'<div class="backlinks-grid">{"".join(cards)}</div>'
    else:
        backlink_cards = f'<p class="muted">{t["no_backlinks"]}</p>'

    toc_html = ""
    if doc.toc:
        toc_items = "".join(
            f'<li class="toc-l{lvl}"><a href="#{anchor}">{html.escape(label)}</a></li>'
            for lvl, anchor, label in doc.toc
        )
        toc_html = f'<nav class="toc-box" aria-label="{t["toc_title"]}"><div class="toc-title">{t["toc_title"]}</div><ul>{toc_items}</ul></nav>'

    stage_html = stage_badge(doc.stage, doc.lang) if doc.collection == "garden" else ""

    body = f"""
    <article class="article-layout">
      <header class="article-header">
        <div class="article-meta-top">
          {domain_badge(doc.domain, doc.lang)}
          {stage_html}
          <span>{t["published"]} {doc.date}</span>
          <span>·</span>
          <span>{doc.reading_minutes}{t["reading_time"]}</span>
        </div>
        <h1 class="article-title">{html.escape(doc.title)}</h1>
        <p class="article-summary">{html.escape(doc.summary)}</p>
        <div class="tag-row">
          {"".join(f'<span class="tag">#{html.escape(tag)}</span>' for tag in doc.tags)}
        </div>
      </header>

      <div class="article-body-wrap">
        <aside class="article-left-rail">
          {toc_html}
        </aside>
        <div class="prose">
          {doc.html_content}
        </div>
      </div>

      <section class="backlinks-section">
        <h2>{t["backlinks_title"]}</h2>
        {backlink_cards}
      </section>
    </article>
    """

    return render_shell(
        lang=doc.lang,
        title=doc.title,
        description=doc.summary or t["tagline"],
        active_nav=doc.collection,
        alt_url=alt_url,
        body_html=body,
        canonical_path=doc.url,
    )


def build_graph_page(lang: str) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    legend = "".join(
        f'<button type="button" class="graph-legend-item active" data-domain="{k}" style="--dot-color:{v["color"]}">'
        f'<span class="dot"></span>{html.escape(v[lang])}</button>'
        for k, v in DOMAINS.items()
    )
    body = f"""
    <section class="page-header">
      <h1>{t["graph_title"]}</h1>
      <p class="page-lead">{t["graph_desc"]}</p>
      <div class="graph-legend">{legend}</div>
    </section>
    <section class="graph-stage">
      <canvas id="knowledge-graph-canvas"></canvas>
      <div id="graph-tooltip" class="graph-tooltip" hidden></div>
    </section>
    """
    return render_shell(
        lang=lang,
        title=t["graph_title"],
        description=t["graph_desc"],
        active_nav="graph",
        alt_url=f"/{other_lang}/graph/",
        body_html=body,
        canonical_path=f"/{lang}/graph/",
        extra_scripts='<script defer src="/assets/graph.js"></script>',
    )


def build_atlas_page(lang: str) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    is_ko = lang == "ko"

    lab1_title = "공간대수학 로터(Rotor) & 2D/3D 기하 회전" if is_ko else "Geometric Algebra Rotor & Reflection Lab"
    lab1_desc = (
        "두 단위 벡터의 기하곱(Geometric Product)으로 생성되는 로터 R = exp(-B θ/2)가 벡터를 어떻게 회전시키는지 각도를 조절해 확인해 보세요."
        if is_ko
        else "Adjust the angle to observe how a rotor R = exp(-B θ/2), formed by the geometric product of two reflections, rotates a vector in the plane."
    )
    lab2_title = "위상수학: 토러스(Torus) ↔ 구면 변형 & 파동 간섭" if is_ko else "Topology Torus & Quantum Phase Wave Lab"
    lab2_desc = (
        "토러스(종수 g=1)의 회전과 양자 파동함수 중첩의 위상 변화를 실시간으로 조작해 볼 수 있습니다."
        if is_ko
        else "Interact with a rotating genus-1 torus mesh and real-time quantum phase interference."
    )
    tl_title = "과학사 · 철학사 · 역사 교차 연표" if is_ko else "Cross-Disciplinary Timeline: Science, Philosophy & History"

    timeline_events = [
        ("c. 300 BCE", "mathematics", "유클리드 《원론》" if is_ko else "Euclid's Elements", "공리적 기하학의 탄생과 공간에 대한 첫 체계적 사유." if is_ko else "Axiomatic geometry lays the foundation for thinking about space."),
        ("1687", "cosmology", "뉴턴 《프린키피아》" if is_ko else "Newton's Principia", "절대 공간과 절대 시간 위에 세워진 보편 중력 법칙." if is_ko else "Universal gravitation framed on absolute space and time."),
        ("1781", "humanities", "칸트 《순수이성비판》" if is_ko else "Kant's Critique of Pure Reason", "공간과 시간을 외부 실체가 아닌 인간 직관의 선험적 형식으로 재정의." if is_ko else "Space and time reframed as a priori forms of human intuition."),
        ("1844 / 1878", "mathematics", "그라스만 & 클리퍼드 대수" if is_ko else "Grassmann & Clifford Algebra", "외적(wedge)과 내적을 통합한 공간대수학(Geometric Algebra)의 뿌리." if is_ko else "Unifying inner and outer products—the birth of Geometric Algebra."),
        ("1895", "mathematics", "푸앵카레 《Analysis Situs》" if is_ko else "Poincaré's Analysis Situs", "현대 대수적 위상수학의 출발점: 호몰로지와 기본군." if is_ko else "The birth of modern algebraic topology: homology and fundamental groups."),
        ("1915 / 1927", "cosmology", "일반상대성이론 & 솔베이 회의" if is_ko else "General Relativity & Solvay 1927", "휘어진 시공간과 양자역학의 해석 논쟁이 20세기 인식론을 뒤흔듦." if is_ko else "Curved spacetime and quantum interpretation debates reshape epistemology."),
        ("1941", "humanities", "보르헤스 《끝없이 두 갈래로 갈라지는 길들의 정원》" if is_ko else "Borges' The Garden of Forking Paths", "분기하는 시간과 다세계적 서사 구조를 문학으로 선취." if is_ko else "Literature anticipates branching time and multiverse narratives."),
    ]

    tl_html = "".join(
        f"""
        <div class="timeline-item" data-domain="{dom}">
          <div class="timeline-year">{year}</div>
          <div class="timeline-card">
            {domain_badge(dom, lang)}
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(desc)}</p>
          </div>
        </div>
        """
        for year, dom, title, desc in timeline_events
    )

    body = f"""
    <section class="page-header">
      <h1>{t["atlas_title"]}</h1>
      <p class="page-lead">{t["atlas_desc"]}</p>
    </section>

    <section class="lab-grid">
      <div class="lab-card">
        <div class="lab-head">
          {domain_badge("mathematics", lang)}
          <h2>{lab1_title}</h2>
          <p>{lab1_desc}</p>
        </div>
        <canvas id="rotor-canvas" width="520" height="320"></canvas>
        <div class="lab-controls">
          <label>θ = <span id="rotor-angle-val">45°</span>
            <input type="range" id="rotor-angle" min="0" max="360" value="45" />
          </label>
          <span class="mono-readout" id="rotor-formula">R = cos(22.5°) − e₁₂ sin(22.5°)</span>
        </div>
      </div>

      <div class="lab-card">
        <div class="lab-head">
          {domain_badge("cosmology", lang)}
          <h2>{lab2_title}</h2>
          <p>{lab2_desc}</p>
        </div>
        <canvas id="torus-canvas" width="520" height="320"></canvas>
        <div class="lab-controls">
          <label>{"위상 속도" if is_ko else "Phase Speed"}
            <input type="range" id="torus-speed" min="0" max="30" value="10" />
          </label>
          <label>{"튜브 비율 r/R" if is_ko else "Tube Ratio r/R"}
            <input type="range" id="torus-ratio" min="15" max="65" value="38" />
          </label>
        </div>
      </div>
    </section>

    <section class="timeline-section">
      <h2>{tl_title}</h2>
      <div class="timeline-list">
        {tl_html}
      </div>
    </section>
    """

    return render_shell(
        lang=lang,
        title=t["atlas_title"],
        description=t["atlas_desc"],
        active_nav="atlas",
        alt_url=f"/{other_lang}/atlas/",
        body_html=body,
        canonical_path=f"/{lang}/atlas/",
        extra_scripts='<script defer src="/assets/atlas-lab.js"></script>',
    )


def build_about_page(lang: str) -> str:
    t = UI[lang]
    other_lang = "en" if lang == "ko" else "ko"
    if lang == "ko":
        content = """
        <p class="lead"><strong>aragayo.com</strong>은 우주론, 양자역학, 위상수학, 공간대수학 같은 수리·물리학의 언어와 문학, 철학, 역사라는 인문학의 언어를 하나의 서재 안에서 교차시키는 개인 브랜드 사이트입니다.</p>
        <h2>왜 이 서재를 만들었는가</h2>
        <p>우리는 흔히 수식은 차갑고 정확하며, 문학과 철학은 모호하고 따뜻하다고 나눕니다. 하지만 시공간의 곡률을 묻는 우주론, 형태가 변해도 남는 불변량을 찾는 위상수학, 그리고 시간과 기억을 서사로 직조하는 문학은 모두 같은 질문에서 출발합니다. <em>“세계는 어떤 구조로 이루어져 있으며, 우리는 그것을 어떻게 이해할 수 있는가?”</em></p>
        <h2>이 사이트의 읽는 법</h2>
        <ul>
          <li><strong>에세이(Essays)</strong>: 호흡이 긴 융합 사유와 해설을 담습니다. 데스크톱에서는 본문 오른쪽 여백의 사이드노트를 함께 읽을 수 있습니다.</li>
          <li><strong>지식 가든(Garden)</strong>: 완결된 글이 아니라 계속 자라나는 개념 노트입니다. 글 안의 밑줄 친 링크에 마우스를 올리면 개념 미리보기가 열립니다.</li>
          <li><strong>지식 그래프(Graph) &amp; 아틀라스(Atlas)</strong>: 글과 개념들이 어떻게 얽혀 있는지 시각적으로 탐색하고, 수리·물리 모델을 직접 조작해 볼 수 있습니다.</li>
        </ul>
        <h2>집필과 발행</h2>
        <p>모든 원고는 <strong>Obsidian</strong>에서 Markdown으로 집필되며, Git 저장소에 푸시되는 즉시 정적 웹사이트로 자동 빌드되어 발행됩니다.</p>
        """
    else:
        content = """
        <p class="lead"><strong>aragayo.com</strong> is a personal knowledge brand bridging the formal languages of cosmology, quantum mechanics, topology, and geometric algebra with the human inquiry of literature, philosophy, and history.</p>
        <h2>Why This Library Exists</h2>
        <p>Equations and stories are often placed on opposite shelves. Yet cosmology questioning the geometry of spacetime, topology searching for invariants under continuous deformation, and literature weaving memory and time all spring from one shared question: <em>What is the structure of reality, and how do we come to know it?</em></p>
        <h2>How to Explore</h2>
        <ul>
          <li><strong>Essays</strong>: Long-form interdisciplinary writings with Tufte-style margin sidenotes on desktop.</li>
          <li><strong>Digital Garden</strong>: Living concept notes that evolve from Seed to Evergreen. Hover over linked concepts for instant previews.</li>
          <li><strong>Knowledge Graph &amp; Atlas</strong>: Visually navigate connections between disciplines and experiment with interactive mathematical labs.</li>
        </ul>
        <h2>Workflow</h2>
        <p>Every essay and note is authored in <strong>Obsidian</strong> as plain Markdown and automatically compiled and published via Git.</p>
        """

    body = f"""
    <article class="article-layout">
      <header class="article-header">
        <div class="article-meta-top">{domain_badge("synthesis", lang)}<span>aragayo.com</span></div>
        <h1 class="article-title">{t["about_title"]}</h1>
      </header>
      <div class="article-body-wrap">
        <aside class="article-left-rail"></aside>
        <div class="prose">{content}</div>
      </div>
    </article>
    """
    return render_shell(
        lang=lang,
        title=t["about_title"],
        description=t["tagline"],
        active_nav="about",
        alt_url=f"/{other_lang}/about/",
        body_html=body,
        canonical_path=f"/{lang}/about/",
    )


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_rss(lang: str, docs: List[Doc]) -> str:
    t = UI[lang]
    items = sorted([d for d in docs if d.lang == lang], key=lambda x: x.date, reverse=True)[:20]
    rss_items = []
    for d in items:
        rss_items.append(
            f"""    <item>
      <title>{html.escape(d.title)}</title>
      <link>{SITE_URL}{d.url}</link>
      <guid>{SITE_URL}{d.url}</guid>
      <pubDate>{d.date}</pubDate>
      <description>{html.escape(d.summary)}</description>
    </item>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{html.escape(t["site_title"])}</title>
    <link>{SITE_URL}/{lang}/</link>
    <description>{html.escape(t["tagline"])}</description>
    <language>{lang}</language>
{chr(10).join(rss_items)}
  </channel>
</rss>
"""


def build_site() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static assets
    assets_dist = DIST_DIR / "assets"
    assets_dist.mkdir(parents=True, exist_ok=True)
    for folder in (SRC_DIR / "styles", SRC_DIR / "scripts"):
        if folder.exists():
            for f in folder.iterdir():
                if f.is_file():
                    shutil.copy2(f, assets_dist / f.name)

    docs = load_vault()
    sitemap_urls: List[str] = [f"{SITE_URL}/"]

    for lang in ("ko", "en"):
        # Home
        home_html = build_home(lang, docs)
        write_text(DIST_DIR / lang / "index.html", home_html)
        sitemap_urls.append(f"{SITE_URL}/{lang}/")
        if lang == "ko":
            # Root serves Korean home directly (no redirect flicker)
            write_text(DIST_DIR / "index.html", home_html)

        # Collections
        for col in ("essays", "garden"):
            write_text(DIST_DIR / lang / col / "index.html", build_collection_page(lang, col, docs))
            sitemap_urls.append(f"{SITE_URL}/{lang}/{col}/")

        # Graph, Atlas, About
        write_text(DIST_DIR / lang / "graph" / "index.html", build_graph_page(lang))
        write_text(DIST_DIR / lang / "atlas" / "index.html", build_atlas_page(lang))
        write_text(DIST_DIR / lang / "about" / "index.html", build_about_page(lang))
        sitemap_urls.extend([
            f"{SITE_URL}/{lang}/graph/",
            f"{SITE_URL}/{lang}/atlas/",
            f"{SITE_URL}/{lang}/about/",
        ])

        # Individual docs
        lang_docs = [d for d in docs if d.lang == lang]
        for d in lang_docs:
            write_text(DIST_DIR / lang / d.collection / d.slug / "index.html", build_doc_page(d, docs))
            sitemap_urls.append(f"{SITE_URL}{d.url}")

        # Graph JSON
        nodes = [
            {
                "id": d.slug,
                "title": d.title,
                "url": d.url,
                "domain": d.domain,
                "domainLabel": DOMAINS[d.domain][lang],
                "color": DOMAINS[d.domain]["color"],
                "collection": d.collection,
                "summary": d.summary,
                "degree": len(d.outgoing_links) + len(d.backlinks),
            }
            for d in lang_docs
        ]
        slug_set = {d.slug for d in lang_docs}
        edges = []
        for d in lang_docs:
            for tgt in d.outgoing_links:
                if tgt in slug_set and tgt != d.slug:
                    edges.append({"source": d.slug, "target": tgt})
        write_text(
            DIST_DIR / "data" / f"graph-{lang}.json",
            json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False, indent=2),
        )

        # Search index JSON
        search_entries = [
            {
                "title": d.title,
                "summary": d.summary,
                "url": d.url,
                "domain": DOMAINS[d.domain][lang],
                "collection": d.collection,
                "tags": d.tags,
                "body": re.sub(r"\s+", " ", re.sub(r"[#*`\[\]$]", " ", d.body_md))[:600],
            }
            for d in lang_docs
        ]
        write_text(
            DIST_DIR / "data" / f"search-{lang}.json",
            json.dumps(search_entries, ensure_ascii=False),
        )

        # Hover preview JSON
        previews = {
            d.slug: {
                "title": d.title,
                "summary": d.summary,
                "domain": DOMAINS[d.domain][lang],
                "color": DOMAINS[d.domain]["color"],
                "url": d.url,
            }
            for d in lang_docs
        }
        write_text(
            DIST_DIR / "data" / f"previews-{lang}.json",
            json.dumps(previews, ensure_ascii=False),
        )

        # RSS
        write_text(DIST_DIR / f"rss-{lang}.xml", build_rss(lang, docs))

    # Sitemap
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{u}</loc></url>" for u in sitemap_urls)
        + "\n</urlset>\n"
    )
    write_text(DIST_DIR / "sitemap.xml", sitemap)
    print(f"Built aragayo.com -> {DIST_DIR} ({len(docs)} documents across KO/EN)")


def serve_dist(port: int) -> None:
    os.chdir(DIST_DIR)
    handler = http.server.SimpleHTTPRequestHandler
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving aragayo.com preview at http://127.0.0.1:{port}/")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build aragayo.com static site")
    parser.add_argument("--serve", action="store_true", help="Serve dist/ locally after building")
    parser.add_argument("--port", type=int, default=4321, help="Local preview port")
    args = parser.parse_args()
    build_site()
    if args.serve:
        serve_dist(args.port)
