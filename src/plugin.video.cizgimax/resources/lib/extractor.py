# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import html as html_lib
import json
import os
import re
import sys

try:
    from urllib.parse import quote, urljoin, urlparse
except ImportError:
    from urllib import quote
    from urlparse import urljoin, urlparse

try:
    import xbmcaddon
    _HTTP_LIB = os.path.join(
        xbmcaddon.Addon(id="script.module.manituxhttp").getAddonInfo("path"),
        "lib",
    )
    if _HTTP_LIB not in sys.path:
        sys.path.insert(0, _HTTP_LIB)
except Exception:
    pass

from manituxhttp import Session


TAU_API_BASE = "https://tau-video.xyz/api/video/"
ANIMECIX_CAPTIONS_API = "https://animecix.tv/secure/episode-videos"

_GATE_MARKERS = (
    "cf-challenge",
    "attention required! | cloudflare",
    "sorry, you have been blocked",
    "just a moment...",
    "challenges.cloudflare.com/turnstile",
    "g-recaptcha",
    "h-captcha",
)


def _is_gated_html(text):
    lower = (text or "").lower()
    return any(marker in lower for marker in _GATE_MARKERS)


def _with_headers(url, user_agent, referer=None, origin=None):
    if not url or "|" in url:
        return url
    parts = ["User-Agent=" + quote(user_agent, safe="")]
    if referer:
        parts.append("Referer=" + quote(referer, safe=""))
    if origin:
        parts.append("Origin=" + quote(origin, safe=""))
    return url + "|" + "&".join(parts)


def _quality_score(label):
    match = re.search(r"(\d+)", str(label or ""))
    return int(match.group(1)) if match else 0


class CizgimaxExtractor(object):
    def __init__(self, base_url, user_agent):
        self.base_url = base_url.rstrip("/")
        self.user_agent = user_agent
        self.session = Session(
            headers={"User-Agent": user_agent},
            use_cloudscraper=False,
        )

    def resolve(self, url, referer=None, label=""):
        if not url:
            return None, []

        ref = referer or (self.base_url + "/")

        if url.startswith("np:"):
            return self._resolve_np(url[3:], ref)
        if url.startswith("mrc:"):
            return self._resolve_mrc(url[4:], ref)
        if url.startswith("media:"):
            return self._resolve_media(url[6:], ref)
        if re.search(r"\.(?:m3u8|mp4)(?:\?|$)", url, re.I):
            return _with_headers(url, self.user_agent, ref), []

        return self._resolve_iframe(url, ref)

    def _resolve_np(self, resolve_url, referer):
        try:
            resp = self.session.get(resolve_url, headers={"Referer": referer}, timeout=15)
        except Exception:
            return None, []
        if not resp.ok:
            return None, []

        try:
            payload = resp.json()
        except Exception:
            return None, []

        embed_id = payload.get("id")
        if not embed_id:
            return None, []

        try:
            tau_resp = self.session.get(TAU_API_BASE + str(embed_id), timeout=15)
        except Exception:
            return None, []
        if not tau_resp.ok:
            return None, []

        try:
            tau_data = tau_resp.json()
        except Exception:
            return None, []

        urls = tau_data.get("urls") or []
        valid = [u for u in urls if isinstance(u, dict) and u.get("url")]
        if not valid:
            return None, []

        valid.sort(key=lambda u: _quality_score(u.get("label")), reverse=True)
        best_url = valid[0]["url"]

        subtitles = self._fetch_tau_captions(tau_data, str(embed_id))
        return _with_headers(best_url, self.user_agent), subtitles

    def _fetch_tau_captions(self, tau_data, embed_id):
        title_id = tau_data.get("title_id")
        season = tau_data.get("season_number")
        episode = tau_data.get("episode_number")
        if title_id is None or season is None or episode is None:
            return []

        try:
            resp = self.session.get(
                ANIMECIX_CAPTIONS_API,
                params={"titleId": title_id, "season": season, "episode": episode},
                timeout=8,
            )
            if not resp.ok:
                return []
            items = resp.json()
        except Exception:
            return []

        if not isinstance(items, list):
            return []

        subs = []
        needle = "/embed/" + embed_id
        for entry in items:
            if not isinstance(entry, dict):
                continue
            entry_url = str(entry.get("url") or "")
            if needle in entry_url or len(items) == 1:
                for cap in entry.get("captions") or []:
                    if isinstance(cap, dict) and cap.get("url"):
                        subs.append(cap["url"])
                if subs:
                    break
        return subs

    def _resolve_mrc(self, meta_or_stream_url, referer):
        try:
            resp = self.session.get(meta_or_stream_url, headers={"Referer": referer}, timeout=15)
        except Exception:
            return None, []
        if not resp.ok:
            return None, []

        text = resp.text or ""
        if "#EXTM3U" in text:
            return _with_headers(resp.url or meta_or_stream_url, self.user_agent, referer), []

        try:
            data = resp.json()
        except Exception:
            return None, []

        hls = data.get("hls") or data.get("url") or data.get("file")
        if not hls:
            return None, []
        if hls.startswith("/"):
            hls = urljoin(self.base_url + "/", hls)

        subs = []
        for sub in data.get("subs") or []:
            if isinstance(sub, dict) and sub.get("url"):
                sub_url = sub["url"]
                if sub_url.startswith("/"):
                    sub_url = urljoin(self.base_url + "/", sub_url)
                subs.append(sub_url)
            elif isinstance(sub, str) and sub:
                subs.append(sub)

        return _with_headers(hls, self.user_agent, referer), subs

    def _resolve_media(self, stream_url, referer):
        try:
            resp = self.session.get(
                stream_url,
                headers={"Referer": referer},
                allow_redirects=False,
                timeout=15,
            )
        except Exception:
            return None, []

        loc = resp.headers.get("Location") or resp.headers.get("location")
        if loc:
            if loc.startswith("//"):
                loc = "https:" + loc
            elif loc.startswith("/"):
                loc = urljoin(self.base_url + "/", loc)
            return _with_headers(loc, self.user_agent, referer), []

        if not resp.ok:
            return None, []

        text = resp.text or ""
        if "#EXTM3U" in text:
            return _with_headers(resp.url or stream_url, self.user_agent, referer), []

        try:
            data = resp.json()
            media_url = data.get("hls") or data.get("url") or data.get("file")
            if media_url:
                return _with_headers(media_url, self.user_agent, referer), []
        except Exception:
            pass

        return None, []

    def _resolve_iframe(self, iframe_url, referer):
        target_url = iframe_url
        if "/oynat/" in iframe_url:
            try:
                redir = self.session.get(
                    iframe_url,
                    headers={"Referer": referer},
                    allow_redirects=False,
                    timeout=15,
                )
            except Exception:
                return None, []
            loc = redir.headers.get("Location") or redir.headers.get("location")
            if loc:
                if loc.startswith("//"):
                    loc = "https:" + loc
                elif loc.startswith("/"):
                    loc = urljoin(self.base_url + "/", loc)
                target_url = loc
            elif not redir.ok:
                return None, []

        if re.search(r"\.(?:m3u8|mp4)(?:\?|$)", target_url, re.I):
            return _with_headers(target_url, self.user_agent, referer), []

        try:
            resp = self.session.get(target_url, headers={"Referer": referer}, timeout=15)
        except Exception:
            return None, []

        if not resp.ok:
            return None, []

        body = resp.text or ""
        if _is_gated_html(body):
            return None, []

        final_url = resp.url or target_url
        parsed = urlparse(final_url)
        host = (parsed.netloc or "").lower()
        origin = "%s://%s" % (parsed.scheme or "https", parsed.netloc)

        # Sibnet
        if "sibnet.ru" in host:
            m = re.search(r'player\.src\(\[\{\s*src\s*:\s*["\']([^"\']+)["\']', body)
            if m:
                stream = urljoin(origin + "/", m.group(1))
                return _with_headers(stream, self.user_agent, final_url, origin), []

        # OK.ru
        if "ok.ru" in host or "odnoklassniki" in host:
            m = re.search(r'data-options="([^"]+)"', body)
            if m:
                try:
                    opts = json.loads(html_lib.unescape(m.group(1)))
                    meta = json.loads(opts.get("flashvars", {}).get("metadata", "{}"))
                    hls = meta.get("hlsManifestUrl") or meta.get("hlsMasterPlaylistUrl")
                    if hls:
                        return _with_headers(hls, self.user_agent, final_url, origin), []
                    videos = meta.get("videos") or []
                    if videos:
                        return _with_headers(videos[-1].get("url", ""), self.user_agent, final_url, origin), []
                except Exception:
                    pass

        # Generic HLS / MP4 extraction (Vidmoly, etc.)
        for pat in (
            r'sources\s*:\s*\[\s*\{\s*file\s*:\s*["\'](https?://[^"\']+)["\']',
            r'(?:file|src)\s*[:=]\s*["\'](https?://[^"\']+(?:\.m3u8|\.mp4)[^"\']*)["\']',
            r'(https?://[^\s"\'<>\\]+\.m3u8[^\s"\'<>\\]*)',
            r'(https?://[^\s"\'<>\\]+\.mp4[^\s"\'<>\\]*)',
        ):
            m = re.search(pat, body, re.I)
            if m:
                stream = m.group(1).replace("\\/", "/")
                return _with_headers(stream, self.user_agent, final_url, origin), []

        return None, []
