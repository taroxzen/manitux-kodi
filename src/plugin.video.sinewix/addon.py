from __future__ import absolute_import, unicode_literals
import os
import re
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
from resources.lib.site import SineWixSite
I = os.path.join(xbmcaddon.Addon(id=bytes.fromhex('7363726970742e6d6f64756c652e6d616e697475787569').decode('utf-8')).getAddonInfo(bytes.fromhex('70617468').decode('utf-8')), bytes.fromhex('6c6962').decode('utf-8'))
if I not in sys.path:
    sys.path.insert(0, I)
from manituxui import CategoryLoadTimeout, DetailWindow, ManituxUI, format_time, get_continue_items, get_favorites, load_category, open_browser, play_and_track, reset_plugin_selection
ADDON_ID = bytes.fromhex('706c7567696e2e766964656f2e73696e65776978').decode('utf-8')
l = ADDON_ID + bytes.fromhex('2e736b69705f6775695f756e74696c').decode('utf-8')
ADDON = xbmcaddon.Addon(id=ADDON_ID)
HANDLE = int(sys.argv[1])
UA = bytes.fromhex('45617379506c65782028416e64726f69642031343b20534d2d41353436423b2053616d73756e672047616c617879204135342035473b20747229').decode('utf-8')
site = SineWixSite(user_agent=UA)

class SineWixUI(ManituxUI):
    title = bytes.fromhex('53696e65576978').decode('utf-8')
    llI = ADDON_ID

    def categories(lIII):
        categories = [{bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('417261').decode('utf-8'), bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('736561726368').decode('utf-8')}]
        categories.extend(site.categories())
        return categories

    def videos(lIII, category, page=1):
        if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8'):
            query = xbmcgui.Dialog().input(bytes.fromhex('53696e6557697820417261').decode('utf-8'))
            return site.search(query) if query else []
        return site.get_page_items(category.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), page)

    def has_next_page(lIII, category, page=1, videos=None):
        if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8'):
            return False
        return site.has_next_page(category.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), page)

    def detail(lIII, video):
        return site.detail(video)

    def episode_detail(lIII, episode, video=None):
        return site.episode_detail(episode)

    def play(lIII, source, video=None):
        play_source_gui(source.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), video, source)

    def resume(lIII, source, video, position):
        play_source_gui(source.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), video, source, position)

def build_url(query):
    return sys.argv[0] + bytes.fromhex('3f').decode('utf-8') + urlencode(query)

def set_art(IIIl, image, backdrop=bytes.fromhex('').decode('utf-8')):
    Il = image or ADDON.getAddonInfo(bytes.fromhex('69636f6e').decode('utf-8'))
    IIIl.setArt({bytes.fromhex('7468756d62').decode('utf-8'): Il, bytes.fromhex('69636f6e').decode('utf-8'): Il, bytes.fromhex('706f73746572').decode('utf-8'): Il, bytes.fromhex('66616e617274').decode('utf-8'): backdrop or Il})

def add_directory(title, action, url=bytes.fromhex('').decode('utf-8'), image=bytes.fromhex('').decode('utf-8'), plot=bytes.fromhex('').decode('utf-8'), IlI=bytes.fromhex('').decode('utf-8')):
    IIIl = xbmcgui.ListItem(label=title)
    set_art(IIIl, image)
    IIIl.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('706c6f74').decode('utf-8'): plot})
    xbmcplugin.addDirectoryItem(HANDLE, build_url({bytes.fromhex('616374696f6e').decode('utf-8'): action, bytes.fromhex('75726c').decode('utf-8'): url, bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): IlI}), IIIl, True)

def add_video(title, action, url, image=bytes.fromhex('').decode('utf-8'), plot=bytes.fromhex('').decode('utf-8')):
    IIIl = xbmcgui.ListItem(label=title)
    set_art(IIIl, image)
    IIIl.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('706c6f74').decode('utf-8'): plot})
    IIIl.setProperty(bytes.fromhex('4973506c617961626c65').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    xbmcplugin.addDirectoryItem(HANDLE, build_url({bytes.fromhex('616374696f6e').decode('utf-8'): action, bytes.fromhex('75726c').decode('utf-8'): url}), IIIl, False)

def main_menu():
    add_directory(bytes.fromhex('417261').decode('utf-8'), bytes.fromhex('736561726368').decode('utf-8'))
    for category in site.categories():
        add_directory(category.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('6c697374').decode('utf-8'), category.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def manitux_skin_categories():
    for category in SineWixUI().categories():
        if category.get(bytes.fromhex('616374696f6e').decode('utf-8')) == bytes.fromhex('736561726368').decode('utf-8') or not category.get(bytes.fromhex('75726c').decode('utf-8')):
            continue
        IIIl = xbmcgui.ListItem(label=category.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
        IIIl.setArt({bytes.fromhex('69636f6e').decode('utf-8'): ADDON.getAddonInfo(bytes.fromhex('69636f6e').decode('utf-8')), bytes.fromhex('7468756d62').decode('utf-8'): ADDON.getAddonInfo(bytes.fromhex('69636f6e').decode('utf-8'))})
        path = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): category[bytes.fromhex('75726c').decode('utf-8')], bytes.fromhex('70616765').decode('utf-8'): bytes.fromhex('31').decode('utf-8')})
        xbmcplugin.addDirectoryItem(HANDLE, path, IIIl, True)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('766964656f73').decode('utf-8'))

def manitux_skin_items(url, page_number=1):
    page_number = max(1, int(page_number))
    adapter = SineWixUI()
    try:
        IIII = load_category(lambda: adapter.videos({bytes.fromhex('75726c').decode('utf-8'): url}, page_number))
    except CategoryLoadTimeout:
        reset_plugin_selection()
        IIII = []
    if page_number > 1:
        add_manitux_page_card(url, 1, bytes.fromhex('c4b06c6b205361796661').decode('utf-8'))
    if page_number > 2:
        add_manitux_page_card(url, page_number - 1, bytes.fromhex('c3966e63656b69205361796661').decode('utf-8'))
    IlII = (1 if page_number > 1 else 0) + (1 if page_number > 2 else 0)
    for item_index, item in enumerate(IIII, IlII):
        add_manitux_detail_card(item, item_index)
    if adapter.has_next_page({bytes.fromhex('75726c').decode('utf-8'): url}, page_number, IIII):
        add_manitux_page_card(url, page_number + 1, bytes.fromhex('536f6e72616b69205361796661').decode('utf-8'))
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def manitux_skin_search(query):
    for item_index, item in enumerate(site.search(query) if query else []):
        add_manitux_detail_card(item, item_index)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def manitux_skin_favorites():
    for item_index, item in enumerate(get_favorites()):
        add_manitux_detail_card(item, item_index)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def manitux_skin_continue():
    for item_index, item in enumerate(get_continue_items()):
        ll = dict(item)
        Ill = item.get(bytes.fromhex('636f6e74657874').decode('utf-8')) or {}
        ll[bytes.fromhex('79656172').decode('utf-8')] = item.get(bytes.fromhex('79656172').decode('utf-8')) or Ill.get(bytes.fromhex('79656172').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        ll[bytes.fromhex('726174696e67').decode('utf-8')] = item.get(bytes.fromhex('726174696e67').decode('utf-8')) or Ill.get(bytes.fromhex('726174696e67').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        ll[bytes.fromhex('7469746c65').decode('utf-8')] = bytes.fromhex('7b7d20202d20207b7d').decode('utf-8').format(item.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('566964656f').decode('utf-8')), format_time(item.get(bytes.fromhex('706f736974696f6e').decode('utf-8'))))
        add_manitux_detail_card(ll, item_index)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def add_manitux_detail_card(item, item_index):
    title = item.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    image = item.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    plot = item.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    IIIl = xbmcgui.ListItem(label=title)
    set_art(IIIl, image, item.get(bytes.fromhex('6261636b64726f70').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    IIIl.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('706c6f74').decode('utf-8'): plot})
    IIIl.setProperty(bytes.fromhex('79656172').decode('utf-8'), str(item.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8')))
    IIIl.setProperty(bytes.fromhex('726174696e67').decode('utf-8'), str(item.get(bytes.fromhex('726174696e67').decode('utf-8')) or bytes.fromhex('').decode('utf-8')))
    IIIl.setProperty(bytes.fromhex('4973506c617961626c65').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    query = {bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f64657461696c').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): item.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('696d616765').decode('utf-8'): image, bytes.fromhex('6261636b64726f70').decode('utf-8'): item.get(bytes.fromhex('6261636b64726f70').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('706c6f74').decode('utf-8'): plot, bytes.fromhex('6974656d5f696e646578').decode('utf-8'): str(item_index), bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): item.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'), bytes.fromhex('').decode('utf-8'))}
    IIll = item.get(bytes.fromhex('6f776e6572').decode('utf-8')) or ADDON_ID
    xbmcplugin.addDirectoryItem(HANDLE, bytes.fromhex('706c7567696e3a2f2f7b307d2f3f7b317d').decode('utf-8').format(IIll, urlencode(query)), IIIl, False)

def add_manitux_page_card(url, page_number, lI):
    IIIl = xbmcgui.ListItem(label=str(page_number))
    IIIl.setProperty(bytes.fromhex('6d616e697475785f706167655f63617264').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    IIIl.setProperty(bytes.fromhex('6d616e697475785f706167655f63617074696f6e').decode('utf-8'), lI)
    IIIl.setProperty(bytes.fromhex('4973506c617961626c65').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    path = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f70616765').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): url, bytes.fromhex('70616765').decode('utf-8'): str(page_number)})
    xbmcplugin.addDirectoryItem(HANDLE, path, IIIl, False)

def set_skin_string(IIlI, llII):
    llII = (llII or bytes.fromhex('').decode('utf-8')).replace(bytes.fromhex('5c').decode('utf-8'), bytes.fromhex('5c5c').decode('utf-8')).replace(bytes.fromhex('2c').decode('utf-8'), bytes.fromhex('5c2c').decode('utf-8')).replace(bytes.fromhex('29').decode('utf-8'), bytes.fromhex('5c29').decode('utf-8'))
    xbmc.executebuiltin(bytes.fromhex('536b696e2e536574537472696e67287b307d2c7b317d29').decode('utf-8').format(IIlI, llII))

def manitux_skin_page(url, page_number):
    page_number = max(1, int(page_number))
    III = build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): url, bytes.fromhex('70616765').decode('utf-8'): str(page_number)})
    set_skin_string(bytes.fromhex('4d616e697475782e4c6f6164696e67').decode('utf-8'), bytes.fromhex('74727565').decode('utf-8'))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e43617465676f727950617468').decode('utf-8'), III)
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e43617465676f727950616765').decode('utf-8'), str(page_number))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e50726576696f757350616765').decode('utf-8'), str(max(1, page_number - 1)))
    set_skin_string(bytes.fromhex('4d616e697475782e43757272656e74506c7567696e4e65787450616765').decode('utf-8'), str(page_number + 1))
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    xbmc.executebuiltin(bytes.fromhex('436f6e7461696e65722e52656672657368').decode('utf-8'))
    xbmc.sleep(150)
    xbmc.executebuiltin(bytes.fromhex('536574466f637573283330302c3029').decode('utf-8'))

def manitux_skin_detail(url, title, image, plot, item_index=0, IlI=bytes.fromhex('').decode('utf-8'), backdrop=bytes.fromhex('').decode('utf-8')):
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    lIl = DetailWindow(bytes.fromhex('6d616e6974757875695f64657461696c2e786d6c').decode('utf-8'), xbmcaddon.Addon(id=bytes.fromhex('7363726970742e6d6f64756c652e6d616e697475787569').decode('utf-8')).getAddonInfo(bytes.fromhex('70617468').decode('utf-8')), bytes.fromhex('44656661756c74').decode('utf-8'), bytes.fromhex('3130383069').decode('utf-8'), adapter=SineWixUI(), video={bytes.fromhex('6661766f726974655f6f776e6572').decode('utf-8'): ADDON_ID, bytes.fromhex('7469746c65').decode('utf-8'): title or bytes.fromhex('').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): url or bytes.fromhex('').decode('utf-8'), bytes.fromhex('6964').decode('utf-8'): url or bytes.fromhex('').decode('utf-8'), bytes.fromhex('696d616765').decode('utf-8'): image or bytes.fromhex('').decode('utf-8'), bytes.fromhex('6261636b64726f70').decode('utf-8'): backdrop or image or bytes.fromhex('').decode('utf-8'), bytes.fromhex('706c6f74').decode('utf-8'): plot or bytes.fromhex('').decode('utf-8'), bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): IlI or bytes.fromhex('').decode('utf-8')})
    lIl.doModal()
    del lIl
    lII = xbmc.getInfoLabel(bytes.fromhex('536b696e2e537472696e67284d616e697475782e43757272656e74506c7567696e43617465676f72795061746829').decode('utf-8'))
    if bytes.fromhex('616374696f6e3d6d616e697475785f736b696e5f6661766f7269746573').decode('utf-8') in lII or bytes.fromhex('616374696f6e3d6d616e697475785f736b696e5f636f6e74696e7565').decode('utf-8') in lII:
        xbmc.executebuiltin(bytes.fromhex('436f6e7461696e65722e52656672657368').decode('utf-8'))
    xbmc.sleep(100)
    xbmc.executebuiltin(bytes.fromhex('536574466f637573283330302c7b307d2c6162736f6c75746529').decode('utf-8').format(max(0, int(item_index))))

def list_page(url, page_number=1):
    IIII = site.get_page_items(url, page_number)
    for item in IIII:
        add_directory(item[bytes.fromhex('7469746c65').decode('utf-8')], bytes.fromhex('64657461696c').decode('utf-8'), item[bytes.fromhex('75726c').decode('utf-8')], item[bytes.fromhex('696d616765').decode('utf-8')], item.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), item.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    if site.has_next_page(url, page_number):
        xbmcplugin.addDirectoryItem(HANDLE, build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('6c697374').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): url, bytes.fromhex('70616765').decode('utf-8'): str(int(page_number) + 1)}), xbmcgui.ListItem(label=bytes.fromhex('536f6e72616b69205361796661').decode('utf-8')), True)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def search():
    query = xbmcgui.Dialog().input(bytes.fromhex('53696e6557697820417261').decode('utf-8'))
    if query:
        for item in site.search(query):
            add_directory(item[bytes.fromhex('7469746c65').decode('utf-8')], bytes.fromhex('64657461696c').decode('utf-8'), item[bytes.fromhex('75726c').decode('utf-8')], item[bytes.fromhex('696d616765').decode('utf-8')], item.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), item.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def detail(url, IlI=bytes.fromhex('').decode('utf-8')):
    lll = site.detail({bytes.fromhex('75726c').decode('utf-8'): url, bytes.fromhex('6964').decode('utf-8'): url, bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): IlI})
    for episode in lll.get(bytes.fromhex('657069736f646573').decode('utf-8'), []):
        add_directory(episode.get(bytes.fromhex('7469746c65').decode('utf-8')) or bytes.fromhex('42c3b66cc3bc6d').decode('utf-8'), bytes.fromhex('64657461696c').decode('utf-8'), episode.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), episode.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8')), episode.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('657069736f6465').decode('utf-8'))
    for source in lll.get(bytes.fromhex('736f7572636573').decode('utf-8'), []):
        add_video(source.get(bytes.fromhex('6c6162656c').decode('utf-8')) or bytes.fromhex('4f796e6174').decode('utf-8'), bytes.fromhex('706c61795f736f75726365').decode('utf-8'), source.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')), lll.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8')), lll.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    if not lll.get(bytes.fromhex('736f7572636573').decode('utf-8')) and (not lll.get(bytes.fromhex('657069736f646573').decode('utf-8'))):
        xbmcgui.Dialog().notification(bytes.fromhex('53696e65576978').decode('utf-8'), bytes.fromhex('4b61796e616b20766579612062c3b66cc3bc6d2062756c756e616d6164c4b1').decode('utf-8'), xbmcgui.NOTIFICATION_WARNING, 3000)
    xbmcplugin.setContent(HANDLE, bytes.fromhex('747673686f7773').decode('utf-8'))

def play_source(url):
    lIlI, lIll = site.resolve_source(url)
    if not lIlI:
        xbmcgui.Dialog().notification(bytes.fromhex('53696e65576978').decode('utf-8'), bytes.fromhex('4b61796e616b20c3a7c3b67ac3bc6d6c656e656d656469').decode('utf-8'), xbmcgui.NOTIFICATION_WARNING, 3000)
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    IIIl = xbmcgui.ListItem(path=lIlI)
    prepare_stream_item(IIIl, lIlI, lIll)
    xbmcplugin.setResolvedUrl(HANDLE, True, IIIl)

def play_source_gui(url, IllI=None, source=None, Illl=0):
    lIlI, lIll = site.resolve_source(url)
    if not lIlI:
        xbmcgui.Dialog().notification(bytes.fromhex('53696e65576978').decode('utf-8'), bytes.fromhex('4b61796e616b20c3a7c3b67ac3bc6d6c656e656d656469').decode('utf-8'), xbmcgui.NOTIFICATION_WARNING, 3000)
        return False
    IIIl = xbmcgui.ListItem(path=lIlI)
    prepare_stream_item(IIIl, lIlI, lIll)
    lll = dict(IllI or source or {})
    IIIl.setInfo(bytes.fromhex('766964656f').decode('utf-8'), {bytes.fromhex('7469746c65').decode('utf-8'): lll.get(bytes.fromhex('7469746c65').decode('utf-8')) or bytes.fromhex('566964656f').decode('utf-8'), bytes.fromhex('706c6f74').decode('utf-8'): lll.get(bytes.fromhex('706c6f74').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('79656172').decode('utf-8'): int(lll.get(bytes.fromhex('79656172').decode('utf-8'))) if str(lll.get(bytes.fromhex('79656172').decode('utf-8')) or bytes.fromhex('').decode('utf-8')).isdigit() else 0})
    image = lll.get(bytes.fromhex('696d616765').decode('utf-8')) or bytes.fromhex('').decode('utf-8')
    if image:
        set_art(IIIl, image, lll.get(bytes.fromhex('6261636b64726f70').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    if IllI:
        play_and_track(lIlI, IIIl, ADDON_ID, IllI, source or {}, Illl)
    else:
        xbmc.Player().play(lIlI, IIIl)
    return True

def prepare_stream_item(IIIl, lIlI, lIll=None):
    if is_hls_stream(lIlI):
        IIIl.setMimeType(bytes.fromhex('6170706c69636174696f6e2f766e642e6170706c652e6d70656775726c').decode('utf-8'))
        IIIl.setContentLookup(False)
        if has_addon(bytes.fromhex('696e70757473747265616d2e6164617074697665').decode('utf-8')):
            IIIl.setProperty(bytes.fromhex('696e70757473747265616d').decode('utf-8'), bytes.fromhex('696e70757473747265616d2e6164617074697665').decode('utf-8'))
    if lIll:
        IIIl.setSubtitles(lIll)

def is_hls_stream(url):
    IIl = (url or bytes.fromhex('').decode('utf-8')).split(bytes.fromhex('7c').decode('utf-8'), 1)[0]
    return bool(re.search(bytes.fromhex('283f3a5c2e6d3375387c2f686c732f7c2f706c61796c6973742f29283f3a5b3f235d2e2a293f24').decode('utf-8'), IIl, re.I))

def has_addon(II):
    try:
        xbmcaddon.Addon(id=II)
        return True
    except Exception:
        return False

def run():
    IlIl = dict(parse_qsl(sys.argv[2][1:]))
    action = IlIl.get(bytes.fromhex('616374696f6e').decode('utf-8'))
    url = IlIl.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
    page_number = int(IlIl.get(bytes.fromhex('70616765').decode('utf-8'), bytes.fromhex('31').decode('utf-8')))
    if not action:
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        llIl = xbmcgui.Window(10000)
        try:
            lIIl = float(llIl.getProperty(l) or bytes.fromhex('30').decode('utf-8'))
        except ValueError:
            lIIl = 0
        if time.time() < lIIl:
            return
        llIl.clearProperty(l)
        xbmc.executebuiltin(bytes.fromhex('52756e506c7567696e287b307d29').decode('utf-8').format(build_url({bytes.fromhex('616374696f6e').decode('utf-8'): bytes.fromhex('677569').decode('utf-8')})))
        return
    elif action == bytes.fromhex('677569').decode('utf-8'):
        open_browser(SineWixUI())
        xbmcgui.Window(10000).setProperty(l, str(time.time() + 4))
        xbmc.executebuiltin(bytes.fromhex('416374697661746557696e646f7728486f6d6529').decode('utf-8'))
        return
    elif action == bytes.fromhex('636c6173736963').decode('utf-8'):
        main_menu()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f63617465676f72696573').decode('utf-8'):
        manitux_skin_categories()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f6974656d73').decode('utf-8'):
        manitux_skin_items(url, page_number)
    elif action == bytes.fromhex('6d616e697475785f736b696e5f736561726368').decode('utf-8'):
        manitux_skin_search(IlIl.get(bytes.fromhex('7175657279').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    elif action == bytes.fromhex('6d616e697475785f736b696e5f6661766f7269746573').decode('utf-8'):
        manitux_skin_favorites()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f636f6e74696e7565').decode('utf-8'):
        manitux_skin_continue()
    elif action == bytes.fromhex('6d616e697475785f736b696e5f70616765').decode('utf-8'):
        manitux_skin_page(url, page_number)
        return
    elif action == bytes.fromhex('6d616e697475785f736b696e5f64657461696c').decode('utf-8'):
        manitux_skin_detail(url, IlIl.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IlIl.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IlIl.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IlIl.get(bytes.fromhex('6974656d5f696e646578').decode('utf-8'), bytes.fromhex('30').decode('utf-8')), IlIl.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'), bytes.fromhex('').decode('utf-8')), IlIl.get(bytes.fromhex('6261636b64726f70').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
        return
    elif action == bytes.fromhex('6c697374').decode('utf-8'):
        list_page(url, page_number)
    elif action == bytes.fromhex('736561726368').decode('utf-8'):
        search()
    elif action == bytes.fromhex('64657461696c').decode('utf-8'):
        detail(url, IlIl.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
    elif action == bytes.fromhex('706c61795f736f75726365').decode('utf-8'):
        play_source(url)
    xbmcplugin.endOfDirectory(HANDLE)
if __name__ == bytes.fromhex('5f5f6d61696e5f5f').decode('utf-8'):
    run()
