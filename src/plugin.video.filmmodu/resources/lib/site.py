from __future__ import absolute_import, unicode_literals
import json
import re
import manituxhttp
try:
    from urllib.parse import quote_plus, urlencode
except ImportError:
    from urllib import quote_plus, urlencode
from . import parsers


class FilmModuSite(object):
    CLIENT_IDENTIFIERS = ('cloudscraper', 'chrome_144')

    def __init__(self, base_url, user_agent):
        self.base_url = base_url.rstrip('/')
        self.user_agent = user_agent
        self.session = manituxhttp.Session(client_identifier=self.CLIENT_IDENTIFIERS[0])

    def headers(self, referer=None):
        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Upgrade-Insecure-Requests': '1',
        }
        if referer:
            headers['Referer'] = referer
        return headers

    def categories(self):
        return parsers.categories(self.base_url)

    def get_page_items(self, url, page_number=1, title=''):
        page = self.get(parsers.page_url(url, page_number), referer=url)
        return parsers.parse_page_items(page, self.base_url, title)

    def search(self, query):
        page = self.get(self.base_url + '/arama?q=' + quote_plus(query), referer=self.base_url + '/')
        return parsers.parse_page_items(page, self.base_url, 'Arama')

    def get(self, url, referer=None):
        return self._get(self.absolute(url), self.headers(referer)).text

    def parse_detail(self, page, url):
        info = parsers.parse_media_info(page, url, self.base_url)
        resolved = self.resolve_sources(info.get('player_sources', []), url, info.get('csrf_token', ''))
        info['sources'] = resolved + info.get('sources', [])
        return info

    def resolve_sources(self, player_sources, page_url, csrf_token=''):
        sources = []
        px_headers = {
            'User-Agent': self.user_agent,
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRF-TOKEN': csrf_token or '',
            'Referer': page_url,
            'Origin': self.base_url,
        }
        for item in player_sources:
            try:
                body = urlencode({'i': item['i'], 's': item['s']}).encode('utf-8')
                resp = self._post(self.base_url + '/px', body, px_headers)
                data = json.loads(resp.text)
            except Exception:
                continue
            embed_url = data.get('u') if isinstance(data, dict) else ''
            if not embed_url:
                continue
            embed_url = self.absolute(embed_url)
            resolved = self._resolve_embed(embed_url, item.get('label') or 'Oynat')
            sources.extend(resolved)
        return sources

    def _resolve_embed(self, embed_url, label):
        try:
            embed_html = self.get(embed_url, referer=self.base_url + '/')
        except Exception:
            return []
        be = parsers.parse_beplayer(embed_html)
        if isinstance(be, dict):
            vloc = be.get('video_location') or ''
            if vloc:
                sub = ''
                tracks = be.get('tracks') or []
                if isinstance(tracks, list):
                    for t in tracks:
                        if isinstance(t, dict) and t.get('file'):
                            sub = parsers.fix_url(t['file'], embed_url)
                            break
                return [{
                    'label': label,
                    'url': vloc,
                    'referer': embed_url,
                    'subtitle': sub,
                    'is_trailer': False,
                }]
        direct = re.search(r'https?://[^\s"\'<>]+(?:\.m3u8|\.mp4)(?:\?[^\s"\'<>]*)?', embed_html or '', re.I)
        if direct:
            return [{
                'label': label,
                'url': direct.group(0),
                'referer': embed_url,
                'subtitle': '',
                'is_trailer': False,
            }]
        return []

    def absolute(self, url):
        return parsers.fix_url(url, self.base_url)

    def _get(self, url, headers):
        last_exc = None
        for cid in self.CLIENT_IDENTIFIERS:
            if self.session.client_identifier != cid:
                self.session = manituxhttp.Session(client_identifier=cid)
            try:
                resp = self.session.get(url, headers=headers, timeout=25, allow_redirects=True, tls_client_identifier=cid)
                if resp.status_code in (403, 429) and cid != self.CLIENT_IDENTIFIERS[-1]:
                    last_exc = manituxhttp.HTTPError(resp)
                    continue
                resp.raise_for_status()
                return resp
            except (manituxhttp.HTTPError, manituxhttp.RequestError) as exc:
                last_exc = exc
                if cid == self.CLIENT_IDENTIFIERS[-1]:
                    raise
        raise last_exc

    def _post(self, url, data, headers):
        last_exc = None
        for cid in self.CLIENT_IDENTIFIERS:
            if self.session.client_identifier != cid:
                self.session = manituxhttp.Session(client_identifier=cid)
            try:
                resp = self.session.post(url, data=data, headers=headers, timeout=25, allow_redirects=True, tls_client_identifier=cid)
                if resp.status_code in (403, 429) and cid != self.CLIENT_IDENTIFIERS[-1]:
                    last_exc = manituxhttp.HTTPError(resp)
                    continue
                resp.raise_for_status()
                return resp
            except (manituxhttp.HTTPError, manituxhttp.RequestError) as exc:
                last_exc = exc
                if cid == self.CLIENT_IDENTIFIERS[-1]:
                    raise
        raise last_exc
