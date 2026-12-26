# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import base64
import codecs
import html as html_module
import json
import re
from urllib.parse import urljoin, urlparse


GATE_TITLE_MARKERS = (
    "just a moment",
    "attention required",
    "access denied",
    "ddos-guard",
    "verify you are human",
)

GATE_BODY_MARKERS = (
    'id="challenge-form"',
    "cf-browser-verification",
    "cf-error-details",
)

FALLBACK_GENRES = (
    ("Aile Filmleri", "/filmizle/aile-filmleri"),
    ("Aksiyon Filmleri", "/filmizle/aksiyon-filmleri"),
    ("Animasyon Filmleri", "/filmizle/animasyon-filmleri-izle"),
    ("Belgeseller", "/filmizle/belgesel-filmleri"),
    ("Bilim Kurgu Filmleri", "/filmizle/bilim-kurgu-filmleri"),
    ("Dram Filmleri", "/filmizle/dram-filmler-izle"),
    ("Fantastik Filmleri", "/filmizle/fantastik-filmler"),
    ("Gerilim Filmleri", "/filmizle/gerilim-filmleri"),
    ("Gizem Filmleri", "/filmizle/gizem-filmleri"),
    ("Komedi Filmleri", "/filmizle/komedi-filmleri"),
    ("Korku Filmleri", "/filmizle/korku-filmleri"),
    ("Macera Filmleri", "/filmizle/macera-filmleri-izle-1"),
    ("Polisiye Filmleri", "/filmizle/polisiye-filmleri"),
    ("Romantik Filmler", "/filmizle/romantik-filmler"),
    ("Savaş Filmleri", "/filmizle/savas-filmleri"),
    ("Suç Filmleri", "/filmizle/suc-filmleri"),
    ("Tarih Filmleri", "/filmizle/tarih-filmleri"),
    ("Yerli Filmler", "/filmizle/yerli-filmler"),
)


def fix_url(url, base_url):
    value = (url or "").strip()
    if not value:
        return ""
    if value.startswith("data:"):
        return ""
    if value.startswith("//"):
        return "https:" + value
    if value.startswith(("http://", "https://")):
        return value
    return urljoin(base_url.rstrip("/") + "/", value)


def clean_text(value):
    if not value:
        return ""
    text = re.sub(r"<[^>]+>", " ", str(value))
    text = html_module.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def is_gated_html(html_text):
    lower = (html_text or "").lower()
    if not lower:
        return False
    title_match = re.search(r"<title[^>]*>(.*?)</title>", lower, re.S)
    title = title_match.group(1).strip() if title_match else ""
    if any(marker in title for marker in GATE_TITLE_MARKERS):
        return True
    return any(marker in lower for marker in GATE_BODY_MARKERS)


def default_categories(base_url):
    root = base_url.rstrip("/")
    items = [
        ("Yeni Filmler", root + "/yeni-filmler"),
        ("En Çok İzlenenler", root + "/en-cok-izlenen-filmler"),
    ]
    for title, path in FALLBACK_GENRES:
        items.append((title, root + path))
    return items


def parse_categories(html_text, base_url):
    root = base_url.rstrip("/")
    items = [
        ("Yeni Filmler", root + "/yeni-filmler"),
        ("En Çok İzlenenler", root + "/en-cok-izlenen-filmler"),
    ]
    seen_urls = {url.rstrip("/") for _, url in items}

    pattern = re.compile(
        r'<a[^>]+href=["\']([^"\']*?/filmizle/[^"\'#?]+)["\'][^>]*>(.*?)</a>',
        re.I | re.S,
    )
    for href, label_html in pattern.findall(html_text or ""):
        url = fix_url(href, root).rstrip("/")
        title = clean_text(label_html)
        if not url or not title or url in seen_urls:
            continue
        seen_urls.add(url)
        items.append((title, url))

    if len(items) == 2:
        return default_categories(root)
    return items


def page_url(category_url, page_number=1):
    page_num = max(1, int(page_number))
    clean = (category_url or "").strip().rstrip("/")
    if not clean:
        return ""
    if page_num == 1:
        return clean
    parsed = urlparse(clean)
    if not parsed.path or parsed.path == "/":
        return clean + "/yeni-filmler/" + str(page_num)
    return clean + "/" + str(page_num)


def _extract_poster_from_block(block_html, base_url):
    picture_match = re.search(r"<picture[^>]*>(.*?)</picture>", block_html, re.I | re.S)
    scope = picture_match.group(1) if picture_match else block_html

    img_match = re.search(r"<img\b[^>]*>", scope, re.I | re.S)
    if img_match:
        img_tag = img_match.group(0)
        for attr in ("src", "data-src", "data-original", "srcset"):
            m = re.search(r'\b' + attr + r'\s*=\s*["\']([^"\']+)["\']', img_tag, re.I)
            if not m:
                continue
            raw_val = m.group(1).strip()
            if attr == "srcset":
                candidates = [part.strip().split()[0] for part in raw_val.split(",") if part.strip()]
                for cand in candidates:
                    if not cand.startswith("data:") and cand.lower().endswith((".jpg", ".jpeg", ".png")):
                        return fix_url(cand, base_url)
                for cand in candidates:
                    if not cand.startswith("data:"):
                        return fix_url(cand, base_url)
            elif not raw_val.startswith("data:"):
                return fix_url(raw_val, base_url)

    return ""


def parse_page_items(html_text, base_url, default_plot=""):
    items = []
    seen_urls = set()

    card_pattern = re.compile(
        r'<li\b[^>]*class=["\'][^"\']*\bfilm\b[^"\']*["\'][^>]*>(.*?)</li>',
        re.I | re.S,
    )
    for card in card_pattern.findall(html_text or ""):
        link_match = re.search(
            r'<a\b[^>]*class=["\'][^"\']*\btt\b[^"\']*["\'][^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
            card,
            re.I | re.S,
        )
        if not link_match:
            link_match = re.search(r'<a\b[^>]*href=["\']([^"\']+/film/[^"\']+)["\'][^>]*>(.*?)</a>', card, re.I | re.S)
        if not link_match:
            continue

        item_url = fix_url(link_match.group(1), base_url)
        if not item_url or item_url in seen_urls:
            continue
        seen_urls.add(item_url)

        title_match = re.search(r'<span\b[^>]*class=["\'][^"\']*film-title[^"\']*["\'][^>]*>(.*?)</span>', card, re.I | re.S)
        title = clean_text(title_match.group(1)) if title_match else clean_text(link_match.group(2))
        title = re.sub(r"\s+izle\s*$", "", title, flags=re.I).strip()

        sub_title_match = re.search(r'<span\b[^>]*class=["\'][^"\']*\bkt\b[^"\']*["\'][^>]*>(.*?)</span>', card, re.I | re.S)
        sub_title = clean_text(sub_title_match.group(1)) if sub_title_match else ""
        if sub_title and sub_title.lower() not in title.lower():
            title = "{} ({})".format(title, sub_title)

        image = _extract_poster_from_block(card, base_url)

        year_match = re.search(r'<span\b[^>]*class=["\'][^"\']*film-yil[^"\']*["\'][^>]*>(.*?)</span>', card, re.I | re.S)
        year = clean_text(year_match.group(1)) if year_match else ""

        rating_match = re.search(r'<span\b[^>]*class=["\'][^"\']*imdb[^"\']*["\'][^>]*>(.*?)</span>', card, re.I | re.S)
        rating = clean_text(rating_match.group(1)) if rating_match else ""
        rating = re.sub(r"(?i)imdb[:\s]*", "", rating).strip()

        meta_parts = []
        for cls in ("trz", "uhd", "hd", "ktt"):
            m = re.search(r'<span\b[^>]*class=["\'][^"\']*\b' + cls + r'\b[^"\']*["\'][^>]*>(.*?)</span>', card, re.I | re.S)
            if m:
                val = clean_text(m.group(1))
                if val and val not in meta_parts:
                    meta_parts.append(val)
        plot = " • ".join(meta_parts) if meta_parts else default_plot

        items.append({
            "title": title,
            "url": item_url,
            "image": image,
            "plot": plot,
            "year": year,
            "rating": rating,
        })

    return items


def _decode_base64_bytes(value):
    raw = (value or "").strip()
    if not raw:
        return b""
    pad = (-len(raw)) % 4
    if pad:
        raw += "=" * pad
    return base64.b64decode(raw)


def _decode_base64_text(value):
    try:
        return _decode_base64_bytes(value).decode("utf-8", "replace")
    except Exception:
        return ""


def decode_scx_url(encoded):
    if not encoded or not isinstance(encoded, str):
        return ""
    try:
        rot = codecs.decode(encoded.strip(), "rot_13")
        return _decode_base64_text(rot).strip()
    except Exception:
        return ""


def decode_rapidvid_k9l(encoded):
    """Decode rapidvid window._p8 or av(...) payload:
    reverse -> base64 -> subtract (ord("K9L"[i % 3]) % 5 + 1) -> base64.
    """
    if not encoded or not isinstance(encoded, str):
        return ""
    try:
        reversed_str = encoded.strip()[::-1]
        stage1 = _decode_base64_bytes(reversed_str).decode("latin1")
        key = "K9L"
        shifted = []
        for idx, ch in enumerate(stage1):
            offset = (ord(key[idx % 3]) % 5) + 1
            shifted.append(chr((ord(ch) - offset) % 256))
        stage2 = "".join(shifted)
        return _decode_base64_bytes(stage2).decode("utf-8", "replace")
    except Exception:
        return ""


def _parse_json_ld_movie(html_text):
    for raw in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html_text or "", re.I | re.S):
        try:
            data = json.loads(raw.strip())
        except Exception:
            continue
        candidates = data if isinstance(data, list) else [data]
        for obj in candidates:
            if not isinstance(obj, dict):
                continue
            if obj.get("@type") == "Movie":
                return obj
            graph = obj.get("@graph")
            if isinstance(graph, list):
                for node in graph:
                    if isinstance(node, dict) and node.get("@type") == "Movie":
                        return node
    return {}


def _parse_film_info_fields(html_text):
    fields = {}
    info_match = re.search(r'<div\b[^>]*class=["\'][^"\']*film-info[^"\']*["\'][^>]*>(.*?)</div>\s*(?:<div|</section|</article)', html_text or "", re.I | re.S)
    block = info_match.group(1) if info_match else (html_text or "")

    for dt_raw, dd_raw in re.findall(
        r'<span\b[^>]*class=["\']dt["\'][^>]*>(.*?)</span>\s*<div\b[^>]*class=["\']dd["\'][^>]*>(.*?)</div>',
        block,
        re.I | re.S,
    ):
        key = clean_text(dt_raw).lower()
        fields[key] = dd_raw
    return fields


def parse_scx_sources(html_text, base_url):
    match = re.search(r'\bscx\s*=\s*(\{.*?\})\s*;', html_text or "", re.S)
    if not match:
        return []
    try:
        scx_data = json.loads(match.group(1))
    except Exception:
        return []
    if not isinstance(scx_data, dict):
        return []

    ordered_groups = sorted(
        scx_data.items(),
        key=lambda kv: kv[1].get("order", 999) if isinstance(kv[1], dict) else 999,
    )

    audio_labels = {
        "t": "Türkçe",
        "d": "Dublaj",
        "a": "Altyazı",
        "p": "Part",
    }

    source_pages = []
    seen = set()

    for group_key, group_val in ordered_groups:
        if not isinstance(group_val, dict):
            continue
        group_title = _decode_base64_text(group_val.get("tt", "")) or group_key.title()
        sx = group_val.get("sx")
        if not isinstance(sx, dict):
            continue

        for sx_key, sx_val in sx.items():
            entries = []
            if isinstance(sx_val, list):
                for idx, enc in enumerate(sx_val, 1):
                    entries.append((str(idx) if len(sx_val) > 1 else "", enc))
            elif isinstance(sx_val, dict):
                for sub_k, enc in sx_val.items():
                    entries.append((str(sub_k), enc))
            elif isinstance(sx_val, str):
                entries.append(("", sx_val))

            for suffix, enc in entries:
                decoded_url = decode_scx_url(enc)
                if not decoded_url:
                    continue
                if decoded_url.startswith("//"):
                    decoded_url = "https:" + decoded_url
                elif not decoded_url.startswith(("http://", "https://")):
                    if decoded_url.startswith("/"):
                        decoded_url = fix_url(decoded_url, base_url)
                    else:
                        continue

                if decoded_url in seen:
                    continue
                seen.add(decoded_url)

                sub_label = audio_labels.get(sx_key.lower(), sx_key.upper())
                label = group_title
                if sub_label and sub_label.lower() != group_title.lower():
                    label = "{} - {}".format(group_title, sub_label)
                if suffix:
                    label = "{} {}".format(label, suffix)

                source_pages.append({
                    "label": label,
                    "url": decoded_url,
                })

    return source_pages


def parse_media_info(html_text, page_url_str, base_url):
    ld_movie = _parse_json_ld_movie(html_text)
    info_fields = _parse_film_info_fields(html_text)

    h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", html_text or "", re.I | re.S)
    title = clean_text(h1_match.group(1)) if h1_match else clean_text(ld_movie.get("name", ""))

    plot_match = re.search(r'<div\b[^>]*class=["\'][^"\']*ozet-ic[^"\']*["\'][^>]*>(.*?)</div>', html_text or "", re.I | re.S)
    plot = clean_text(plot_match.group(1)) if plot_match else clean_text(ld_movie.get("description", ""))

    image = ""
    ld_image = ld_movie.get("image")
    if isinstance(ld_image, list) and ld_image:
        ld_image = ld_image[0]
    if isinstance(ld_image, dict):
        ld_image = ld_image.get("url", "")
    if isinstance(ld_image, str) and not ld_image.startswith("data:"):
        image = fix_url(ld_image, base_url)
    if not image:
        poster_block = re.search(r'<div\b[^>]*class=["\'][^"\']*film-afis[^"\']*["\'][^>]*>.*?</div>', html_text or "", re.I | re.S)
        if poster_block:
            image = _extract_poster_from_block(poster_block.group(0), base_url)
    if not image:
        image = _extract_poster_from_block(html_text or "", base_url)

    rating = ""
    imdb_match = re.search(r'class=["\'][^"\']*imdb-ic[^"\']*["\'][^>]*>.*?<span[^>]*>(.*?)</span>', html_text or "", re.I | re.S)
    if imdb_match:
        rating = clean_text(imdb_match.group(1))
    if not rating:
        agg = ld_movie.get("aggregateRating")
        if isinstance(agg, dict) and agg.get("ratingValue"):
            rating = str(agg.get("ratingValue"))

    year = ""
    country = ""
    yapim_html = info_fields.get("yapım") or info_fields.get("yapim") or ""
    if yapim_html:
        y_match = re.search(r"\b(19\d{2}|20\d{2})\b", clean_text(yapim_html))
        if y_match:
            year = y_match.group(1)
        country_text = re.sub(r"<a[^>]*>.*?</a>", "", yapim_html, flags=re.I | re.S)
        country = clean_text(country_text)
    if not year and ld_movie.get("dateCreated"):
        y_match = re.search(r"\b(19\d{2}|20\d{2})\b", str(ld_movie.get("dateCreated")))
        if y_match:
            year = y_match.group(1)

    duration = ""
    sure_html = info_fields.get("süre") or info_fields.get("sure") or ""
    if sure_html:
        duration = clean_text(sure_html)

    tags = ""
    tur_html = info_fields.get("tür") or info_fields.get("tur") or ""
    if tur_html:
        tag_items = [clean_text(t) for t in re.findall(r"<a[^>]*>(.*?)</a>", tur_html, re.I | re.S)]
        tags = ", ".join([t for t in tag_items if t])

    actors = ""
    oyuncu_html = info_fields.get("oyuncular") or ""
    if oyuncu_html:
        actor_items = [clean_text(a) for a in re.findall(r"<a[^>]*>(.*?)</a>", oyuncu_html, re.I | re.S)]
        actors = ", ".join([a for a in actor_items if a])

    sources = []
    yt_match = re.search(r'(?:https?:)?//(?:www\.)?youtube\.com/embed/([A-Za-z0-9_-]{6,})', html_text or "", re.I)
    if yt_match:
        sources.append({
            "label": "Fragman (YouTube)",
            "url": "https://www.youtube.com/watch?v=" + yt_match.group(1),
            "referer": page_url_str,
            "subtitle": "",
            "is_trailer": True,
            "is_hls": False,
        })

    source_pages = parse_scx_sources(html_text, base_url)

    return {
        "title": title,
        "url": page_url_str,
        "image": image,
        "backdrop": image,
        "fanart": image,
        "plot": plot,
        "year": year,
        "country": country,
        "duration": duration,
        "rating": rating,
        "tags": tags,
        "actors": actors,
        "episodes": [],
        "sources": sources,
        "source_pages": source_pages,
    }


def _pick_subtitle(tracks):
    if not isinstance(tracks, list):
        return ""
    first_url = ""
    for track in tracks:
        if not isinstance(track, dict):
            continue
        file_url = (track.get("file") or "").strip()
        if not file_url or not file_url.startswith(("http://", "https://")):
            continue
        if not first_url:
            first_url = file_url
        label = (track.get("label") or "").lower()
        if "türk" in label or "turk" in label or label.strip() == "tr":
            return file_url
    return first_url


def parse_rapidvid_page(html_text, embed_url, label="Atom"):
    if not html_text or is_gated_html(html_text):
        return []

    parsed_embed = urlparse(embed_url)
    origin_referer = "{}://{}/".format(parsed_embed.scheme or "https", parsed_embed.netloc) if parsed_embed.netloc else embed_url

    resolved = []
    seen_urls = set()

    def add_stream(stream_url, stream_label, subtitle="", is_hls=True):
        url = (stream_url or "").strip()
        if not url or not url.startswith(("http://", "https://")) or url in seen_urls:
            return
        seen_urls.add(url)
        resolved.append({
            "label": stream_label,
            "url": url,
            "referer": origin_referer,
            "subtitle": subtitle,
            "is_trailer": False,
            "is_hls": is_hls,
        })

    # 1. Newer rapidvid (/vx/...) format: window._p8 = '<K9L encoded JSON>'
    p8_match = re.search(r"window\._p8\s*=\s*['\"]([^'\"]+)['\"]", html_text)
    if p8_match:
        decoded_p8 = decode_rapidvid_k9l(p8_match.group(1))
        if decoded_p8:
            try:
                p8_data = json.loads(decoded_p8)
            except Exception:
                p8_data = None

            if isinstance(p8_data, dict):
                subtitle = _pick_subtitle(p8_data.get("ct"))
                cm_url = p8_data.get("cm")
                if isinstance(cm_url, str) and cm_url.startswith(("http://", "https://")):
                    add_stream(cm_url, label, subtitle=subtitle, is_hls=True)

                tm_url = p8_data.get("tm")
                if isinstance(tm_url, str) and tm_url.startswith(("http://", "https://")):
                    add_stream(tm_url, "{} (Yedek)".format(label), subtitle=subtitle, is_hls=True)

                for extra in p8_data.get("cs") or []:
                    if isinstance(extra, dict) and extra.get("file"):
                        extra_label = extra.get("label") or label
                        add_stream(extra.get("file"), "{} ({})".format(label, extra_label), subtitle=subtitle, is_hls=True)
            elif decoded_p8.startswith(("http://", "https://")):
                add_stream(decoded_p8, label, is_hls=True)

    # 2. Classic rapidvid (/vod/...) format: "file": av('<K9L encoded URL>')
    if not resolved:
        tracks = []
        tracks_match = re.search(r"jwSetup\.tracks\s*=\s*(\[.*?\])\s*;", html_text, re.S)
        if tracks_match:
            try:
                tracks = json.loads(tracks_match.group(1))
            except Exception:
                tracks = []
        subtitle = _pick_subtitle(tracks)

        for idx, enc in enumerate(re.findall(r"av\(\s*['\"]([^'\"]+)['\"]\s*\)", html_text), 1):
            decoded_url = decode_rapidvid_k9l(enc)
            if decoded_url.startswith(("http://", "https://")):
                stream_label = label if idx == 1 else "{} ({})".format(label, idx)
                add_stream(decoded_url, stream_label, subtitle=subtitle, is_hls=True)

    # 3. Direct m3u8 / mp4 fallback inside player config
    if not resolved:
        for match in re.findall(r'["\'](https?://[^"\']+\.(?:m3u8|mp4)(?:\?[^"\']*)?)["\']', html_text, re.I):
            add_stream(match, label, is_hls=".m3u8" in match.lower())

    return resolved
