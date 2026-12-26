# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

from urllib.parse import quote, urlparse

import manituxhttp

from . import parsers


class FullHDFilmizleseneSite(object):
    def __init__(self, base_url, user_agent):
        self.base_url = (base_url or "https://www.fullhdfilmizlesene.now").rstrip("/")
        self.user_agent = user_agent or manituxhttp.DEFAULT_USER_AGENT
        # Keep cloudscraper disabled so we never attempt to bypass Cloudflare or CAPTCHA challenges.
        self.session = manituxhttp.Session(use_cloudscraper=False)

    def headers(self, referer=None):
        req_headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        if referer:
            req_headers["Referer"] = referer
        return req_headers

    def _is_gated_response(self, response):
        if response is None:
            return True
        if response.status_code in (403, 429, 503):
            return True
        return parsers.is_gated_html(response.text)

    def _get(self, url, referer=None, timeout=25):
        response = self.session.get(
            url,
            headers=self.headers(referer),
            timeout=timeout,
            allow_redirects=True,
        )
        if self._is_gated_response(response):
            raise manituxhttp.HTTPError(response)
        response.raise_for_status()
        return response

    def absolute(self, url):
        return parsers.fix_url(url, self.base_url)

    def get(self, url, referer=None):
        return self._get(self.absolute(url), referer=referer).text

    def categories(self):
        try:
            html_text = self.get(self.base_url + "/", referer=self.base_url + "/")
            return parsers.parse_categories(html_text, self.base_url)
        except Exception:
            return parsers.default_categories(self.base_url)

    def get_page_items(self, category_url, page_number=1, title=""):
        target_url = parsers.page_url(self.absolute(category_url), page_number)
        html_text = self.get(target_url, referer=self.absolute(category_url))
        return parsers.parse_page_items(html_text, self.base_url, title)

    def search(self, query):
        cleaned = (query or "").strip()
        if not cleaned:
            return []
        search_url = self.base_url + "/arama/" + quote(cleaned)
        html_text = self.get(search_url, referer=self.base_url + "/")
        return parsers.parse_page_items(html_text, self.base_url, "Arama")

    def parse_detail(self, page, url):
        info = parsers.parse_media_info(page, url, self.base_url)
        resolved_sources = self.resolve_sources(info.get("source_pages", []), url)
        # Put playable movie sources first, followed by any trailer.
        trailers = info.get("sources", [])
        info["sources"] = resolved_sources + trailers
        return info

    def resolve_rapidvid(self, embed_url, referer=None, label="Atom"):
        try:
            response = self.session.get(
                embed_url,
                headers=self.headers(referer or (self.base_url + "/")),
                timeout=25,
                allow_redirects=True,
            )
            if not response.ok or self._is_gated_response(response):
                return []
            return parsers.parse_rapidvid_page(response.text, response.url or embed_url, label=label)
        except Exception:
            return []

    def resolve_sources(self, source_pages, referer):
        sources = []
        seen_urls = set()

        for entry in source_pages or []:
            embed_url = (entry.get("url") or "").strip()
            label = entry.get("label") or "Oynat"
            if not embed_url:
                continue

            host = (urlparse(embed_url).netloc or "").lower()
            resolved = []
            if host == "rapidvid.org" or host.endswith(".rapidvid.org"):
                resolved = self.resolve_rapidvid(embed_url, referer=referer, label=label)

            for item in resolved:
                stream_url = item.get("url", "")
                if not stream_url or stream_url in seen_urls:
                    continue
                seen_urls.add(stream_url)
                sources.append(item)

        return sources
