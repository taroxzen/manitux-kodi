from __future__ import absolute_import, unicode_literals
import sys
import time
import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin
try:
    from urllib.parse import parse_qsl, quote, urlencode
except ImportError:
    from urlparse import parse_qsl
    from urllib import quote, urlencode
from manituxui import CategoryLoadTimeout, DetailWindow, ManituxUI, format_time, get_continue_items, get_favorites, load_category, open_browser, play_and_track, reset_plugin_selection
from resources.lib.site import PowerSinemaSite
ADDON_ID = bytes.fromhex('706c7567696e2e766964656f2e706f77657273696e656d61').decode('utf-8')
l = ADDON_ID + bytes.fromhex('2e736b69705f6775695f756e74696c').decode('utf-8')
ADDON = xbmcaddon.Addon(id=ADDON_ID)
HANDLE = int(sys.argv[1])
I = 20
UA = bytes.fromhex('4d6f7a696c6c612f352e30202857696e646f7773204e542031302e303b2057696e36343b2078363429204170706c655765624b69742f3533372e333620284b48544d4c2c206c696b65204765636b6f29204368726f6d652f3132302e302e302e30205361666172692f3533372e3336').decode('utf-8')
site = PowerSinemaSite(user_agent=UA)

class PowerSinemaUI(ManituxUI):
    title = bytes.fromhex('506f7765722053696e656d61').decode('utf-8')
    favorite_owner = ADDON_ID

    def __init__(IlII):
        IlII.search_query = bytes.fromhex('').decode('utf-8')
        IlII.search_results = []

    def categories(IlII):
        categories = [{bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('417261').decode('utf-8'), bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('736561726368').decode('utf-8')}]
        lII = list(enumerate(site.groups()))
        groups = [group for II, group in sorted(lII, key=lambda item: (site.group_title(item[1]).casefold() != bytes.fromhex('79656e6920656b6c656e656e6c6572').decode('utf-8'), item[0]))]
        categories.extend(({bytes.fromhex('7469746c65').decode('utf-8'): site.group_title(group), bytes.fromhex('67726f7570').decode('utf-8'): group} for group in groups))
        return categories

    def videos(IlII, category, page=1):
        if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8'):
            if int(page) <= 1 or not IlII.search_query:
                query = xbmcgui.Dialog().input(bytes.fromhex('506f7765722053696e656d6120417261').decode('utf-8'))
                IlII.search_query = query or bytes.fromhex('').decode('utf-8')
                IlII.search_results = site.search(query) if query else []
            return IlII._page(IlII.search_results, page)
        return IlII._page(site.items(category.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), page)

    def has_next_page(IlII, category, page=1, videos=None):
        items = IlII.search_results if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8') else site.items(category.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
        return int(page) * I < len(items)

    def detail(IlII, video):
        image = art_url(video.get(bytes.fromhex('6c6f676f').decode('utf-8')) or video.get(bytes.fromhex('696d616765').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
        return {bytes.fromhex('7469746c65').decode('utf-8'): video.get(bytes.fromhex('7469746c65').decode('utf-8')) or bytes.fromhex('566964656f').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): video.get(bytes.fromhex('75726c').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('696d616765').decode('utf-8'): image, bytes.fromhex('6261636b64726f70').decode('utf-8'): image, bytes.fromhex('706c6f74').decode('utf-8'): video.get(bytes.fromhex('706c6f74').decode('utf-8')) or video.get(bytes.fromhex('7261775f7469746c65').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('79656172').decode('utf-8'): video.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('74616773').decode('utf-8'): video.get(bytes.fromhex('67726f75705f7469746c65').decode('utf-8')) or site.group_title(video.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), bytes.fromhex('736f7572636573').decode('utf-8'): [{bytes.fromhex('6c6162656c').decode('utf-8'): bytes.fromhex('4f796e6174').decode('utf-8'), bytes.fromhex('6974656d').decode('utf-8'): video}]}

    def play(IlII, source, video=None):
        item = source.get(bytes.fromhex('6974656d').decode('utf-8')) or video or {}
        Illl = site.stream_url(item)
        if not Illl:
            xbmcgui.Dialog().notification(bytes.fromhex('506f7765722053696e656d61').decode('utf-8'), bytes.fromhex('4b61796e616b2062756c756e616d6164c4b1').decode('utf-8'), xbmcgui.NOTIFICATION_WARNING, 3000)
            return
        llI = xbmcgui.ListItem(path=Illl)
        llI.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): item.get(bytes.fromhex('7469746c65').decode('utf-8')) or bytes.fromhex('566964656f').decode('utf-8'), bytes.fromhex('67656e7265').decode('utf-8'): item.get(bytes.fromhex('67726f75705f7469746c65').decode('utf-8')) or site.group_title(item.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), bytes.fromhex('79656172').decode('utf-8'): int(item[bytes.fromhex('79656172').decode('utf-8')]) if str(item.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8')).isdigit() else 0, bytes.fromhex('706c6f74').decode('utf-8'): item.get(bytes.fromhex('706c6f74').decode('utf-8')) or bytes.fromhex('').decode('utf-8')})
        image = art_url(item.get(bytes.fromhex('6c6f676f').decode('utf-8')) or item.get(bytes.fromhex('696d616765').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
        if image:
            llI.setArt({bytes.fromhex('7468756d62').decode('utf-8'): image, bytes.fromhex('69636f6e').decode('utf-8'): image, bytes.fromhex('706f73746572').decode('utf-8'): image, bytes.fromhex('66616e617274').decode('utf-8'): image})
        if is_hls_stream(Illl):
            llI.setMimeType(bytes.fromhex('6170706c69636174696f6e2f766e642e6170706c652e6d70656775726c').decode('utf-8'))
            llI.setContentLookup(False)
        for key, lIII in (item.get(bytes.fromhex('6b6f64695f70726f7073').decode('utf-8')) or {}).items():
            if key and lIII:
                llI.setProperty(key, lIII)
        IIl = dict(video or item)
        IIl.setdefault(bytes.fromhex('75726c').decode('utf-8'), item.get(bytes.fromhex('75726c').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
        play_and_track(Illl, llI, ADDON_ID, IIl, item)

    def _page(IlII, items, page):
        IllI = max(int(page) - 1, 0) * I
        return [IlII._video_item(item) for item in list(items or [])[IllI:IllI + I]]

    def _video_item(IlII, item):
        IIll = dict(item or {})
        image = art_url(IIll.get(bytes.fromhex('6c6f676f').decode('utf-8')) or IIll.get(bytes.fromhex('696d616765').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
        IIll.update({bytes.fromhex('696d616765').decode('utf-8'): image, bytes.fromhex('706f73746572').decode('utf-8'): image, bytes.fromhex('7468756d62').decode('utf-8'): image, bytes.fromhex('6261636b64726f70').decode('utf-8'): image})
        return IIll

def build_url(query):
    return sys.argv[0] + bytes.fromhex('3f').decode('utf-8') + urlencode(query)

def manitux_skin_categories():
    for category in PowerSinemaUI().categories():
        if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8') or not category.get(bytes.fromhex('67726f7570').decode('utf-8')):
            continue
        llI = xbmcgui.ListItem(label=category.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
        llI.setArt({bytes.fromhex('69636f6e').decode('utf-8'): ADDON.getAddonInfo(bytes.fromhex('69636f6e').decode('utf-8')), bytes.fromhex('7468756d62').decode('utf-8'): ADDON.getAddonInfo(bytes.fromhex('69636f6e').decode('utf-8'))})
        path = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'), bytes.fromhex('67726f7570').decode('utf-8'): category[bytes.fromhex('67726f7570').decode('utf-8')], bytes.fromhex('70616765').decode('utf-8'): bytes.fromhex('31').decode('utf-8')})
        xbmcplugin.addDirectoryItem(HANDLE, path, llI, True)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('766964656f73').decode('utf-8'))

def manitux_skin_items(group, page_number=1):
    page_number = max(1, int(page_number))
    adapter = PowerSinemaUI()
    category = {bytes.fromhex('67726f7570').decode('utf-8'): group}
    try:
        items = load_category(lambda: adapter.videos(category, page_number))
    except CategoryLoadTimeout:
        reset_plugin_selection()
        items = []
    if page_number > 1:
        add_manitux_page_card(group, 1, bytes.fromhex('c4b06c6b205361796661').decode('utf-8'))
    if page_number > 2:
        add_manitux_page_card(group, page_number - 1, bytes.fromhex('c3966e63656b69205361796661').decode('utf-8'))
    IIIl = (1 if page_number > 1 else 0) + (1 if page_number > 2 else 0)
    for lIl, item in enumerate(items, IIIl):
        add_manitux_detail_card(item, lIl)
    if adapter.has_next_page(category, page_number, items):
        add_manitux_page_card(group, page_number + 1, bytes.fromhex('536f6e72616b69205361796661').decode('utf-8'))
    xbmcplugin.setContent(HANDLE, bytes.fromhex('6d6f76696573').decode('utf-8'))

def manitux_skin_search(query):
    adapter = PowerSinemaUI()
    for lIl, item in enumerate(site.search(query) if query else []):
        add_manitux_detail_card(adapter._video_item(item), lIl)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('6d6f76696573').decode('utf-8'))

def manitux_skin_favorites():
    for lIl, item in enumerate(get_favorites()):
        add_manitux_detail_card(item, lIl)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('6d6f76696573').decode('utf-8'))

def manitux_skin_continue():
    for lIl, item in enumerate(get_continue_items()):
        lI = dict(item)
        IIl = item.get(bytes.fromhex('636f6e74657874').decode('utf-8')) or {}
        lI[bytes.fromhex('79656172').decode('utf-8')] = item.get(bytes.fromhex('79656172').decode('utf-8')) or IIl.get(bytes.fromhex('79656172').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        lI[bytes.fromhex('726174696e67').decode('utf-8')] = item.get(bytes.fromhex('726174696e67').decode('utf-8')) or IIl.get(bytes.fromhex('726174696e67').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        lI[bytes.fromhex('7469746c65').decode('utf-8')] = bytes.fromhex('7b7d2020e280a220207b7d').decode('utf-8').format(item.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('566964656f').decode('utf-8')), format_time(item.get(bytes.fromhex('706f736974696f6e').decode('utf-8'))))
        add_manitux_detail_card(lI, lIl)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('6d6f76696573').decode('utf-8'))

def add_manitux_detail_card(item, lIl):
    title = item.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    image = item.get(bytes.fromhex('696d616765').decode('utf-8')) or item.get(bytes.fromhex('6c6f676f').decode('utf-8')) or bytes.fromhex('').decode('utf-8')
    plot = item.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    llI = xbmcgui.ListItem(label=title)
    llI.setArt({bytes.fromhex('7468756d62').decode('utf-8'): image, bytes.fromhex('69636f6e').decode('utf-8'): image, bytes.fromhex('706f73746572').decode('utf-8'): image, bytes.fromhex('66616e617274').decode('utf-8'): image})
    llI.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('706c6f74').decode('utf-8'): plot})
    llI.setProperty(bytes.fromhex('79656172').decode('utf-8'), str(item.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8')))
    llI.setProperty(bytes.fromhex('726174696e67').decode('utf-8'), str(item.get(bytes.fromhex('726174696e67').decode('utf-8')) or bytes.fromhex('').decode('utf-8')))
    llI.setProperty(bytes.fromhex('4973506c617961626c65').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    query = {bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f64657461696c').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): item.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('696d616765').decode('utf-8'): image, bytes.fromhex('706c6f74').decode('utf-8'): plot, bytes.fromhex('79656172').decode('utf-8'): str(item.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), bytes.fromhex('67726f7570').decode('utf-8'): item.get(bytes.fromhex('67726f7570').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('67726f75705f7469746c65').decode('utf-8'): item.get(bytes.fromhex('67726f75705f7469746c65').decode('utf-8')) or site.group_title(item.get(bytes.fromhex('67726f7570').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), bytes.fromhex('6974656d5f696e646578').decode('utf-8'): str(lIl)}
    IIII = item.get(bytes.fromhex('6f776e6572').decode('utf-8')) or ADDON_ID
    xbmcplugin.addDirectoryItem(HANDLE, bytes.fromhex('706c7567696e3a2f2f7b307d2f3f7b317d').decode('utf-8').format(IIII, urlencode(query)), llI, False)

def add_manitux_page_card(group, page_number, Il):
    llI = xbmcgui.ListItem(label=str(page_number))
    llI.setProperty(bytes.fromhex('6d616e697475785f706167655f63617264').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    llI.setProperty(bytes.fromhex('6d616e697475785f706167655f63617074696f6e').decode('utf-8'), Il)
    llI.setProperty(bytes.fromhex('4973506c617961626c65').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    path = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f70616765').decode('utf-8'), bytes.fromhex('67726f7570').decode('utf-8'): group, bytes.fromhex('70616765').decode('utf-8'): str(page_number)})
    xbmcplugin.addDirectoryItem(HANDLE, path, llI, False)

def set_skin_string(lll, lIII):
    lIII = (lIII or bytes.fromhex('').decode('utf-8')).replace(bytes.fromhex('5c').decode('utf-8'), bytes.fromhex('5c5c').decode('utf-8')).replace(bytes.fromhex('2c').decode('utf-8'), bytes.fromhex('5c2c').decode('utf-8')).replace(bytes.fromhex('29').decode('utf-8'), bytes.fromhex('5c29').decode('utf-8'))
    xbmc.executebuiltin(bytes.fromhex('536b696e2e536574537472696e67287b307d2c7b317d29').decode('utf-8').format(lll, lIII))

def manitux_skin_page(group, page_number):
    page_number = max(1, int(page_number))
    ll = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'), bytes.fromhex('67726f7570').decode('utf-8'): group, bytes.fromhex('70616765').decode('utf-8'): str(page_number)})
    set_skin_string(bytes.fromhex('4d616e697475782e4c6f6164696e67').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e43617465676f727950617468').decode('utf-8'), ll)
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e43617465676f727950616765').decode('utf-8'), str(page_number))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e50726576696f757350616765').decode('utf-8'), str(max(1, page_number - 1)))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e4e65787450616765').decode('utf-8'), str(page_number + 1))
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    xbmc.executebuiltin(bytes.fromhex('436f6e7461696e65722e52656672657368').decode('utf-8'))
    xbmc.sleep(150)
    xbmc.executebuiltin(bytes.fromhex('536574466f637573283330302c3029').decode('utf-8'))

def manitux_skin_detail(url, title, image, plot, year=bytes.fromhex('').decode('utf-8'), group=bytes.fromhex('').decode('utf-8'), group_title=bytes.fromhex('').decode('utf-8'), lIl=0):
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    Ill = DetailWindow(bytes.fromhex('6d616e6974757875695f64657461696c2e786d6c').decode('utf-8'), xbmcaddon.Addon(id=bytes.fromhex('7363726970742e6d6f64756c652e6d616e697475787569').decode('utf-8')).getAddonInfo(bytes.fromhex('70617468').decode('utf-8')), bytes.fromhex('44656661756c74').decode('utf-8'), bytes.fromhex('3130383069').decode('utf-8'), adapter=PowerSinemaUI(), video={bytes.fromhex('6661766f726974655f6f776e6572').decode('utf-8'): ADDON_ID, bytes.fromhex('7469746c65').decode('utf-8'): title or bytes.fromhex('').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): url or bytes.fromhex('').decode('utf-8'), bytes.fromhex('696d616765').decode('utf-8'): image or bytes.fromhex('').decode('utf-8'), bytes.fromhex('6c6f676f').decode('utf-8'): image or bytes.fromhex('').decode('utf-8'), bytes.fromhex('6261636b64726f70').decode('utf-8'): image or bytes.fromhex('').decode('utf-8'), bytes.fromhex('706c6f74').decode('utf-8'): plot or bytes.fromhex('').decode('utf-8'), bytes.fromhex('79656172').decode('utf-8'): year or bytes.fromhex('').decode('utf-8'), bytes.fromhex('67726f7570').decode('utf-8'): group or bytes.fromhex('').decode('utf-8'), bytes.fromhex('67726f75705f7469746c65').decode('utf-8'): group_title or site.group_title(group or bytes.fromhex('').decode('utf-8'))})
    Ill.doModal()
    del Ill
    IlI = xbmc.getInfoLabel(bytes.fromhex('536b696e2e537472696e67284d616e697475782e43757272656e74506c7567696e43617465676f72795061746829').decode('utf-8'))
    if bytes.fromhex('616374696f6e3d6d616e697475785f736b696e5f6661766f7269746573').decode('utf-8') in IlI or bytes.fromhex('616374696f6e3d6d616e697475785f736b696e5f636f6e74696e7565').decode('utf-8') in IlI:
        xbmc.executebuiltin(bytes.fromhex('436f6e7461696e65722e52656672657368').decode('utf-8'))
    xbmc.sleep(100)
    xbmc.executebuiltin(bytes.fromhex('536574466f637573283330302c7b307d2c6162736f6c75746529').decode('utf-8').format(max(0, int(lIl))))

def art_url(url):
    if not url or bytes.fromhex('7c').decode('utf-8') in url or (not url.startswith((bytes.fromhex('687474703a2f2f').decode('utf-8'), bytes.fromhex('68747470733a2f2f').decode('utf-8')))):
        return url
    return url + bytes.fromhex('7c557365722d4167656e743d').decode('utf-8') + quote(UA)

def is_hls_stream(url):
    III = (url or bytes.fromhex('').decode('utf-8')).split(bytes.fromhex('7c').decode('utf-8'), 1)[0].lower()
    return bytes.fromhex('2e6d337538').decode('utf-8') in III or bytes.fromhex('7669646d6f64792e636f6d2f76732f').decode('utf-8') in III or III.endswith(bytes.fromhex('2f6d61737465722e747874').decode('utf-8'))

def run():
    IIlI = dict(parse_qsl(sys.argv[2][1:]))
    action = IIlI.get(bytes.fromhex('616374696f6e').decode('utf-8'))
    if not action:
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        lIIl = xbmcgui.Window(10000)
        try:
            IlIl = float(lIIl.getProperty(l) or bytes.fromhex('30').decode('utf-8'))
        except ValueError:
            IlIl = 0
        if time.time() < IlIl:
            return
        lIIl.clearProperty(l)
        xbmc.executebuiltin(bytes.fromhex('52756e506c7567696e287b307d29').decode('utf-8').format(build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('677569').decode('utf-8')})))
        return
    if action == bytes.fromhex('677569').decode('utf-8'):
        open_browser(PowerSinemaUI())
        xbmcgui.Window(10000).setProperty(l, str(time.time() + 4))
        xbmc.executebuiltin(bytes.fromhex('416374697661746557696e646f7728486f6d6529').decode('utf-8'))
        return
    if action == bytes.fromhex('6d616e697475785f736b696e5f63617465676f72696573').decode('utf-8'):
        manitux_skin_categories()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'):
        manitux_skin_items(IIlI.get(bytes.fromhex('67726f7570').decode('utf-8'), bytes.fromhex('').decode('utf-8')), int(IIlI.get(bytes.fromhex('70616765').decode('utf-8'), bytes.fromhex('31').decode('utf-8'))))
    elif action == bytes.fromhex('6d616e697475785f736b696e5f736561726368').decode('utf-8'):
        manitux_skin_search(IIlI.get(bytes.fromhex('7175657279').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    elif action == bytes.fromhex('6d616e697475785f736b696e5f6661766f7269746573').decode('utf-8'):
        manitux_skin_favorites()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f636f6e74696e7565').decode('utf-8'):
        manitux_skin_continue()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f70616765').decode('utf-8'):
        manitux_skin_page(IIlI.get(bytes.fromhex('67726f7570').decode('utf-8'), bytes.fromhex('').decode('utf-8')), int(IIlI.get(bytes.fromhex('70616765').decode('utf-8'), bytes.fromhex('31').decode('utf-8'))))
        return
    elif action == bytes.fromhex('6d616e697475785f736b696e5f64657461696c').decode('utf-8'):
        manitux_skin_detail(IIlI.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('79656172').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('67726f7570').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('67726f75705f7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IIlI.get(bytes.fromhex('6974656d5f696e646578').decode('utf-8'), bytes.fromhex('30').decode('utf-8')))
        return
    xbmcplugin.endOfDirectory(HANDLE)
if __name__ == bytes.fromhex('5f5f6d61696e5f5f').decode('utf-8'):
    run()
