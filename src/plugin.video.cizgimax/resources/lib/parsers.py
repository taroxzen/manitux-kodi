# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import base64
import html as html_lib
import json
import re

try:
    from urllib.parse import urljoin
except ImportError:
    from urlparse import urljoin


def clean_text(value):
    if not value:
        return ""
    text = re.sub(r"<[^>]+>", " ", value)
    text = html_lib.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def abs_url(base_url, path):
    if not path:
        return ""
    path = html_lib.unescape(path).strip()
    if path.startswith("//"):
        return "https:" + path
    return urljoin(base_url.rstrip("/") + "/", path)


def parse_listing(html_text, base_url):
    items = []
    seen = set()
    # Split by <div class="film-item"
    parts = re.split(r'<div\s+class="film-item"', html_text)
    for chunk in parts[1:]:
        # Keep only up to the next major section or reasonable boundary
        block = chunk[:4500]
        href_match = re.search(r'<a[^>]+href="([^"]+)"[^>]*class="poster"', block, re.I)
        if not href_match:
            href_match = re.search(r'<a[^>]+class="poster"[^>]*href="([^"]+)"', block, re.I)
        if not href_match:
            href_match = re.search(r'<a[^>]+href="([^"]+)"[^>]*class="film-name"', block, re.I)
        if not href_match:
            continue

        item_url = abs_url(base_url, href_match.group(1))
        if not item_url or item_url in seen:
            continue
        seen.add(item_url)

        title = ""
        name_attr = re.search(r'data-anime-name="([^"]+)"', block, re.I)
        if name_attr:
            title = clean_text(name_attr.group(1))
        if not title:
            name_link = re.search(r'class="film-name"[^>]*>([\s\S]*?)</a>', block, re.I)
            if name_link:
                title = clean_text(name_link.group(1))
        if not title:
            continue

        img_match = re.search(r'<img[^>]+(?:data-src|src)="([^"]+)"', block, re.I)
        image = abs_url(base_url, img_match.group(1)) if img_match else ""

        desc_match = re.search(r'<p[^>]+class="phc-desc"[^>]*>([\s\S]*?)</p>', block, re.I)
        plot = clean_text(desc_match.group(1)) if desc_match else ""

        rating_match = re.search(r'<span>\s*Puan:\s*</span>\s*([^<]+)', block, re.I)
        rating = clean_text(rating_match.group(1)).replace(",", ".") if rating_match else ""

        year_match = re.search(r'<span>\s*Yayın Yılı:\s*</span>\s*(\d{4})', block, re.I)
        year = year_match.group(1) if year_match else ""

        items.append({
            "title": title,
            "url": item_url,
            "image": image,
            "plot": plot,
            "year": year,
            "rating": rating,
        })
    return items


def parse_detail(html_text, page_url, base_url):
    title = ""
    h1_match = re.search(r"<h1[^>]*>([\s\S]*?)</h1>", html_text, re.I)
    if h1_match:
        title = clean_text(h1_match.group(1))
    if not title:
        topbar_match = re.search(r'class="ep-topbar-title"[^>]*>([\s\S]*?)</a>', html_text, re.I)
        if topbar_match:
            title = clean_text(topbar_match.group(1))
    if not title:
        og_title = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', html_text, re.I)
        if og_title:
            title = clean_text(og_title.group(1))

    image = ""
    og_img = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', html_text, re.I)
    if og_img:
        image = abs_url(base_url, og_img.group(1))
    if not image:
        poster_attr = re.search(r'data-wp-poster="([^"]+)"', html_text, re.I)
        if poster_attr:
            image = abs_url(base_url, poster_attr.group(1))

    backdrop = image
    bg_match = re.search(
        r'class="cz-poster-gate"[^>]*style="[^"]*url\([\'"]?([^\'")]+)[\'"]?\)',
        html_text,
        re.I,
    )
    if bg_match:
        backdrop = abs_url(base_url, bg_match.group(1))

    plot = ""
    desc_match = re.search(r'<div[^>]+class="anime-desc[^"]*"[^>]*>[\s\S]*?<p[^>]*>([\s\S]*?)</p>', html_text, re.I)
    if desc_match:
        plot = clean_text(desc_match.group(1))
    if not plot:
        meta_desc = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]+)"', html_text, re.I)
        if meta_desc:
            plot = clean_text(meta_desc.group(1))

    year = ""
    year_match = re.search(r'<span>\s*Yayın Yılı:\s*</span>\s*<strong>\s*(\d{4})\s*</strong>', html_text, re.I)
    if year_match:
        year = year_match.group(1)

    rating = ""
    rating_match = re.search(r'class="ep-score-value"[^>]*>([^<]+)<', html_text, re.I)
    if rating_match:
        val = clean_text(rating_match.group(1)).replace(",", ".")
        if val and val not in ("0", "0.0"):
            rating = val

    tags = []
    genres_block = re.search(r'class="meta-genres"[^>]*>([\s\S]*?)</li>', html_text, re.I)
    if genres_block:
        for genre in re.findall(r"<a[^>]*>([^<]+)</a>", genres_block.group(1), re.I):
            cleaned = clean_text(genre)
            if cleaned and cleaned not in tags:
                tags.append(cleaned)

    sources = parse_episode_sources(html_text, page_url, base_url)
    episodes = [] if sources else parse_episodes(html_text, base_url, image)

    return {
        "title": title,
        "url": page_url,
        "image": image,
        "backdrop": backdrop,
        "plot": plot,
        "year": year,
        "country": "",
        "duration": "",
        "rating": rating,
        "tags": ", ".join(tags),
        "actors": "",
        "episodes": episodes,
        "sources": sources,
    }


def parse_episodes(html_text, base_url, default_image=""):
    episodes = []
    seen = set()
    tag_pattern = re.compile(
        r'<a\b([^>]*\bclass="[^"]*\bep-num-btn\b[^"]*"[^>]*)>([\s\S]*?)</a>',
        re.I,
    )
    for match in tag_pattern.finditer(html_text):
        attrs = match.group(1)
        inner = match.group(2)

        href_match = re.search(r'\bhref="([^"]+)"', attrs, re.I)
        if not href_match:
            continue
        href = href_match.group(1).strip()
        if not href or href.startswith("#") or href.lower().startswith("javascript:"):
            continue

        ep_url = abs_url(base_url, href)
        if not ep_url or ep_url in seen:
            continue
        seen.add(ep_url)

        title_match = re.search(r'\btitle="([^"]*)"', attrs, re.I)
        ep_title = clean_text(title_match.group(1)) if title_match else ""
        if not ep_title:
            num_match = re.search(r'class="ep-num-label"[^>]*>([^<]+)<', inner, re.I)
            ep_title = "Bölüm %s" % clean_text(num_match.group(1)) if num_match else "Bölüm"

        episodes.append({
            "title": ep_title,
            "url": ep_url,
            "image": default_image,
        })
    return episodes


def parse_episode_sources(html_text, page_url, base_url):
    sources = []
    match = re.search(r'var\s+servers\s*=\s*JSON\.parse\(atob\("([^"]+)"\)\)', html_text)
    if not match:
        return sources

    try:
        raw_bytes = base64.b64decode(match.group(1))
        server_list = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        return sources

    if not isinstance(server_list, list):
        return sources

    lang_names = {
        "dub": "Türkçe Dublaj",
        "sub": "Türkçe Altyazı",
    }

    for idx, srv in enumerate(server_list, 1):
        if not isinstance(srv, dict):
            continue
        srv_type = (srv.get("type") or "").strip().lower()
        raw_label = clean_text(srv.get("label") or "") or ("Kaynak %d" % idx)
        lang_code = (srv.get("lang") or "").strip().lower()
        lang_label = lang_names.get(lang_code, "")
        label = "%s (%s)" % (raw_label, lang_label) if lang_label and lang_label.lower() not in raw_label.lower() else raw_label

        target = ""
        if srv_type == "dzen" and srv.get("resolveUrl"):
            target = "np:" + abs_url(base_url, srv["resolveUrl"])
        elif srv_type == "mrc" and (srv.get("metaUrl") or srv.get("streamUrl")):
            meta_u = abs_url(base_url, srv.get("metaUrl") or "")
            stream_u = abs_url(base_url, srv.get("streamUrl") or "")
            target = "mrc:" + (meta_u or stream_u)
        elif srv_type == "media" and srv.get("streamUrl"):
            target = "media:" + abs_url(base_url, srv["streamUrl"])
        elif srv.get("src"):
            target = abs_url(base_url, srv["src"])
        elif srv.get("resolveUrl"):
            target = "np:" + abs_url(base_url, srv["resolveUrl"])
        elif srv.get("streamUrl"):
            target = "media:" + abs_url(base_url, srv["streamUrl"])
        elif srv.get("youtubeId"):
            sources.append({
                "label": label,
                "url": "https://www.youtube.com/watch?v=" + srv["youtubeId"],
                "referer": page_url,
                "is_trailer": True,
            })
            continue

        if target:
            sources.append({
                "label": label,
                "url": target,
                "referer": page_url,
                "is_trailer": False,
            })

    return sources
