from __future__ import absolute_import, division, print_function

import json
import glob
import os
import re
import sqlite3
import sys

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

try:
    from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
except ImportError:
    from urlparse import parse_qsl, urlsplit, urlunsplit
    from urllib import urlencode


REPOSITORY_ID = "repository.manitux"
SKIN_STRING_PREFIX = "Manitux.CurrentPlugin"
SEARCH_STATE_PREFIX = "Manitux.SearchPrevious"
SKIN_NOTIFICATION_ICON = "special://skin/icon.png"


def _json_rpc(method, params=None):
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
    }
    if params is not None:
        request["params"] = params

    response = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    if "error" in response:
        raise RuntimeError(response["error"].get("message", "JSON-RPC error"))
    return response.get("result", {})


def _skin_set_string(name, value):
    safe_value = str(value or "").replace("\\", "\\\\").replace('"', '\\"')
    xbmc.executebuiltin('Skin.SetString({},"{}")'.format(name, safe_value))


def _skin_get_string(name):
    return xbmc.getInfoLabel("Skin.String({})".format(name))


def _plugin_categories(addon_id):
    result = _json_rpc(
        "Files.GetDirectory",
        {
            "directory": "plugin://{}/?action=manitux_skin_categories".format(addon_id),
            "media": "files",
        },
    )

    categories = []
    for item in result.get("files", []):
        if item.get("filetype") != "directory":
            continue
        path = item.get("file", "")
        if not path:
            continue
        categories.append(
            {
                "name": item.get("label") or path,
                "path": path,
            }
        )
    return categories


def _notify(message, level="info", addon_name=None, addon_icon=None):
    is_error = level == "error"
    title = addon_name or _skin_get_string(SKIN_STRING_PREFIX + "Name") or "Manitux"
    icon = addon_icon or _skin_get_string(SKIN_STRING_PREFIX + "Icon") or SKIN_NOTIFICATION_ICON
    prefix = "Hata" if is_error else "Bilgi"
    xbmcgui.Dialog().notification(
        title,
        "{}: {}".format(prefix, message),
        icon,
        5000,
    )


def _save_category(category=None):
    category = category or {}
    _clear_search_state()
    if category.get("path"):
        _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryName", category.get("name", ""))
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", category.get("path", ""))
    page = 1 if category.get("path") else 0
    _save_page_numbers(page)


def _save_page_numbers(page):
    page = max(0, int(page))
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPage", str(page) if page else "")
    _skin_set_string(SKIN_STRING_PREFIX + "PreviousPage", str(max(1, page - 1)) if page else "")
    _skin_set_string(SKIN_STRING_PREFIX + "NextPage", str(page + 1) if page else "")


def _clear_search_state():
    for suffix in ("Active", "CategoryName", "CategoryPath", "CategoryPage"):
        _skin_set_string(SEARCH_STATE_PREFIX + suffix, "")


def _remember_current_view():
    if _skin_get_string(SEARCH_STATE_PREFIX + "Active") == "true":
        return
    _skin_set_string(SEARCH_STATE_PREFIX + "CategoryName", _skin_get_string(SKIN_STRING_PREFIX + "CategoryName"))
    _skin_set_string(SEARCH_STATE_PREFIX + "CategoryPath", _skin_get_string(SKIN_STRING_PREFIX + "CategoryPath"))
    _skin_set_string(SEARCH_STATE_PREFIX + "CategoryPage", _skin_get_string(SKIN_STRING_PREFIX + "CategoryPage") or "1")
    _skin_set_string(SEARCH_STATE_PREFIX + "Active", "true")


def restore_search_category():
    if _skin_get_string(SEARCH_STATE_PREFIX + "Active") != "true":
        return

    category_path = _skin_get_string(SEARCH_STATE_PREFIX + "CategoryPath")
    if not category_path:
        _clear_search_state()
        return

    category_name = _skin_get_string(SEARCH_STATE_PREFIX + "CategoryName")
    try:
        category_page = int(_skin_get_string(SEARCH_STATE_PREFIX + "CategoryPage") or "1")
    except ValueError:
        category_page = 1

    _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryName", category_name)
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", category_path)
    _save_page_numbers(category_page)
    _clear_search_state()
    xbmc.executebuiltin("SetFocus(300)")


def show_last_category():
    if _skin_get_string(SEARCH_STATE_PREFIX + "Active") == "true":
        restore_search_category()
        return

    if _skin_get_string(SKIN_STRING_PREFIX + "CategoryPath"):
        xbmc.executebuiltin("SetFocus(300)")


def _category_path_for_page(path, page):
    parsed = urlsplit(path)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["page"] = str(max(1, int(page)))
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment))


def set_category_page(mode):
    path = _skin_get_string(SKIN_STRING_PREFIX + "CategoryPath")
    if not path:
        return

    try:
        current_page = int(_skin_get_string(SKIN_STRING_PREFIX + "CategoryPage") or "1")
    except ValueError:
        current_page = 1

    if mode == "first":
        page = 1
    elif mode == "previous":
        page = max(1, current_page - 1)
    else:
        page = current_page + 1

    _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", _category_path_for_page(path, page))
    _save_page_numbers(page)
    xbmc.executebuiltin("SetFocus(300)")


def _manitux_video_addons():
    database_dir = xbmcvfs.translatePath("special://database/")
    database_files = glob.glob(os.path.join(database_dir, "Addons*.db"))
    if not database_files:
        raise RuntimeError("Kodi addon veritabanı bulunamadı")

    def database_version(path):
        match = re.search(r"Addons(\d+)\.db$", os.path.basename(path), re.IGNORECASE)
        return int(match.group(1)) if match else -1

    database_path = max(database_files, key=database_version)
    database_uri = "file:{}?mode=ro".format(database_path.replace("\\", "/"))
    connection = sqlite3.connect(database_uri, uri=True)
    try:
        rows = connection.execute(
            "SELECT addonID FROM installed WHERE origin = ? AND enabled = 1",
            (REPOSITORY_ID,),
        ).fetchall()
    finally:
        connection.close()

    repository_addon_ids = {row[0] for row in rows}
    if not repository_addon_ids:
        return []

    result = _json_rpc(
        "Addons.GetAddons",
        {
            "type": "xbmc.addon.video",
            "enabled": True,
            "installed": True,
            "properties": ["name", "thumbnail", "enabled", "installed"],
        },
    )

    addons = []
    for item in result.get("addons", []):
        if not item.get("enabled", True):
            continue
        addon_id = item.get("addonid", "")
        if not addon_id or addon_id not in repository_addon_ids:
            continue

        icon = item.get("thumbnail", "")
        if not icon:
            try:
                icon = xbmcaddon.Addon(addon_id).getAddonInfo("icon")
            except RuntimeError:
                icon = ""

        addons.append(
            {
                "id": addon_id,
                "name": item.get("name") or addon_id,
                "icon": icon,
            }
        )

    return sorted(addons, key=lambda addon: addon["name"].casefold())


def select_plugin():
    dialog = xbmcgui.Dialog()
    try:
        addons = _manitux_video_addons()
    except (RuntimeError, ValueError, TypeError, sqlite3.Error) as exc:
        xbmc.log("[skin.manitux] Eklenti listesi alinamadi: {}".format(exc), xbmc.LOGERROR)
        _notify("Eklenti listesi alınamadı", "error")
        return

    if not addons:
        _notify("Manitux video eklentisi bulunamadı")
        return

    items = []
    for addon in addons:
        list_item = xbmcgui.ListItem(label=addon["name"])
        if addon["icon"]:
            list_item.setArt({"icon": addon["icon"], "thumb": addon["icon"]})
        items.append(list_item)

    selected = dialog.select("Eklenti Seç", items, useDetails=True)
    if selected < 0:
        return

    addon = addons[selected]
    _skin_set_string(SKIN_STRING_PREFIX + "Id", addon["id"])
    _skin_set_string(SKIN_STRING_PREFIX + "Name", addon["name"])
    _skin_set_string(SKIN_STRING_PREFIX + "Icon", addon["icon"])
    _save_category()

    try:
        categories = _plugin_categories(addon["id"])
    except (RuntimeError, ValueError, TypeError) as exc:
        xbmc.log(
            "[skin.manitux] Ilk kategori alinamadi ({}): {}".format(addon["id"], exc),
            xbmc.LOGERROR,
        )
        _notify("Eklenti kategorileri yüklenemedi", "error", addon["name"], addon["icon"])
        return

    if categories:
        _save_category(categories[0])
    else:
        _notify("Eklenti kategorileri yüklenemedi", "error", addon["name"], addon["icon"])


def select_category():
    dialog = xbmcgui.Dialog()
    addon_id = _skin_get_string(SKIN_STRING_PREFIX + "Id")
    addon_name = _skin_get_string(SKIN_STRING_PREFIX + "Name")
    addon_icon = _skin_get_string(SKIN_STRING_PREFIX + "Icon")
    if not addon_id:
        _notify("Önce bir eklenti seçin")
        return

    try:
        categories = _plugin_categories(addon_id)
    except (RuntimeError, ValueError, TypeError) as exc:
        xbmc.log("[skin.manitux] Kategoriler alinamadi: {}".format(exc), xbmc.LOGERROR)
        _notify("Eklenti kategorileri yüklenemedi", "error", addon_name, addon_icon)
        return

    if not categories:
        _notify("Eklenti kategorileri yüklenemedi", "error", addon_name, addon_icon)
        return

    items = [xbmcgui.ListItem(label=category["name"]) for category in categories]
    # title = "{} - Kategori Seç".format(addon_name or "Manitux")
    title = "Kategori Seç"
    selected = dialog.select(title, items)
    if selected < 0:
        return

    _save_category(categories[selected])


def search_plugin():
    dialog = xbmcgui.Dialog()
    addon_id = _skin_get_string(SKIN_STRING_PREFIX + "Id")
    addon_name = _skin_get_string(SKIN_STRING_PREFIX + "Name")
    if not addon_id:
        _notify("Önce bir eklenti seçin")
        return

    query = dialog.input("{} Ara".format(addon_name or "Eklenti")).strip()
    if not query:
        return

    _remember_current_view()

    search_path = "plugin://{}/?{}".format(
        addon_id,
        urlencode({"action": "manitux_skin_search", "query": query}),
    )
    _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryName", "Arama: {}".format(query))
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", search_path)
    _save_page_numbers(0)
    xbmc.executebuiltin("SetFocus(300)")


def show_favorites():
    addon_id = _skin_get_string(SKIN_STRING_PREFIX + "Id")
    if not addon_id:
        _notify("Önce bir eklenti seçin")
        return

    _remember_current_view()
    favorites_path = "plugin://{}/?{}".format(
        addon_id,
        urlencode({"action": "manitux_skin_favorites"}),
    )
    _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryName", "Favoriler")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", favorites_path)
    _save_page_numbers(0)
    xbmc.executebuiltin("SetFocus(300)")


def show_continue_watching():
    addon_id = _skin_get_string(SKIN_STRING_PREFIX + "Id")
    if not addon_id:
        _notify("Önce bir eklenti seçin")
        return

    _remember_current_view()
    continue_path = "plugin://{}/?{}".format(
        addon_id,
        urlencode({"action": "manitux_skin_continue"}),
    )
    _skin_set_string("Manitux.Loading", "true")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryName", "Kaldığın Yerden Devam Et")
    _skin_set_string(SKIN_STRING_PREFIX + "CategoryPath", continue_path)
    _save_page_numbers(0)
    xbmc.executebuiltin("SetFocus(300)")


def open_plugin_settings():
    addon_id = _skin_get_string(SKIN_STRING_PREFIX + "Id")
    if not addon_id:
        _notify("Önce bir eklenti seçin")
        return
    xbmc.executebuiltin("Addon.OpenSettings({})".format(addon_id))


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "select_plugin"
    if action == "select_plugin":
        select_plugin()
    elif action == "select_category":
        select_category()
    elif action == "search_plugin":
        search_plugin()
    elif action == "restore_search_category":
        restore_search_category()
    elif action == "show_last_category":
        show_last_category()
    elif action == "show_favorites":
        show_favorites()
    elif action == "show_continue_watching":
        show_continue_watching()
    elif action == "open_plugin_settings":
        open_plugin_settings()
    elif action == "first_page":
        set_category_page("first")
    elif action == "previous_page":
        set_category_page("previous")
    elif action == "next_page":
        set_category_page("next")
