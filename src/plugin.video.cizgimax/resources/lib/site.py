# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import os
import sys

try:
    from urllib.parse import quote_plus
except ImportError:
    from urllib import quote_plus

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
from resources.lib.extractor import CizgimaxExtractor
from resources.lib.parsers import parse_detail, parse_listing


class CizgimaxSite(object):
    def __init__(self, base_url, user_agent):
        self.base_url = (base_url or "https://cizgimax.online").rstrip("/")
        self.user_agent = user_agent
        self.session = Session(
            headers={"User-Agent": user_agent},
            use_cloudscraper=False,
        )
        self.extractor = CizgimaxExtractor(self.base_url, user_agent)

    def _get_html(self, url, referer=None):
        headers = {"Referer": referer or (self.base_url + "/")}
        resp = self.session.get(url, headers=headers, timeout=20)
        if not resp.ok:
            return ""
        return resp.text or ""

    def categories(self):
        return [
            ("Yeni Eklenenler", self.base_url + "/yeni-eklenenler/"),
            ("Trendler", self.base_url + "/arsiv/?sort=populer&donem=daily"),
            ("Çizgi Film", self.base_url + "/diziler/cizgi-film/"),
            ("Anime", self.base_url + "/diziler/anime/"),
            ("Dizi", self.base_url + "/diziler/dizi/"),
            ("İçerik Arşivi", self.base_url + "/arsiv/"),
        ]

    def get_page_items(self, url, page=1):
        page_num = max(1, int(page or 1))
        target = url
        if page_num > 1:
            sep = "&" if "?" in target else "?"
            target = "%s%spage=%d" % (target, sep, page_num)
        html_text = self._get_html(target)
        return parse_listing(html_text, self.base_url)

    def search(self, query):
        cleaned = (query or "").strip()
        if not cleaned:
            return []
        url = "%s/ara/?q=%s" % (self.base_url, quote_plus(cleaned))
        html_text = self._get_html(url)
        return parse_listing(html_text, self.base_url)

    def detail(self, page_url):
        html_text = self._get_html(page_url)
        return parse_detail(html_text, page_url, self.base_url)

    def resolve_source(self, url, referer=None, label=""):
        return self.extractor.resolve(url, referer=referer, label=label)
