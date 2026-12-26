from __future__ import absolute_import, unicode_literals
import re
import manituxhttp
try:
    from urllib.parse import quote
except ImportError:
    from urllib import quote

class PowerSinemaSite(object):
    PLAYLIST_URL = bytes.fromhex('68747470733a2f2f7261772e67697468756275736572636f6e74656e742e636f6d2f4769744c617474652f70617472306e2f726566732f68656164732f736974652f6c697374732f706f7765722d73696e656d612e6d3375').decode('utf-8')
    ATTR_RE = re.compile(bytes.fromhex('285b5c772d5d2b293d22285b5e225d2a2922').decode('utf-8'))

    def __init__(IIIl, user_agent):
        IIIl.user_agent = user_agent
        IIIl.session = manituxhttp.Session(client_identifier=bytes.fromhex('6368726f6d655f313434').decode('utf-8'))
        IIIl._items = None

    def items(IIIl, group=bytes.fromhex('').decode('utf-8')):
        if IIIl._items is None:
            IIIl._items = IIIl.parse_m3u(IIIl.get(IIIl.PLAYLIST_URL))
        if group:
            return [item for item in IIIl._items if item.get(bytes.fromhex('67726f7570').decode('utf-8')) == group]
        return IIIl._items

    def groups(IIIl):
        groups = []
        IIII = set()
        for item in IIIl.items():
            group = item.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('4469c49f6572').decode('utf-8')
            lI = group.casefold()
            if lI not in IIII:
                IIII.add(lI)
                groups.append(group)
        return groups

    @staticmethod
    def group_title(group):
        IIll = (group or bytes.fromhex('4469c49f6572').decode('utf-8')).replace(bytes.fromhex('5f').decode('utf-8'), bytes.fromhex('20').decode('utf-8'))
        IIll = re.sub(bytes.fromhex('5b5e5c775c73c387c49ec4b0c396c59ec39cc3a7c49fc4b1c3b6c59fc3bc5d').decode('utf-8'), bytes.fromhex('20').decode('utf-8'), IIll, flags=re.UNICODE)
        IIll = re.sub(bytes.fromhex('5c732b').decode('utf-8'), bytes.fromhex('20').decode('utf-8'), IIll).strip()
        return IIll or bytes.fromhex('4469c49f6572').decode('utf-8')

    def search(IIIl, query):
        Ill = (query or bytes.fromhex('').decode('utf-8')).strip().casefold()
        if not Ill:
            return []
        return [item for item in IIIl.items() if Ill in bytes.fromhex('20').decode('utf-8').join((item.get(bytes.fromhex('7261775f7469746c65').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), item.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))).casefold()]

    def stream_url(IIIl, item):
        url = (item or {}).get(bytes.fromhex('75726c').decode('utf-8')) or bytes.fromhex('').decode('utf-8')
        if not url:
            return bytes.fromhex('').decode('utf-8')
        headers = dict((item or {}).get(bytes.fromhex('68656164657273').decode('utf-8')) or {})
        headers.setdefault(bytes.fromhex('557365722d4167656e74').decode('utf-8'), IIIl.user_agent)
        if bytes.fromhex('7669646d6f64792e636f6d2f').decode('utf-8') in url:
            headers.setdefault(bytes.fromhex('52656665726572').decode('utf-8'), bytes.fromhex('68747470733a2f2f7669646d6f64792e636f6d2f').decode('utf-8'))
        return url + bytes.fromhex('7c').decode('utf-8') + bytes.fromhex('26').decode('utf-8').join((bytes.fromhex('7b307d3d7b317d').decode('utf-8').format(lI, quote(IIll)) for lI, IIll in sorted(headers.items()) if IIll))

    def get(IIIl, url):
        lll = IIIl.session.get(url, headers={bytes.fromhex('416363657074').decode('utf-8'): bytes.fromhex('2a2f2a').decode('utf-8'), bytes.fromhex('557365722d4167656e74').decode('utf-8'): IIIl.user_agent}, timeout=30, allow_redirects=True, tls_client_identifier=bytes.fromhex('6368726f6d655f313434').decode('utf-8'))
        lll.raise_for_status()
        return lll.content.decode(bytes.fromhex('7574662d382d736967').decode('utf-8'), bytes.fromhex('7265706c616365').decode('utf-8'))

    def parse_m3u(IIIl, IIlI):
        items = []
        l = None
        headers = {}
        ll = {}
        for lIl in (IIlI or bytes.fromhex('').decode('utf-8')).splitlines():
            III = lIl.strip()
            if not III:
                continue
            if III.startswith(bytes.fromhex('23455854494e46').decode('utf-8')):
                I, llI = IIIl.parse_extinf(III)
                title, year, plot = IIIl.title_parts(llI)
                l = {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('7261775f7469746c65').decode('utf-8'): llI, bytes.fromhex('79656172').decode('utf-8'): year, bytes.fromhex('706c6f74').decode('utf-8'): plot, bytes.fromhex('6c6f676f').decode('utf-8'): I.get(bytes.fromhex('7476672d6c6f676f').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('67726f7570').decode('utf-8'): I.get(bytes.fromhex('67726f75702d7469746c65').decode('utf-8')) or bytes.fromhex('4469c49f6572').decode('utf-8'), bytes.fromhex('67726f75705f7469746c65').decode('utf-8'): IIIl.group_title(I.get(bytes.fromhex('67726f75702d7469746c65').decode('utf-8')) or bytes.fromhex('4469c49f6572').decode('utf-8')), bytes.fromhex('6c616e6775616765').decode('utf-8'): I.get(bytes.fromhex('7476672d6c616e6775616765').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('68656164657273').decode('utf-8'): {}, bytes.fromhex('6b6f64695f70726f7073').decode('utf-8'): {}}
                headers = {}
                ll = {}
            elif III.startswith(bytes.fromhex('23455854564c434f50543a').decode('utf-8')):
                IlI, IIll = IIIl.split_option(III[len(bytes.fromhex('23455854564c434f50543a').decode('utf-8')):])
                Il = IIIl.vlc_header_name(IlI)
                if Il and IIll:
                    headers[Il] = IIll
            elif III.startswith(bytes.fromhex('234b4f444950524f503a').decode('utf-8')):
                IlI, IIll = IIIl.split_option(III[len(bytes.fromhex('234b4f444950524f503a').decode('utf-8')):])
                if IlI and IIll:
                    ll[IlI] = IIll
            elif III.startswith(bytes.fromhex('23').decode('utf-8')):
                continue
            elif l:
                l[bytes.fromhex('75726c').decode('utf-8')] = III
                l[bytes.fromhex('68656164657273').decode('utf-8')] = dict(headers)
                l[bytes.fromhex('6b6f64695f70726f7073').decode('utf-8')] = dict(ll)
                items.append(l)
                l = None
        return items

    def parse_extinf(IIIl, III):
        I = dict(IIIl.ATTR_RE.findall(III))
        title = III.split(bytes.fromhex('2c').decode('utf-8'), 1)[1].strip() if bytes.fromhex('2c').decode('utf-8') in III else bytes.fromhex('').decode('utf-8')
        return (I, title or I.get(bytes.fromhex('7476672d6e616d65').decode('utf-8')) or bytes.fromhex('566964656f').decode('utf-8'))

    @staticmethod
    def title_parts(llI):
        IIll = (llI or bytes.fromhex('566964656f').decode('utf-8')).strip()
        IIl = re.search(bytes.fromhex('5c282831395c647b327d7c32305c647b327d295c29').decode('utf-8'), IIll)
        if not IIl:
            return (IIll, bytes.fromhex('').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        title = IIll[:IIl.start()].strip() or IIll
        year = IIl.group(1)
        II = IIll[IIl.end():].strip(bytes.fromhex('2028292d').decode('utf-8'))
        return (title, year, II.replace(bytes.fromhex('2d2d').decode('utf-8'), bytes.fromhex('202d20').decode('utf-8')))

    @staticmethod
    def split_option(IIll):
        if bytes.fromhex('3d').decode('utf-8') not in IIll:
            return (IIll.strip(), bytes.fromhex('').decode('utf-8'))
        IlI, lII = IIll.split(bytes.fromhex('3d').decode('utf-8'), 1)
        return (IlI.strip(), lII.strip())

    @staticmethod
    def vlc_header_name(IlI):
        return {bytes.fromhex('687474702d7265666572726572').decode('utf-8'): bytes.fromhex('52656665726572').decode('utf-8'), bytes.fromhex('687474702d72656665726572').decode('utf-8'): bytes.fromhex('52656665726572').decode('utf-8'), bytes.fromhex('687474702d757365722d6167656e74').decode('utf-8'): bytes.fromhex('557365722d4167656e74').decode('utf-8'), bytes.fromhex('687474702d6f726967696e').decode('utf-8'): bytes.fromhex('4f726967696e').decode('utf-8')}.get((IlI or bytes.fromhex('').decode('utf-8')).lower(), bytes.fromhex('').decode('utf-8'))
