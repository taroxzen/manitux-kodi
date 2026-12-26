from __future__ import absolute_import, unicode_literals

import base64
import html
import json
import re
try:
    from urllib.parse import quote, urljoin, urlparse
except ImportError:
    from urllib import quote
    from urlparse import urljoin, urlparse

import manituxhttp

DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
)


class ExtractorResult(object):
    def __init__(self, url, subtitles=None, headers=None, is_hls=False, host=""):
        self.url = url or ""
        self.subtitles = list(subtitles or [])
        self.headers = dict(headers or {})
        self.is_hls = bool(is_hls or (".m3u8" in self.url.lower()))
        self.host = host or ""

    def kodi_url(self):
        if not self.url:
            return ""
        if "|" in self.url or not self.headers:
            return self.url
        parts = []
        for k, v in self.headers.items():
            if v:
                parts.append("{}={}".format(k, quote(str(v), safe="")))
        return self.url + ("|" + "&".join(parts) if parts else "")


def _is_gated(text):
    low = (text or "").lower()
    return any(
        marker in low
        for marker in (
            "just a moment...",
            "attention required! | cloudflare",
            "cf-turnstile",
            "g-recaptcha",
            "recaptcha",
        )
    )


def _decode_k9l(raw):
    rev = (raw or "")[::-1]
    e = base64.b64decode(rev + "=" * (-len(rev) % 4)).decode("latin1")
    n = "".join(chr(ord(ch) - (ord("K9L"[i % 3]) % 5 + 1)) for i, ch in enumerate(e))
    return base64.b64decode(n + "=" * (-len(n) % 4)).decode("utf-8", "ignore")


def _session():
    return manituxhttp.Session(use_cloudscraper=False)


def _origin(url):
    p = urlparse(url)
    return "{}://{}".format(p.scheme, p.netloc) if p.scheme and p.netloc else ""


def resolve_rapidvid(url, referer="", user_agent=DEFAULT_UA):
    s = _session()
    r = s.get(url, headers={"User-Agent": user_agent, "Referer": referer or _origin(url) + "/"}, timeout=15)
    if r.status_code != 200 or _is_gated(r.text):
        return None
    text = r.text
    subs = []
    m_p8 = re.search(r"window\._p8\s*=\s*['\"]([^'\"]+)['\"]", text)
    if m_p8:
        cfg = json.loads(_decode_k9l(m_p8.group(1)))
        for track in cfg.get("ct") or []:
            if isinstance(track, dict) and track.get("file"):
                subs.append(urljoin(url, track["file"]))
        for key in ("cm", "tm"):
            val = cfg.get(key)
            if isinstance(val, str) and val.startswith("http"):
                return ExtractorResult(
                    val,
                    subtitles=subs,
                    headers={"User-Agent": user_agent, "Referer": _origin(url) + "/"},
                    is_hls=True,
                    host="rapidvid",
                )
    m_av = re.search(r"av\(\s*['\"]([^'\"]+)['\"]\s*\)", text)
    if m_av:
        stream = _decode_k9l(m_av.group(1)).strip()
        if stream.startswith("http"):
            return ExtractorResult(
                stream,
                subtitles=subs,
                headers={"User-Agent": user_agent, "Referer": _origin(url) + "/"},
                is_hls=True,
                host="rapidvid",
            )
    return None


def resolve_fireplayer(url, referer="", user_agent=DEFAULT_UA):
    m = re.search(r"/(?:video|embed)/([^/?#]+)", url)
    if not m:
        return None
    s = _session()
    post_url = url.split("?", 1)[0].rstrip("/") + "?do=getVideo"
    r = s.post(
        post_url,
        data={"hash": m.group(1), "r": referer or "", "s": ""},
        headers={
            "User-Agent": user_agent,
            "Referer": url,
            "Origin": _origin(url),
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        },
        timeout=15,
    )
    if r.status_code != 200 or _is_gated(r.text):
        return None
    data = json.loads(r.text)
    sources = data.get("videoSources") or []
    if not sources:
        return None
    stream = sources[-1].get("file", "")
    if not stream:
        return None
    return ExtractorResult(
        stream,
        headers={"User-Agent": user_agent, "Referer": _origin(url) + "/"},
        is_hls=(".m3u8" in stream.lower() or "mpegurl" in str(sources[-1].get("type", "")).lower()),
        host=urlparse(url).netloc.lower(),
    )


def resolve_tauvideo(url, referer="", user_agent=DEFAULT_UA):
    key = url.rstrip("/").split("/")[-1].split("?")[0]
    if not key:
        return None
    s = _session()
    r = s.get("https://tau-video.xyz/api/video/" + key, headers={"User-Agent": user_agent}, timeout=15)
    if r.status_code != 200:
        return None
    urls = (json.loads(r.text) or {}).get("urls") or []
    if not urls:
        return None
    best = urls[-1].get("url", "")
    return ExtractorResult(
        best,
        headers={"User-Agent": user_agent, "Referer": referer or "https://tau-video.xyz/"},
        is_hls=".m3u8" in best.lower(),
        host="tau-video.xyz",
    )


def resolve_sibnet(url, referer="", user_agent=DEFAULT_UA):
    s = _session()
    r = s.get(url, headers={"User-Agent": user_agent, "Referer": referer or "https://video.sibnet.ru/"}, timeout=15)
    if r.status_code != 200:
        return None
    m = re.search(r'player\.src\(\[\{src:\s*"([^"]+)"', r.text)
    if not m:
        return None
    stream = urljoin("https://video.sibnet.ru", m.group(1))
    return ExtractorResult(
        stream,
        headers={"User-Agent": user_agent, "Referer": url},
        is_hls=".m3u8" in stream.lower(),
        host="video.sibnet.ru",
    )


def resolve_okru(url, referer="", user_agent=DEFAULT_UA):
    s = _session()
    r = s.get(url, headers={"User-Agent": user_agent, "Referer": referer or "https://ok.ru/"}, timeout=15)
    if r.status_code != 200:
        return None
    m = re.search(r'data-options="([^"]+)"', r.text)
    if not m:
        return None
    opts = json.loads(html.unescape(m.group(1)))
    meta = json.loads((opts.get("flashvars") or {}).get("metadata") or "{}")
    hls = meta.get("hlsManifestUrl") or meta.get("hlsMasterPlaylistUrl")
    if hls:
        return ExtractorResult(hls, headers={"User-Agent": user_agent, "Referer": "https://ok.ru/"}, is_hls=True, host="ok.ru")
    videos = meta.get("videos") or []
    if videos:
        return ExtractorResult(videos[-1].get("url", ""), headers={"User-Agent": user_agent, "Referer": "https://ok.ru/"}, host="ok.ru")
    return None


def resolve_pixeldrain(url, referer="", user_agent=DEFAULT_UA):
    m = re.search(r"pixeldrain\.com/(?:u|l)/([A-Za-z0-9_-]+)", url)
    if not m:
        return None
    stream = "https://pixeldrain.com/api/file/" + m.group(1)
    return ExtractorResult(stream, headers={"User-Agent": user_agent}, host="pixeldrain.com")


def resolve_dailymotion(url, referer="", user_agent=DEFAULT_UA):
    m = re.search(r"(?:dailymotion\.com/(?:video|embed/video)/|dai\.ly/)([A-Za-z0-9]+)", url)
    if not m:
        return None
    s = _session()
    r = s.get("https://www.dailymotion.com/player/metadata/video/" + m.group(1), headers={"User-Agent": user_agent}, timeout=15)
    if r.status_code != 200:
        return None
    quals = (json.loads(r.text) or {}).get("qualities") or {}
    for q in ("auto", "1080", "720", "480"):
        items = quals.get(q) or []
        for it in items:
            if it.get("url"):
                return ExtractorResult(it["url"], headers={"User-Agent": user_agent}, is_hls=True, host="dailymotion.com")
    return None


def resolve_generic(url, referer="", user_agent=DEFAULT_UA):
    s = _session()
    r = s.get(url, headers={"User-Agent": user_agent, "Referer": referer or _origin(url) + "/"}, timeout=15)
    if r.status_code != 200 or _is_gated(r.text):
        return None
    m = re.search(r'https?://[^\s"\'<>]+\.(?:m3u8|mp4)(?:\?[^\s"\'<>]*)?', r.text, re.I)
    if not m:
        return None
    stream = m.group(0)
    return ExtractorResult(
        stream,
        headers={"User-Agent": user_agent, "Referer": url},
        is_hls=".m3u8" in stream.lower(),
        host=urlparse(url).netloc.lower(),
    )


HOST_MAP = (
    (("rapidvid.org", "rapidvid.net", "rapidrame.com"), resolve_rapidvid),
    (("peacemakerst.com", "hdstreamable.com", "hdplayersystem.com", "fireplayer.net", "fireplayer.org"), resolve_fireplayer),
    (("tau-video.xyz",), resolve_tauvideo),
    (("video.sibnet.ru",), resolve_sibnet),
    (("ok.ru", "odnoklassniki.ru"), resolve_okru),
    (("pixeldrain.com",), resolve_pixeldrain),
    (("dailymotion.com", "dai.ly"), resolve_dailymotion),
)


def supported_hosts():
    hosts = []
    for group, _ in HOST_MAP:
        hosts.extend(group)
    return hosts


def resolve_url(url, referer="", user_agent=DEFAULT_UA):
    if not url:
        return None
    netloc = urlparse(url).netloc.lower()
    for hosts, fn in HOST_MAP:
        if any(h in netloc for h in hosts):
            try:
                return fn(url, referer=referer, user_agent=user_agent)
            except Exception:
                return None
    try:
        return resolve_generic(url, referer=referer, user_agent=user_agent)
    except Exception:
        return None
