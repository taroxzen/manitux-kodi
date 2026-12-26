from __future__ import absolute_import, unicode_literals
import base64
import hashlib
import html
import json
import re
try:
    from urllib.parse import urljoin
except ImportError:
    from urlparse import urljoin


def categories(base_url):
    base_url = base_url.rstrip('/')
    return [
        ('4K', base_url + '/4k-filmler-izle'),
        ('1080p', base_url + '/1080p-filmler-hd-izle'),
        ('IMDB Puanı', base_url + '/imdb-puani-yuksek-filmler'),
        ('Türkçe Dublaj', base_url + '/filmizle/turkce-dublaj-filmler-izle'),
        ('Türkçe Altyazılı', base_url + '/filmizle/turkce-altyazili-filmler-izle'),
        ('Aile', base_url + '/filmizle/aile-filmleri-izle'),
        ('Aksiyon', base_url + '/filmizle/aksiyon-filmleri-izle'),
        ('Animasyon', base_url + '/filmizle/animasyon-filmleri-izle'),
        ('Belgesel', base_url + '/filmizle/belgesel-filmleri-izle'),
        ('Bilim-Kurgu', base_url + '/filmizle/bilim-kurgu-filmleri-izle'),
        ('Blu Ray', base_url + '/filmizle/bluray-filmler-izle'),
        ('Çizgi Film', base_url + '/filmizle/cizgi-filmler-izle'),
        ('Dram', base_url + '/filmizle/dram-filmleri-izle'),
        ('Fantastik', base_url + '/filmizle/fantastik-filmleri-izle'),
        ('Gerilim', base_url + '/filmizle/gerilim-filmleri-hd-izle'),
        ('Gizem', base_url + '/filmizle/gizem-filmleri-izle'),
        ('Hint Filmleri', base_url + '/filmizle/hint-filmleri-izle'),
        ('Komedi', base_url + '/filmizle/komedi-filmleri-hd-izle'),
        ('Korku', base_url + '/filmizle/korku-filmleri-izle'),
        ('Macera', base_url + '/filmizle/macera-filmleri-izle'),
        ('Müzikal', base_url + '/filmizle/muzikal-filmleri-izle'),
        ('Polisiye', base_url + '/filmizle/polisiye-filmleri-izle'),
        ('Psikolojik', base_url + '/filmizle/psikolojik-filmleri-izle'),
        ('Romantik', base_url + '/filmizle/romantik-filmler-hd-izle'),
        ('Savaş', base_url + '/filmizle/savas-filmleri-izle'),
        ('Suç', base_url + '/filmizle/suc-filmleri-izle'),
        ('Tarih', base_url + '/filmizle/tarih-filmleri-izle'),
        ('Western', base_url + '/filmizle/western-filmler-hd-izle-2'),
        ('Yerli Filmler', base_url + '/filmizle/yerli-filmler-izle'),
    ]


def page_url(url, page_number):
    page_number = int(page_number)
    if '[pageNumber]' in url:
        return url.replace('[pageNumber]', str(page_number))
    clean = url.rstrip('/')
    if page_number <= 1:
        return clean
    return clean + '/' + str(page_number)


def parse_page_items(page, base_url, category=''):
    items = []
    seen = set()
    for card in re.findall(r'<article\b[^>]*class=["\'][^"\']*\bmovie_box\b[^"\']*["\'][^>]*>.*?</article>', page or '', re.S | re.I):
        a_tag = _first(r'<a\b[^>]*href=["\'][^"\']+["\'][^>]*>', card, re.S)
        href = _attr(a_tag, 'href')
        title = _clean_text(_first(r'<h2\b[^>]*>(.*?)</h2>', card, re.S)) or _clean_title(_attr(a_tag, 'title'))
        img = _extract_image(card, base_url)
        rating = _clean_text(_first(r'<span\b[^>]*class=["\'][^"\']*\bimdb\b[^"\']*["\'][^>]*>(.*?)</span>', card, re.S))
        year = _first(r'\b((?:19|20)\d{2})\b', _first(r'<section\b[^>]*class=["\'][^"\']*\binfo\b[^"\']*["\'][^>]*>(.*?)</section>', card, re.S))
        if not title or not href:
            continue
        url = fix_url(href, base_url)
        if url in seen:
            continue
        seen.add(url)
        items.append({
            'category': category,
            'title': _clean_title(title),
            'url': url,
            'image': img,
            'plot': '',
            'rating': rating,
            'year': year,
        })
    return items


def parse_media_info(page, url, base_url):
    ld = _extract_movie_ld(page)
    title = _clean_title(ld.get('name') or _clean_text(_first(r'<h1\b[^>]*>(.*?)</h1>', page, re.S)) or _meta(page, 'property', 'og:title'))
    image = fix_url(ld.get('image') or _meta(page, 'property', 'og:image'), base_url)
    plot = _clean_text(ld.get('description') or _meta(page, 'property', 'og:description') or _meta(page, 'name', 'description'))
    year = _first(r'\b((?:19|20)\d{2})\b', str(ld.get('dateCreated') or ld.get('datePublished') or ''))
    rating = ''
    agg = ld.get('aggregateRating')
    if isinstance(agg, dict) and agg.get('ratingValue'):
        rating = str(agg.get('ratingValue'))
    actors = ''
    if isinstance(ld.get('actor'), list):
        actors = ', '.join(dict.fromkeys(_clean_text(a.get('name', '')) for a in ld['actor'] if isinstance(a, dict) and a.get('name')))
    tags = ''
    if isinstance(ld.get('genre'), list):
        tags = ', '.join(dict.fromkeys(_clean_text(str(g)) for g in ld['genre'] if g))
    elif isinstance(ld.get('genre'), str):
        tags = _clean_text(ld['genre'])

    csrf_tag = _first(r'<meta\b[^>]*name=["\']csrf-token["\'][^>]*>', page, re.S)
    csrf_token = _attr(csrf_tag, 'content')

    player_tag = _first(r'<div\b[^>]*id=["\']f_player["\'][^>]*>', page, re.S)
    data_k_raw = _attr(player_tag, 'data-k')
    player_sources = []
    sources = []
    if data_k_raw:
        try:
            k_list = json.loads(data_k_raw)
            if isinstance(k_list, list):
                for idx, entry in enumerate(k_list, 1):
                    if not isinstance(entry, dict):
                        continue
                    if entry.get('y'):
                        sources.append({
                            'label': 'Fragman',
                            'url': 'https://www.youtube.com/embed/' + str(entry['y']),
                            'referer': url,
                            'is_trailer': True,
                        })
                    elif entry.get('i') is not None and entry.get('s'):
                        player_sources.append({
                            'i': entry['i'],
                            's': entry['s'],
                            'label': 'Kaynak {}'.format(idx),
                        })
        except Exception:
            pass

    return {
        'title': title,
        'url': url,
        'image': image,
        'backdrop': image,
        'plot': plot,
        'rating': rating,
        'year': year,
        'actors': actors,
        'tags': tags,
        'csrf_token': csrf_token,
        'sources': sources,
        'player_sources': player_sources,
    }


def parse_beplayer(page):
    m = re.search(r"bePlayer\(\s*'([^']+)'\s*,\s*'([^']+)'", page or '')
    if not m:
        return None
    passphrase = m.group(1)
    payload_str = m.group(2).replace('\\/', '/')
    try:
        payload = json.loads(payload_str)
    except Exception:
        return None
    decrypted = decrypt_cryptojs_aes(passphrase, payload)
    if not decrypted:
        return None
    try:
        return json.loads(decrypted)
    except Exception:
        return None


def decrypt_cryptojs_aes(passphrase, payload):
    if not isinstance(payload, dict) or not payload.get('ct') or not payload.get('iv') or not payload.get('s'):
        return ''
    ct = base64.b64decode(payload['ct'])
    iv = bytes.fromhex(payload['iv'])
    salt = bytes.fromhex(payload['s'])
    pw = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    key = _evp_kdf(pw, salt, 32)
    pt = _aes_cbc_decrypt(key, iv, ct)
    if not pt:
        return ''
    pad = pt[-1]
    if 1 <= pad <= 16:
        pt = pt[:-pad]
    return pt.decode('utf-8', 'ignore')


def _evp_kdf(password, salt, key_len=32):
    d = b''
    d_i = b''
    while len(d) < key_len:
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_len]


def _aes_cbc_decrypt(key, iv, ct):
    try:
        from Crypto.Cipher import AES
        return AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    except Exception:
        pass
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        return dec.update(ct) + dec.finalize()
    except Exception:
        pass
    return _pure_aes256_cbc_decrypt(key, iv, ct)


# Pure-Python AES-256-CBC fallback for Kodi builds without pycryptodome/cryptography
_SBOX = (
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
)
_INV_SBOX = tuple(_SBOX.index(i) for i in range(256))
_RCON = (0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80)


def _gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p


def _expand_key_256(key):
    w = [list(key[i:i + 4]) for i in range(0, 32, 4)]
    for i in range(8, 60):
        t = list(w[i - 1])
        if i % 8 == 0:
            t = [_SBOX[t[1]] ^ _RCON[i // 8], _SBOX[t[2]], _SBOX[t[3]], _SBOX[t[0]]]
        elif i % 8 == 4:
            t = [_SBOX[b] for b in t]
        w.append([w[i - 8][j] ^ t[j] for j in range(4)])
    return [w[r * 4:(r + 1) * 4] for r in range(15)]


def _decrypt_block(block, rkeys):
    s = [[block[r + 4 * c] for c in range(4)] for r in range(4)]
    rk = rkeys[14]
    for r in range(4):
        for c in range(4):
            s[r][c] ^= rk[c][r]
    for rnd in range(13, -1, -1):
        # InvShiftRows
        s[1] = s[1][3:] + s[1][:3]
        s[2] = s[2][2:] + s[2][:2]
        s[3] = s[3][1:] + s[3][:1]
        # InvSubBytes + AddRoundKey
        rk = rkeys[rnd]
        for r in range(4):
            for c in range(4):
                s[r][c] = _INV_SBOX[s[r][c]] ^ rk[c][r]
        if rnd > 0:
            # InvMixColumns
            for c in range(4):
                a0, a1, a2, a3 = s[0][c], s[1][c], s[2][c], s[3][c]
                s[0][c] = _gmul(a0, 14) ^ _gmul(a1, 11) ^ _gmul(a2, 13) ^ _gmul(a3, 9)
                s[1][c] = _gmul(a0, 9) ^ _gmul(a1, 14) ^ _gmul(a2, 11) ^ _gmul(a3, 13)
                s[2][c] = _gmul(a0, 13) ^ _gmul(a1, 9) ^ _gmul(a2, 14) ^ _gmul(a3, 11)
                s[3][c] = _gmul(a0, 11) ^ _gmul(a1, 13) ^ _gmul(a2, 9) ^ _gmul(a3, 14)
    return bytes(s[r][c] for c in range(4) for r in range(4))


def _pure_aes256_cbc_decrypt(key, iv, ct):
    if len(key) != 32 or len(iv) != 16 or len(ct) % 16 != 0:
        return b''
    rkeys = _expand_key_256(key)
    out = bytearray()
    prev = iv
    for i in range(0, len(ct), 16):
        blk = ct[i:i + 16]
        dec = _decrypt_block(blk, rkeys)
        out.extend(dec[j] ^ prev[j] for j in range(16))
        prev = blk
    return bytes(out)


def fix_url(url, base_url):
    if not url:
        return ''
    return urljoin(base_url.rstrip('/') + '/', html.unescape(url).strip())


def _extract_movie_ld(page):
    for raw in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page or '', re.S | re.I):
        try:
            data = json.loads(raw.strip())
        except Exception:
            continue
        if isinstance(data, dict) and data.get('@type') == 'Movie':
            return data
    return {}


def _extract_image(block, base_url):
    img = _first(r'<img\b[^>]*>', block or '', re.S)
    src = _attr(img, 'data-src') or _attr(img, 'src')
    if src and not src.lower().startswith('data:image'):
        return fix_url(src, base_url)
    return ''


def _meta(page, attr_name, attr_val):
    tag = _first(r'<meta\b[^>]*\b{0}=["\']{1}["\'][^>]*>'.format(re.escape(attr_name), re.escape(attr_val)), page or '', re.S)
    return _attr(tag, 'content')


def _clean_title(text):
    return re.sub(r'\s+izle\s*$', '', _clean_text(text), flags=re.I).strip()


def _attr(tag, name):
    if not tag:
        return ''
    m = re.search(r'\b{0}=["\']([^"\']*)["\']'.format(re.escape(name)), tag, re.I)
    return html.unescape(m.group(1)) if m else ''


def _first(pattern, text, flags=0):
    m = re.search(pattern, text or '', flags | re.I)
    if not m:
        return ''
    return m.group(1) if m.lastindex else m.group(0)


def _clean_text(text):
    text = re.sub(r'<svg.*?</svg>', ' ', text or '', flags=re.S | re.I)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = html.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()
