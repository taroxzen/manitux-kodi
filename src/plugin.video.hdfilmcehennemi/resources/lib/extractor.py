from __future__ import absolute_import, unicode_literals
import base64
import binascii
import json
import re
import string
import manituxhttp
try:
    from urllib.parse import quote, urlparse, urlunparse
except ImportError:
    from urllib import quote
    from urlparse import urlparse, urlunparse

class VideoExtractor(object):

    def __init__(IIIIII, user_agent):
        IIIIII.user_agent = user_agent
        IIIIII.session = manituxhttp.Session()

    def headers(IIIIII, referer=None):
        headers = {bytes.fromhex('557365722d4167656e74').decode('utf-8'): IIIIII.user_agent, bytes.fromhex('416363657074').decode('utf-8'): bytes.fromhex('746578742f68746d6c2c6170706c69636174696f6e2f7868746d6c2b786d6c2c6170706c69636174696f6e2f786d6c3b713d302e392c2a2f2a3b713d302e38').decode('utf-8'), bytes.fromhex('436f6e74656e742d54797065').decode('utf-8'): bytes.fromhex('6170706c69636174696f6e2f6a736f6e').decode('utf-8'), bytes.fromhex('582d5265717565737465642d57697468').decode('utf-8'): bytes.fromhex('584d4c4874747052657175657374').decode('utf-8')}
        if referer:
            headers[bytes.fromhex('52656665726572').decode('utf-8')] = referer
        return headers

    def hdfilmcehennemi_extractor(IIIIII, url, referer=None):
        url = IIIIII.normalize_url(url)
        referer = referer or url
        page = IIIIII.fetch(url, referer)
        lIIl = IIIIII.origin(url)
        IIIIlI = []
        source = IIIIII._extract_obfuscated_video_link(page)
        IIlIII = IIIIII._unpack_first_eval(page)
        if IIlIII:
            if not source:
                source = IIIIII._extract_obfuscated_video_link(IIlIII)
            if not source:
                source = IIIIII._first(bytes.fromhex('736f75726365735c732a3a5c732a5c5b5c732a5c7b5c732a66696c655c732a3a5c732a5b275c225d285b5e275c225d2b29').decode('utf-8'), IIlIII, re.S)
            if not source:
                ll = IIIIII._first(bytes.fromhex('5b225c275d2861485230635b5e225c275d2b295b225c275d').decode('utf-8'), IIlIII)
                if ll:
                    source = base64.b64decode(ll).decode(bytes.fromhex('7574662d38').decode('utf-8'), bytes.fromhex('7265706c616365').decode('utf-8'))
            IIIIlI = IIIIII._extract_subtitles(page + bytes.fromhex('0a').decode('utf-8') + IIlIII, lIIl)
        else:
            source = IIIIII._first(bytes.fromhex('22636f6e74656e7455726c225c732a3a5c732a22285b5e225d2b2922').decode('utf-8'), page)
            if not source:
                source = IIIIII._first(bytes.fromhex('283f3a2266696c65227c66696c65295c732a3a5c732a5b225c275d285b5e225c275d2b29').decode('utf-8'), page)
            IIIIlI = IIIIII._extract_subtitles(page, lIIl)
        if not source:
            IIIIl = IIIIII._first(bytes.fromhex('3c696672616d655b5e3e5d2b283f3a7372637c646174612d737263293d5b225c275d285b5e225c275d2b29').decode('utf-8'), page)
            if IIIIl and IIIIl != url:
                return IIIIII.resolve(IIIIl.replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')), url)
            llIII = IIIIII._first(bytes.fromhex('5b3f265d726170696472616d655f69643d285b612d7a302d395d2b29').decode('utf-8'), url)
            if llIII and referer:
                llIIl = IIIIII.origin(referer).rstrip(bytes.fromhex('2f').decode('utf-8')) + bytes.fromhex('2f72706c617965722f7b307d2f').decode('utf-8').format(llIII)
                return IIIIII.resolve(llIIl, referer)
            return (None, IIIIlI)
        source = source.replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')).replace(bytes.fromhex('5c7530303236').decode('utf-8'), bytes.fromhex('26').decode('utf-8'))
        return (source + IIIIII.kodi_headers(lIIl), IIIIlI)

    def resolve(IIIIII, url, referer=None):
        if not url:
            return (None, [])
        url = IIIIII.normalize_url(url)
        if IIIIII.is_hdfilm_url(url):
            return IIIIII.hdfilmcehennemi_extractor(url, referer)
        if bytes.fromhex('7669646d6f6c79').decode('utf-8') in url or bytes.fromhex('666c6d706c61796572').decode('utf-8') in url:
            return IIIIII.resolve_vidmoly(url)
        if bytes.fromhex('6f646e6f6b6c6173736e696b69').decode('utf-8') in url or bytes.fromhex('6f6b2e7275').decode('utf-8') in url:
            return IIIIII.resolve_okru(url)
        return (url + IIIIII.kodi_headers(referer), [])

    def resolve_hdfilm_embed(IIIIII, url, referer=None):
        return IIIIII.hdfilmcehennemi_extractor(url, referer)

    def resolve_vidmoly(IIIIII, url):
        url = IIIIII.normalize_url(url).replace(bytes.fromhex('2e746f70').decode('utf-8'), bytes.fromhex('2e746f').decode('utf-8'))
        page = IIIIII.fetch(url, bytes.fromhex('68747470733a2f2f7669646d6f6c792e746f2f').decode('utf-8'))
        llIlI = IIIIII._first(bytes.fromhex('77696e646f775c2e6c6f636174696f6e5c732a3d5c732a27285b5e275d2b2927').decode('utf-8'), page)
        if llIlI:
            page = IIIIII.fetch(url.replace(bytes.fromhex('656d6265642d').decode('utf-8'), llIlI), url)
        source = IIIIII._first(bytes.fromhex('285b5e275c225c735d2b5c2e6d3375385b5e275c225c735d2a29').decode('utf-8'), page)
        IIIlII = re.findall(bytes.fromhex('66696c655c732a3a5c732a27285b5e275d2b2f7372745b5e275d2a2927').decode('utf-8'), page)
        return (source + IIIIII.kodi_headers(bytes.fromhex('68747470733a2f2f7669646d6f6c792e746f2f').decode('utf-8')), IIIlII)

    def resolve_okru(IIIIII, url):
        url = IIIIII.normalize_url(url)
        IIlIlI = IIIIII._first(bytes.fromhex('283f3a766964656f656d6265642f7c6d69643d29285c642b29').decode('utf-8'), url)
        if not IIlIlI:
            return (url + IIIIII.kodi_headers(bytes.fromhex('68747470733a2f2f6f6b2e72752f').decode('utf-8')), [])
        lllII = IIIIII.session.post(bytes.fromhex('68747470733a2f2f7777772e6f6b2e72752f646b').decode('utf-8'), data={bytes.fromhex('636d64').decode('utf-8'): bytes.fromhex('766964656f506c617965724d65746164617461').decode('utf-8'), bytes.fromhex('6d6964').decode('utf-8'): IIlIlI}, headers=IIIIII.headers(bytes.fromhex('68747470733a2f2f6f6b2e72752f').decode('utf-8')), timeout=25)
        lllII.raise_for_status()
        data = lllII.text
        source = IIIIII._first(bytes.fromhex('283f3a756c7472617c717561647c66756c6c7c68647c73647c6c6f777c6c6f7765737429222c2275726c223a22282e2a3f2922').decode('utf-8'), data)
        return (source.replace(bytes.fromhex('5c7530303236').decode('utf-8'), bytes.fromhex('26').decode('utf-8')) + IIIIII.kodi_headers(bytes.fromhex('68747470733a2f2f6f6b2e72752f').decode('utf-8')), [])

    def fetch(IIIIII, url, referer=None):
        lllII = IIIIII.session.get(url, headers=IIIIII.headers(referer), timeout=25, allow_redirects=True)
        lllII.raise_for_status()
        return lllII.text

    def normalize_url(IIIIII, url):
        if url.startswith(bytes.fromhex('2f2f').decode('utf-8')):
            url = bytes.fromhex('68747470733a').decode('utf-8') + url
        elif url.startswith(bytes.fromhex('7777772e').decode('utf-8')):
            url = bytes.fromhex('68747470733a2f2f').decode('utf-8') + url
        elif not url.startswith((bytes.fromhex('687474703a2f2f').decode('utf-8'), bytes.fromhex('68747470733a2f2f').decode('utf-8'))):
            url = bytes.fromhex('68747470733a2f2f').decode('utf-8') + url
        lIIII = urlparse(url)
        return urlunparse(lIIII._replace(scheme=bytes.fromhex('6874747073').decode('utf-8')))

    def kodi_headers(IIIIII, referer=None):
        IIl = [bytes.fromhex('557365722d4167656e743d').decode('utf-8') + quote(IIIIII.user_agent)]
        if referer:
            IIl.append(bytes.fromhex('526566657265723d').decode('utf-8') + quote(referer))
        return bytes.fromhex('7c').decode('utf-8') + bytes.fromhex('26').decode('utf-8').join(IIl)

    def is_hdfilm_url(IIIIII, url):
        lllI = urlparse(url).netloc.lower()
        return bytes.fromhex('686466696c6d636568656e6e656d69').decode('utf-8') in lllI or bytes.fromhex('64697a69636568656e6e656d69').decode('utf-8') in lllI or bytes.fromhex('706c61796d6978').decode('utf-8') in lllI or (bytes.fromhex('726170696472616d65').decode('utf-8') in lllI)

    def origin(IIIIII, url):
        lIIII = urlparse(url)
        return lIIII.scheme + bytes.fromhex('3a2f2f').decode('utf-8') + lIIII.netloc

    def _extract_subtitles(IIIIII, page, origin):
        IIIlII = []
        for IIIIll in re.findall(bytes.fromhex('2266696c65225c732a3a5c732a22285b5e225d2b29225b5e7b7d5d2a226b696e64225c732a3a5c732a2263617074696f6e7322').decode('utf-8'), page, re.S):
            IIIlII.append(IIIIII._absolute_url(IIIIll.replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')), origin))
        for IIIllI in re.findall(bytes.fromhex('747261636b735c732a3a5c732a285c5b2e2a3f5c5d295c732a2c').decode('utf-8'), page, re.S):
            for IIIIll in re.findall(bytes.fromhex('2266696c65225c732a3a5c732a22285b5e225d2b2922').decode('utf-8'), IIIllI):
                IIIlII.append(IIIIII._absolute_url(IIIIll.replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')), origin))
        for IIIIll in re.findall(bytes.fromhex('747261636b5c732b7372633d5b275c225d285b5e275c225d2b29').decode('utf-8'), page, re.S | re.I):
            IIIlII.append(IIIIII._absolute_url(IIIIll.replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')), origin))
        return list(dict.fromkeys(IIIlII))

    def _absolute_url(IIIIII, url, origin):
        if url.startswith(bytes.fromhex('2f2f').decode('utf-8')):
            return bytes.fromhex('68747470733a').decode('utf-8') + url
        if url.startswith(bytes.fromhex('2f').decode('utf-8')):
            return origin.rstrip(bytes.fromhex('2f').decode('utf-8')) + url
        return url

    def _unpack_first_eval(IIIIII, page):
        IlIII = re.search(bytes.fromhex('6576616c5c2866756e6374696f6e5c28702c612c632c6b2c652c645c292e2a3f5c7d5c28283f503c7061796c6f61643e5b275c225d2e2a3f5b275c225d295c732a2c5c732a283f503c626173653e5c642b295c732a2c5c732a283f503c636f756e743e5c642b295c732a2c5c732a283f503c73796d626f6c733e5b275c225d2e2a3f5b275c225d295c2e73706c69745c285b275c225d5c7c5b275c225d5c29').decode('utf-8'), page, re.S)
        if not IlIII:
            return bytes.fromhex('').decode('utf-8')
        lIlIl = IIIIII._js_string(IlIII.group(bytes.fromhex('7061796c6f6164').decode('utf-8')))
        III = int(IlIII.group(bytes.fromhex('62617365').decode('utf-8')))
        IIll = int(IlIII.group(bytes.fromhex('636f756e74').decode('utf-8')))
        IIIlIl = IIIIII._js_string(IlIII.group(bytes.fromhex('73796d626f6c73').decode('utf-8'))).split(bytes.fromhex('7c').decode('utf-8'))
        if IIll > len(IIIlIl):
            IIIlIl.extend([bytes.fromhex('').decode('utf-8')] * (IIll - len(IIIlIl)))
        for IIIlI in range(IIll - 1, -1, -1):
            IIlIll = IIIIII._base_n(IIIlI, III)
            if IIIlIl[IIIlI]:
                lIlIl = re.sub(bytes.fromhex('5c62').decode('utf-8') + re.escape(IIlIll) + bytes.fromhex('5c62').decode('utf-8'), IIIlIl[IIIlI], lIlIl)
        return lIlIl

    def _js_string(IIIIII, IIlIIl):
        lIlll = IIlIIl[0]
        if IIlIIl[-1] == lIlll:
            IIlIIl = IIlIIl[1:-1]
        return bytes(IIlIIl, bytes.fromhex('7574662d38').decode('utf-8')).decode(bytes.fromhex('756e69636f64655f657363617065').decode('utf-8'))

    def _base_n(IIIIII, IlIll, III):
        I = string.digits + string.ascii_lowercase + string.ascii_uppercase
        if IlIll == 0:
            return bytes.fromhex('30').decode('utf-8')
        lllIl = bytes.fromhex('').decode('utf-8')
        while IlIll:
            IlIll, llIll = divmod(IlIll, III)
            lllIl = I[llIll] + lllIl
        return lllIl

    def _decode_obfuscated_source(IIIIII, page):
        IIlIII = IIIIII._unpack_first_eval(page)
        for llllI in (page, IIlIII):
            IlIII = re.search(bytes.fromhex('7661725c732b28735f5b412d5a612d7a302d395f5d2b295c732a3d5c732a2864635f5b412d5a612d7a302d395f5d2b295c732a5c28285c5b2e2a3f5c5d295c29').decode('utf-8'), llllI or bytes.fromhex('').decode('utf-8'), re.S)
            if not IlIII:
                continue
            IllI = IlIII.group(2)
            IlIl = re.search(bytes.fromhex('66756e6374696f6e5c732b').decode('utf-8') + re.escape(IllI) + bytes.fromhex('5c732a5c285b5e295d2a5c295c732a5c7b282e2a3f2972657475726e5c732b756e6d69785c732a3b3f5c732a5c7d').decode('utf-8'), llllI, re.S)
            if not IlIl:
                continue
            IIlII = re.search(bytes.fromhex('63686172436f64655c732a2d5c732a5c285c732a285c642b295c732a255c732a5c285c732a695c732a5c2b5c732a355c732a5c295c732a5c29').decode('utf-8'), IlIl.group(1))
            if not IIlII:
                continue
            lIIll = json.loads(IlIII.group(3).replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')))
            IIlIIl = IIIIII._rot13(bytes.fromhex('').decode('utf-8').join(lIIll)[::-1])
            IlII = base64.b64decode(IIlIIl).decode(bytes.fromhex('6c6174696e2d31').decode('utf-8'))
            IIIll = int(IIlII.group(1))
            IIIl = []
            for IIIII, lll in enumerate(IlII):
                IIlI = (ord(lll) - IIIll % (IIIII + 5) + 256) % 256
                IIIl.append(chr(IIlI))
            return bytes.fromhex('').decode('utf-8').join(IIIl)
        return bytes.fromhex('').decode('utf-8')

    def _decode_live_obfuscated_source(IIIIII, page):
        IIlIII = IIIIII._unpack_first_eval(page)
        for llllI in (page, IIlIII):
            lII = re.finditer(bytes.fromhex('7661725c732b735f5b412d5a612d7a302d395f5d2b5c732a3d5c732a2864635f5b412d5a612d7a302d395f5d2b295c732a5c28285c5b2e2a3f5c5d295c29').decode('utf-8'), llllI or bytes.fromhex('').decode('utf-8'), re.S)
            for Ill in lII:
                IlIl = re.search(bytes.fromhex('66756e6374696f6e5c732b').decode('utf-8') + re.escape(Ill.group(1)) + bytes.fromhex('5c732a5c285b5e295d2a5c295c732a5c7b282e2a3f2972657475726e5c732b756e6d69785c732a3b3f5c732a5c7d').decode('utf-8'), llllI, re.S)
                if not IlIl:
                    continue
                try:
                    lIIll = json.loads(Ill.group(2).replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')))
                except (TypeError, ValueError):
                    continue
                source = IIIIII._run_live_decoder(bytes.fromhex('').decode('utf-8').join(lIIll), IlIl.group(1))
                if source:
                    return source
        return bytes.fromhex('').decode('utf-8')

    def _run_live_decoder(IIIIII, IIlIIl, IlI):
        IIllI = IlI.find(bytes.fromhex('666f72').decode('utf-8'))
        IIIlll = IlI[:IIllI] if IIllI >= 0 else IlI
        IlllI = []
        for IlIII in re.finditer(bytes.fromhex('726573756c745c732a3d5c732a283f3a726573756c745c2e293f283f3a2873706c69745c285c732a5b275c225d7b327d5c732a5c295c2e726576657273655c285c295c2e6a6f696e5c285c732a5b275c225d7b327d5c732a5c29297c2861746f625c285c732a726573756c745c732a5c29297c287265706c6163655c285c732a2f5c5b612d7a412d5a5c5d2f672e2a3f5c286f5c732a2d5c732a626173655c732a5c2b5c732a285c642b295c732a5c295c732a255c732a32362929').decode('utf-8'), IIIlll, re.S):
            if IlIII.group(1):
                IlllI.append((bytes.fromhex('72657665727365').decode('utf-8'), 0))
            elif IlIII.group(2):
                IlllI.append((bytes.fromhex('626173653634').decode('utf-8'), 0))
            elif IlIII.group(3):
                IlllI.append((bytes.fromhex('726f74617465').decode('utf-8'), int(IlIII.group(4))))
        if not IlllI:
            return bytes.fromhex('').decode('utf-8')
        lllIl = IIlIIl
        try:
            for IllIl, l in IlllI:
                if IllIl == bytes.fromhex('72657665727365').decode('utf-8'):
                    lllIl = lllIl[::-1]
                elif IllIl == bytes.fromhex('626173653634').decode('utf-8'):
                    lllIl = IIIIII._base64_decode_js(lllIl)
                    if not lllIl:
                        return bytes.fromhex('').decode('utf-8')
                else:
                    lllIl = IIIIII._rotate_letters(lllIl, l)
        except (TypeError, ValueError):
            return bytes.fromhex('').decode('utf-8')
        IIlII = re.search(bytes.fromhex('63686172436f64655c732a2d5c732a5c285c732a285c642b295c732a255c732a5c285c732a695c732a5c2b5c732a285c642b295c732a5c295c732a5c29').decode('utf-8'), IlI)
        if not IIlII:
            return bytes.fromhex('').decode('utf-8')
        IIIll = int(IIlII.group(1))
        IllII = int(IIlII.group(2))
        IIIl = []
        for IIIII, lll in enumerate(lllIl):
            IIlI = (ord(lll) - IIIll % (IIIII + IllII) + 256) % 256
            IIIl.append(chr(IIlI))
        return IIIIII._get_url(bytes.fromhex('').decode('utf-8').join(IIIl))

    @staticmethod
    def _rotate_letters(IIlIIl, l):
        Illll = []
        for lll in IIlIIl:
            IIlI = ord(lll)
            if 65 <= IIlI <= 90:
                Illll.append(chr((IIlI - 65 + l) % 26 + 65))
            elif 97 <= IIlI <= 122:
                Illll.append(chr((IIlI - 97 + l) % 26 + 97))
            else:
                Illll.append(lll)
        return bytes.fromhex('').decode('utf-8').join(Illll)

    @staticmethod
    def _rot13(IIlIIl):
        Illll = []
        for lll in IIlIIl:
            IIlI = ord(lll)
            if 65 <= IIlI <= 90:
                Illll.append(chr((IIlI - 65 + 13) % 26 + 65))
            elif 97 <= IIlI <= 122:
                Illll.append(chr((IIlI - 97 + 13) % 26 + 97))
            else:
                Illll.append(lll)
        return bytes.fromhex('').decode('utf-8').join(Illll)

    def _extract_obfuscated_video_link(IIIIII, llll):
        source = IIIIII._decode_live_obfuscated_source(llll)
        if source:
            return source
        source = IIIIII._decode_obfuscated_source(llll)
        if source:
            return IIIIII._get_url(source)
        for lIl in IIIIII._get_base64_candidates_from_html(llll):
            source = IIIIII._try_decrypt_candidate(lIl)
            if source:
                return source
        return IIIIII._direct_video_link(llll)

    def _try_decrypt_candidate(IIIIII, IIlIIl):
        IIIIIl = (lambda IIllII: IIIIII._unmix(IIIIII._rot13(IIIIII._base64_decode_js(IIllII[::-1]))), lambda IIllII: IIIIII._unmix(IIIIII._base64_decode_js(IIIIII._rot13(IIllII))[::-1]), lambda IIllII: IIIIII._unmix(IIIIII._rot13(IIIIII._base64_decode_js(IIllII))[::-1]), lambda IIllII: IIIIII._unmix(IIIIII._base64_decode_js(IIIIII._base64_decode_js(IIllII[::-1]))), lambda IIllII: IIIIII._unmix(IIIIII._base64_decode_js(IIIIII._rot13(IIllII)[::-1])), IIIIII._decrypt_rot13_base64_reverse_unmix, IIIIII._decrypt_reversed_double_base64_unmix, IIIIII._decrypt_text_base64_rot13_reverse_unmix, IIIIII._decrypt_rot13_reversed_base64_unmix)
        for IlIl in IIIIIl:
            try:
                IlII = IlIl(IIlIIl)
            except Exception:
                IlII = None
            source = IIIIII._get_url(IlII)
            if source:
                return source
        return None

    def _decrypt_rot13_base64_reverse_unmix(IIIIII, IIlIIl):
        IlII = IIIIII._base64_decode_js(IIIIII._rot13(IIlIIl))
        if not IlII:
            return None
        return IIIIII._get_url(IIIIII._unmix(IlII[::-1]))

    def _decrypt_reversed_double_base64_unmix(IIIIII, IIlIIl):
        llII = IIIIII._base64_decode_js(IIlIIl[::-1])
        if not llII:
            return None
        lllll = IIIIII._base64_decode_js(llII)
        if not lllll:
            return None
        return IIIIII._get_url(IIIIII._unmix(lllll))

    def _decrypt_text_base64_rot13_reverse_unmix(IIIIII, IIlIIl):
        IlII = IIIIII._base64_decode_js(IIlIIl)
        if not IlII or IIIIII._printable_ratio(IlII) <= 0.75:
            return None
        return IIIIII._get_url(IIIIII._unmix(IIIIII._rot13(IlII)[::-1]))

    def _decrypt_rot13_reversed_base64_unmix(IIIIII, IIlIIl):
        IlII = IIIIII._base64_decode_js(IIIIII._rot13(IIlIIl)[::-1])
        if not IlII or IIIIII._printable_ratio(IlII) <= 0.75:
            return None
        return IIIIII._get_url(IIIIII._unmix(IlII))

    def _get_base64_candidates_from_html(IIIIII, llll):
        llI = []
        IIIIII._add_direct_array_values(llll, llI)
        IIIIII._add_quoted_base64_values(llll, llI)
        IIlIII = IIIIII._unpack_first_eval(llll)
        if IIlIII:
            IIIIII._add_direct_array_values(IIlIII, llI)
            IIIIII._add_quoted_base64_values(IIlIII, llI)
        IIIIII._add_packed_array_values(llll, llI)
        lllIl = []
        for lIl in llI:
            lIl = (lIl or bytes.fromhex('').decode('utf-8')).replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')).strip()
            if IIIIII._is_likely_encrypted_payload(lIl) and lIl not in lllIl:
                lllIl.append(lIl)
        return lllIl

    def _add_direct_array_values(IIIIII, llll, llI):
        Il = re.compile(bytes.fromhex('5c625c772b5c732a5c285c732a285c5b5c732a283f3a5c225b5e5c225d2a5c227c275b5e275d2a27295c732a283f3a2c5c732a283f3a5c225b5e5c225d2a5c227c275b5e275d2a27295c732a292a5c5d295c732a5c29').decode('utf-8'), re.S)
        for IlIII in Il.finditer(llll or bytes.fromhex('').decode('utf-8')):
            lI = IlIII.group(1)
            lIIII = IIIIII._parse_string_array(lI)
            if lIIII:
                llI.append(lIIII)
            else:
                lIIll = re.findall(bytes.fromhex('5b22275d285b5e22275d2b295b22275d').decode('utf-8'), lI)
                llI.append(bytes.fromhex('').decode('utf-8').join(lIIll))

    def _add_quoted_base64_values(IIIIII, llll, llI):
        lIlII = re.compile(bytes.fromhex('5b22275d283f503c76616c75653e283f3a3d7b302c327d295b412d5a612d7a302d392b2f5d7b38302c7d3d7b302c327d295b22275d').decode('utf-8'), re.S)
        for IlIII in lIlII.finditer(llll or bytes.fromhex('').decode('utf-8')):
            llI.append(IlIII.group(bytes.fromhex('76616c7565').decode('utf-8')))

    def _add_packed_array_values(IIIIII, llll, llI):
        lIll = re.compile(bytes.fromhex('6576616c5c2866756e6374696f6e5c28702c612c632c6b2c652c645c292e2a3f5c2e73706c69745c285b275c225d5c7c5b275c225d5c292c5c642b2c5c7b5c7d5c295c29').decode('utf-8'), re.S)
        for lIlI in lIll.finditer(llll or bytes.fromhex('').decode('utf-8')):
            IlI = lIlI.group(0)
            Illl = re.search(bytes.fromhex('5b27225d285b5e27225d2a295b27225d5c2e73706c6974').decode('utf-8'), IlI, re.S)
            if not Illl:
                continue
            lIII = Illl.group(1).split(bytes.fromhex('7c').decode('utf-8'))
            IIlIl = string.digits + string.ascii_lowercase + string.ascii_uppercase
            for II in re.finditer(bytes.fromhex('5c5b5c732a285b22275d2e2a3f5b22275d5c732a2c3f5c732a292b5c732a5c5d').decode('utf-8'), IlI, re.S):
                lIIll = []
                for lIIlI in re.finditer(bytes.fromhex('5b22275d283f503c76616c3e2e2a3f295b22275d').decode('utf-8'), II.group(0), re.S):
                    lIIIl = re.sub(bytes.fromhex('5c772b').decode('utf-8'), lambda IIlll: IIIIII._base62_lookup(IIlll.group(0), IIlIl, lIII), lIIlI.group(bytes.fromhex('76616c').decode('utf-8')))
                    lIIll.append(lIIIl)
                llI.append(bytes.fromhex('').decode('utf-8').join(lIIll))

    def _parse_string_array(IIIIII, lI):
        IlIlI = re.sub(bytes.fromhex('27285b5e275c5c5d2a283f3a5c5c2e5b5e275c5c5d2a292a2927').decode('utf-8'), lambda IIlll: json.dumps(IIlll.group(1)), lI)
        try:
            return bytes.fromhex('').decode('utf-8').join(json.loads(IlIlI))
        except (TypeError, ValueError):
            return bytes.fromhex('').decode('utf-8')

    def _base62_lookup(IIIIII, IIlIIl, IIlIl, lIII):
        IIIlI = 0
        IlIIl = 1
        for lll in reversed(IIlIIl):
            IIII = IIlIl.find(lll)
            if IIII == -1:
                return IIlIIl
            IIIlI += IIII * IlIIl
            IlIIl *= 62
        if IIIlI < len(lIII) and lIII[IIIlI]:
            return lIII[IIIlI]
        return IIlIIl

    def _base64_decode_js(IIIIII, IIlIIl):
        if not IIlIIl:
            return bytes.fromhex('').decode('utf-8')
        try:
            if not isinstance(IIlIIl, bytes):
                IIlIIl = IIlIIl.encode(bytes.fromhex('6c6174696e2d31').decode('utf-8'))
            IIlIIl += b'=' * ((4 - len(IIlIIl) % 4) % 4)
            return base64.b64decode(IIlIIl).decode(bytes.fromhex('6c6174696e2d31').decode('utf-8'))
        except (TypeError, binascii.Error, UnicodeError):
            return bytes.fromhex('').decode('utf-8')

    def _is_likely_encrypted_payload(IIIIII, IIlIIl):
        if len(IIlIIl) < 40:
            return False
        IIll = sum((1 for lll in IIlIIl if lll.isalnum() or lll in bytes.fromhex('2b2f3d').decode('utf-8')))
        return float(IIll) / len(IIlIIl) > 0.85

    def _unmix(IIIIII, IIlIIl):
        IIIl = []
        for IIIII, lll in enumerate(IIlIIl):
            IIlI = (ord(lll) - 399756995 % (IIIII + 5) + 256) % 256
            IIIl.append(chr(IIlI))
        return bytes.fromhex('').decode('utf-8').join(IIIl)

    def _printable_ratio(IIIIII, IIlIIl):
        if not IIlIIl:
            return 0
        lIllI = sum((1 for lll in IIlIIl if lll in bytes.fromhex('0d0a09').decode('utf-8') or bytes.fromhex('20').decode('utf-8') <= lll <= bytes.fromhex('7e').decode('utf-8')))
        return float(lIllI) / len(IIlIIl)

    def _get_url(IIIIII, IIlIIl):
        IIlIIl = (IIlIIl or bytes.fromhex('').decode('utf-8')).replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8')).replace(bytes.fromhex('5c7530303236').decode('utf-8'), bytes.fromhex('26').decode('utf-8')).replace(bytes.fromhex('7530303236').decode('utf-8'), bytes.fromhex('26').decode('utf-8'))
        IlIII = re.search(bytes.fromhex('68747470733f3a2f2f5b5e5c7322277c3c3e5d2b').decode('utf-8'), IIlIIl)
        return IlIII.group(0) if IlIII else None

    def _direct_video_link(IIIIII, llll):
        IIlIII = IIIIII._unpack_first_eval(llll)
        for source in (IIlIII, llll):
            IlIII = re.search(bytes.fromhex('68747470733f3a5c5c3f2f5c5c3f2f5b5e22275c733c3e5d2b3f5c2e6d3375385b5e22275c733c3e5d2a').decode('utf-8'), source or bytes.fromhex('').decode('utf-8'), re.I)
            if IlIII:
                return IlIII.group(0).replace(bytes.fromhex('5c2f').decode('utf-8'), bytes.fromhex('2f').decode('utf-8'))
        return None

    @staticmethod
    def _first(lIlII, text, llIl=0):
        IlIII = re.search(lIlII, text or bytes.fromhex('').decode('utf-8'), llIl | re.I)
        return IlIII.group(1) if IlIII else bytes.fromhex('').decode('utf-8')
