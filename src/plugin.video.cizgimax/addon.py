# -*- coding: utf-8 -*-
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

from resources.lib.site import CizgimaxSite

MANITUXUI_LIB = os.path.join(
    xbmcaddon.Addon(id="script.module.manituxui").getAddonInfo("path"),
    "lib",
)
if MANITUXUI_LIB not in sys.path:
    sys.path.insert(0, MANITUXUI_LIB)

from manituxui import (
    CategoryLoadTimeout,
    DetailWindow,
    ManituxUI,
    format_time,
    get_continue_items,
    get_favorites,
    load_category,
    open_browser,
    play_and_track,
    reset_plugin_selection,
)

ADDON_ID = "plugin.video.cizgimax"
SKIP_GUI_UNTIL_PROP = ADDON_ID + ".skip_gui_until"
ADDON = xbmcaddon.Addon(id=ADDON_ID)
HANDLE = int(sys.argv[1])
BASE_URL = (ADDON.getSetting("base_url") or "https://cizgimax.online").rstrip("/")
UA = (
    ADDON.getSetting("user_agent")
    or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
)

site = CizgimaxSite(BASE_URL, UA)


class CizgimaxUI(ManituxUI):
    title = "Cizgimax"
    favorite_owner = ADDON_ID

    def categories(self):
        categories = [{"title": "Ara", "action": "search"}]
        for title, url in site.categories():
            categories.append({"title": title, "url": url})
        return categories

    def videos(self, category, page=1):
        if category.get("action") == "search":
            query = xbmcgui.Dialog().input("Cizgimax Ara")
            return [self._art_item(item) for item in site.search(query)] if query else []
        return [self._art_item(item) for item in site.get_page_items(category["url"], page)]

    def _art_item(self, item):
        copied = dict(item)
        copied["image"] = art_url(
            copied.get("image", ""),
            copied.get("url") or (BASE_URL + "/"),
        )
        return copied

    def detail(self, video):
        page_url = video["url"]
        info = site.detail(page_url)
        image = art_url(info.get("image") or video.get("image", ""), page_url)
        plot = info.get("plot") or video.get("plot", "")

        sources = []
        for source in info.get("sources", []):
            sources.append({
                "label": source.get("label") or "Oynat",
                "url": source.get("url", ""),
                "referer": source.get("referer") or page_url,
                "is_trailer": source.get("is_trailer", False),
            })

        episodes = []
        for episode in info.get("episodes", []):
            episodes.append({
                "title": episode.get("title") or "Bölüm",
                "url": episode.get("url", ""),
                "image": art_url(
                    episode.get("image") or image,
                    episode.get("url") or page_url,
                ),
                "plot": plot,
            })

        return {
            "title": info.get("title") or video.get("title", ""),
            "url": page_url,
            "image": image,
            "backdrop": art_url(
                info.get("backdrop") or info.get("fanart") or image,
                page_url,
            ),
            "plot": plot,
            "year": info.get("year", ""),
            "country": info.get("country", ""),
            "duration": info.get("duration", ""),
            "rating": info.get("rating", ""),
            "tags": info.get("tags", ""),
            "actors": info.get("actors", ""),
            "episodes": episodes,
            "sources": sources,
        }

    def episode_detail(self, episode, video=None):
        return self.detail(episode)

    def play(self, source, video=None):
        if source.get("is_trailer"):
            play_youtube_gui(source.get("url", ""))
        else:
            play_source_gui(
                source.get("url", ""),
                source.get("referer"),
                source.get("label", ""),
                video,
                source,
            )

    def resume(self, source, video, position):
        play_source_gui(
            source.get("url", ""),
            source.get("referer"),
            source.get("label", ""),
            video,
            source,
            position,
        )


def build_url(query):
    return sys.argv[0] + "?" + urlencode(query)


def art_url(url, referer=None):
    if not url or "|" in url or not url.startswith(("http://", "https://")):
        return url
    headers = ["User-Agent=" + quote(UA)]
    headers.append("Referer=" + quote(referer or (BASE_URL + "/")))
    return url + "|" + "&".join(headers)


def set_art(list_item, image, referer=None):
    image = art_url(image, referer)
    list_item.setArt({
        "thumb": image,
        "icon": image,
        "poster": image,
        "fanart": image,
    })


def add_directory(title, action, url="", image="", plot=""):
    list_item = xbmcgui.ListItem(label=title)
    set_art(list_item, image, url or (BASE_URL + "/"))
    list_item.setInfo("video", {"title": title, "plot": plot})
    xbmcplugin.addDirectoryItem(
        HANDLE,
        build_url({"action": action, "url": url}),
        list_item,
        True,
    )


def add_video(title, action, url, image="", plot="", extra=None):
    query = {"action": action, "url": url}
    if extra:
        query.update(extra)
    list_item = xbmcgui.ListItem(label=title)
    set_art(
        list_item,
        image,
        extra.get("referer") if extra else (BASE_URL + "/"),
    )
    list_item.setInfo("video", {"title": title, "plot": plot})
    list_item.setProperty("IsPlayable", "true")
    xbmcplugin.addDirectoryItem(HANDLE, build_url(query), list_item, False)


def main_menu():
    add_directory("Ara", "search")
    for title, url in site.categories():
        add_directory(title, "list", url)
    xbmcplugin.setContent(HANDLE, "tvshows")


def manitux_skin_categories():
    for category in CizgimaxUI().categories():
        if category.get("action") == "search" or not category.get("url"):
            continue
        list_item = xbmcgui.ListItem(label=category.get("title", ""))
        icon = ADDON.getAddonInfo("icon")
        list_item.setArt({"icon": icon, "thumb": icon})
        path = build_url({
            "action": "manitux_skin_items",
            "url": category["url"],
            "page": "1",
        })
        xbmcplugin.addDirectoryItem(HANDLE, path, list_item, True)
    xbmcplugin.setContent(HANDLE, "videos")


def manitux_skin_items(url, page_number=1):
    page_number = max(1, int(page_number))
    adapter = CizgimaxUI()
    try:
        items = load_category(lambda: adapter.videos({"url": url}, page_number))
    except CategoryLoadTimeout:
        reset_plugin_selection()
        items = []

    if page_number > 1:
        add_manitux_page_card(url, 1, "İlk Sayfa")
    if page_number > 2:
        add_manitux_page_card(url, page_number - 1, "Önceki Sayfa")

    offset = (1 if page_number > 1 else 0) + (1 if page_number > 2 else 0)
    for index, item in enumerate(items, offset):
        add_manitux_detail_card(item, index)

    if items:
        add_manitux_page_card(url, page_number + 1, "Sonraki Sayfa")

    xbmcplugin.setContent(HANDLE, "tvshows")


def manitux_skin_search(query):
    adapter = CizgimaxUI()
    for index, item in enumerate(site.search(query) if query else []):
        add_manitux_detail_card(adapter._art_item(item), index)
    xbmcplugin.setContent(HANDLE, "tvshows")


def manitux_skin_favorites():
    for index, item in enumerate(get_favorites()):
        add_manitux_detail_card(item, index)
    xbmcplugin.setContent(HANDLE, "tvshows")


def manitux_skin_continue():
    for index, item in enumerate(get_continue_items()):
        entry = dict(item)
        context = item.get("context") or {}
        entry["year"] = item.get("year") or context.get("year", "")
        entry["rating"] = item.get("rating") or context.get("rating", "")
        entry["title"] = "{}  •  {}".format(
            item.get("title", "Video"),
            format_time(item.get("position")),
        )
        add_manitux_detail_card(entry, index)
    xbmcplugin.setContent(HANDLE, "tvshows")


def add_manitux_detail_card(item, index):
    title = item.get("title", "")
    image = item.get("image", "")
    plot = item.get("plot", "")
    list_item = xbmcgui.ListItem(label=title)
    list_item.setArt({
        "thumb": image,
        "icon": image,
        "poster": image,
        "fanart": item.get("backdrop") or image,
    })
    list_item.setInfo("video", {"title": title, "plot": plot})
    list_item.setProperty("year", str(item.get("year") or ""))
    list_item.setProperty("rating", str(item.get("rating") or ""))
    list_item.setProperty("IsPlayable", "true")
    query = {
        "action": "manitux_skin_detail",
        "url": item.get("url", ""),
        "title": title,
        "image": image,
        "plot": plot,
        "item_index": str(index),
    }
    owner = item.get("owner") or ADDON_ID
    path = "plugin://{0}/?{1}".format(owner, urlencode(query))
    xbmcplugin.addDirectoryItem(HANDLE, path, list_item, False)


def add_manitux_page_card(url, page_number, caption):
    list_item = xbmcgui.ListItem(label=str(page_number))
    list_item.setProperty("manitux_page_card", "true")
    list_item.setProperty("manitux_page_caption", caption)
    list_item.setProperty("IsPlayable", "true")
    path = build_url({
        "action": "manitux_skin_page",
        "url": url,
        "page": str(page_number),
    })
    xbmcplugin.addDirectoryItem(HANDLE, path, list_item, False)


def set_skin_string(key, value):
    escaped = (
        (value or "")
        .replace("\\", "\\\\")
        .replace(",", "\\,")
        .replace(")", "\\)")
    )
    xbmc.executebuiltin("Skin.SetString({0},{1})".format(key, escaped))


def manitux_skin_page(url, page_number):
    page_number = max(1, int(page_number))
    target_path = build_url({
        "action": "manitux_skin_items",
        "url": url,
        "page": str(page_number),
    })
    set_skin_string("Manitux.Loading", "true")
    set_skin_string("Manitux.CurrentPluginCategoryPath", target_path)
    set_skin_string("Manitux.CurrentPluginCategoryPage", str(page_number))
    set_skin_string("Manitux.CurrentPluginPreviousPage", str(max(1, page_number - 1)))
    set_skin_string("Manitux.CurrentPluginNextPage", str(page_number + 1))
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    xbmc.executebuiltin("Container.Refresh")
    xbmc.sleep(150)
    xbmc.executebuiltin("SetFocus(300,0)")


def manitux_skin_detail(url, title, image, plot, item_index=0):
    xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
    window = DetailWindow(
        "manituxui_detail.xml",
        xbmcaddon.Addon(id="script.module.manituxui").getAddonInfo("path"),
        "Default",
        "1080i",
        adapter=CizgimaxUI(),
        video={
            "favorite_owner": ADDON_ID,
            "title": title or "",
            "url": url or "",
            "image": image or "",
            "backdrop": image or "",
            "plot": plot or "",
        },
    )
    window.doModal()
    del window

    current_path = xbmc.getInfoLabel("Skin.String(Manitux.CurrentPluginCategoryPath)")
    if (
        "action=manitux_skin_favorites" in current_path
        or "action=manitux_skin_continue" in current_path
    ):
        xbmc.executebuiltin("Container.Refresh")
    xbmc.sleep(100)
    xbmc.executebuiltin(
        "SetFocus(300,{0},absolute)".format(max(0, int(item_index)))
    )


def list_page(url, page_number=1):
    items = site.get_page_items(url, page_number)
    for item in items:
        add_directory(
            item["title"],
            "detail",
            item["url"],
            item["image"],
            item["plot"],
        )
    if items:
        xbmcplugin.addDirectoryItem(
            HANDLE,
            build_url({
                "action": "list",
                "url": url,
                "page": str(int(page_number) + 1),
            }),
            xbmcgui.ListItem(label="Sonraki Sayfa"),
            True,
        )
    xbmcplugin.setContent(HANDLE, "tvshows")


def search():
    query = xbmcgui.Dialog().input("Cizgimax Ara")
    if query:
        for item in site.search(query):
            add_directory(
                item["title"],
                "detail",
                item["url"],
                item["image"],
                item.get("plot", ""),
            )
        xbmcplugin.setContent(HANDLE, "tvshows")


def detail(url):
    info = site.detail(url)
    sources = info.get("sources", [])
    episodes = info.get("episodes", [])
    playable_sources = (
        sources
        if not episodes
        else [s for s in sources if s.get("is_trailer")]
    )
    for source in playable_sources:
        add_video(
            source["label"],
            "play_youtube" if source.get("is_trailer") else "play_source",
            source["url"],
            info.get("image", ""),
            info.get("plot", ""),
            {
                "referer": source.get("referer") or url,
                "label": source["label"],
            },
        )
    if episodes:
        for episode in episodes:
            add_directory(
                episode.get("title") or "Bölüm",
                "detail",
                episode["url"],
                episode.get("image") or info.get("image", ""),
                info.get("plot", ""),
            )
    if not sources and not episodes:
        xbmcgui.Dialog().notification(
            "Cizgimax",
            "Kaynak veya bolum bulunamadi",
            xbmcgui.NOTIFICATION_WARNING,
            3000,
        )
    xbmcplugin.setContent(HANDLE, "tvshows")


def youtube_plugin_url(url):
    video_id = ""
    for pattern in (
        r"(?:youtube\.com/embed/|youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{6,})",
        r"[?&]v=([A-Za-z0-9_-]{6,})",
    ):
        match = re.search(pattern, url or "", re.I)
        if match:
            video_id = match.group(1)
            break
    if not video_id:
        return ""
    return "plugin://plugin.video.youtube/play/?video_id=" + video_id


def play_youtube(url):
    plugin_url = youtube_plugin_url(url)
    if not plugin_url:
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    try:
        xbmcaddon.Addon(id="plugin.video.youtube")
    except Exception:
        xbmcgui.Dialog().notification(
            "YouTube",
            "plugin.video.youtube gerekli",
            xbmcgui.NOTIFICATION_WARNING,
            3000,
        )
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    xbmcplugin.setResolvedUrl(HANDLE, True, xbmcgui.ListItem(path=plugin_url))


def play_youtube_gui(url):
    plugin_url = youtube_plugin_url(url)
    if not plugin_url:
        return False
    try:
        xbmcaddon.Addon(id="plugin.video.youtube")
    except Exception:
        xbmcgui.Dialog().notification(
            "YouTube",
            "plugin.video.youtube gerekli",
            xbmcgui.NOTIFICATION_WARNING,
            3000,
        )
        return False
    xbmc.Player().play(plugin_url)
    return True


def play_source(url, referer=None, label=""):
    stream_url, subtitles = site.resolve_source(url, referer, label)
    if not stream_url:
        xbmcgui.Dialog().notification(
            "Cizgimax",
            "Kaynak cozumlenemedi",
            xbmcgui.NOTIFICATION_WARNING,
            3000,
        )
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return

    path = clean_stream_url(stream_url) if is_hls_stream(stream_url) else stream_url
    list_item = xbmcgui.ListItem(path=path)
    if is_hls_stream(stream_url):
        list_item.setMimeType("application/vnd.apple.mpegurl")
        list_item.setContentLookup(False)
        if has_addon("inputstream.adaptive"):
            list_item.setProperty("inputstream", "inputstream.adaptive")
            list_item.setProperty(
                "inputstream.adaptive.stream_headers",
                stream_headers(stream_url),
            )
            list_item.setProperty(
                "inputstream.adaptive.manifest_headers",
                stream_headers(stream_url),
            )
    if subtitles:
        list_item.setSubtitles(subtitles)
    xbmcplugin.setResolvedUrl(HANDLE, True, list_item)


def play_source_gui(url, referer=None, label="", video=None, source=None, position=0):
    stream_url, subtitles = site.resolve_source(url, referer, label)
    return play_stream_gui(stream_url, subtitles, video, source, position)


def play_stream_gui(stream_url, subtitles=None, video=None, source=None, position=0):
    if not stream_url:
        xbmcgui.Dialog().notification(
            "Cizgimax",
            "Kaynak cozumlenemedi",
            xbmcgui.NOTIFICATION_WARNING,
            3000,
        )
        return False

    path = clean_stream_url(stream_url) if is_hls_stream(stream_url) else stream_url
    list_item = xbmcgui.ListItem(path=path)
    if is_hls_stream(stream_url):
        list_item.setMimeType("application/vnd.apple.mpegurl")
        list_item.setContentLookup(False)
        if has_addon("inputstream.adaptive"):
            list_item.setProperty("inputstream", "inputstream.adaptive")
            list_item.setProperty(
                "inputstream.adaptive.stream_headers",
                stream_headers(stream_url),
            )
            list_item.setProperty(
                "inputstream.adaptive.manifest_headers",
                stream_headers(stream_url),
            )
    if subtitles:
        list_item.setSubtitles(subtitles)

    if video:
        play_and_track(path, list_item, ADDON_ID, video, source or {}, position)
    else:
        xbmc.Player().play(path, list_item)
    return True


def is_hls_stream(url):
    clean = (url or "").split("|", 1)[0]
    return bool(re.search(r"(?:\.m3u8|/playlist/[^/?#]+\.json)(?:[?#].*)?$", clean, re.I))


def stream_headers(url):
    if "|" not in (url or ""):
        return ""
    return url.split("|", 1)[1]


def clean_stream_url(url):
    return (url or "").split("|", 1)[0]


def has_addon(addon_id):
    try:
        xbmcaddon.Addon(id=addon_id)
        return True
    except Exception:
        return False


def run():
    params = dict(parse_qsl(sys.argv[2][1:]))
    action = params.get("action")
    url = params.get("url", "")
    page_number = int(params.get("page", "1"))

    if not action:
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        home_win = xbmcgui.Window(10000)
        try:
            skip_until = float(home_win.getProperty(SKIP_GUI_UNTIL_PROP) or "0")
        except ValueError:
            skip_until = 0
        if time.time() < skip_until:
            return
        home_win.clearProperty(SKIP_GUI_UNTIL_PROP)
        xbmc.executebuiltin(
            "RunPlugin({0})".format(build_url({"action": "gui"}))
        )
        return
    elif action == "gui":
        open_browser(CizgimaxUI())
        xbmcgui.Window(10000).setProperty(SKIP_GUI_UNTIL_PROP, str(time.time() + 4))
        xbmc.executebuiltin("ActivateWindow(Home)")
        return
    elif action == "classic":
        main_menu()
    elif action == "manitux_skin_categories":
        manitux_skin_categories()
    elif action == "manitux_skin_items":
        manitux_skin_items(url, page_number)
    elif action == "manitux_skin_search":
        manitux_skin_search(params.get("query", ""))
    elif action == "manitux_skin_favorites":
        manitux_skin_favorites()
    elif action == "manitux_skin_continue":
        manitux_skin_continue()
    elif action == "manitux_skin_page":
        manitux_skin_page(url, page_number)
        return
    elif action == "manitux_skin_detail":
        manitux_skin_detail(
            url,
            params.get("title", ""),
            params.get("image", ""),
            params.get("plot", ""),
            params.get("item_index", "0"),
        )
        return
    elif action == "list":
        list_page(url, page_number)
    elif action == "search":
        search()
    elif action == "detail":
        detail(url)
    elif action == "play_source":
        play_source(url, params.get("referer"), params.get("label", ""))
    elif action == "play_youtube":
        play_youtube(url)

    xbmcplugin.endOfDirectory(HANDLE)


if __name__ == "__main__":
    run()
