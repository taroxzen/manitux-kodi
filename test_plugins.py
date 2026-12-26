import importlib
import os
import re
import sys
import traceback
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
HTTP_LIB = os.path.join(SRC, "script.module.manituxhttp", "lib")
sys.path.insert(0, HTTP_LIB)

import manituxhttp

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def get_default_base_url(plugin_dir):
    settings_path = os.path.join(plugin_dir, "resources", "settings.xml")
    if not os.path.exists(settings_path):
        return ""
    try:
        tree = ET.parse(settings_path)
        for s in tree.iter("setting"):
            if s.attrib.get("id") == "base_url":
                return s.attrib.get("default", "")
    except Exception:
        pass
    return ""


def find_site_class(mod):
    for name in dir(mod):
        if name.endswith("Site") and name != "Site":
            obj = getattr(mod, name)
            if isinstance(obj, type):
                return obj
    for name in dir(mod):
        obj = getattr(mod, name)
        if isinstance(obj, type) and hasattr(obj, "categories"):
            return obj
    return None


def test_plugin(plugin_name):
    plugin_dir = os.path.join(SRC, plugin_name)
    base_url = get_default_base_url(plugin_dir)
    result = {
        "plugin": plugin_name,
        "base_url": base_url,
        "status": "UNKNOWN",
        "categories": 0,
        "items": 0,
        "sample_title": "",
        "sample_image": "",
        "image_status": "",
        "detail_sources": None,
        "error": "",
    }

    # Isolate sys.path and cached resources.* modules per plugin
    for mod_name in list(sys.modules.keys()):
        if mod_name == "resources" or mod_name.startswith("resources."):
            del sys.modules[mod_name]

    sys.path.insert(0, plugin_dir)
    try:
        site_mod = importlib.import_module("resources.lib.site")
        site_cls = find_site_class(site_mod)
        if not site_cls:
            result["status"] = "NO_SITE_CLASS"
            return result

        # Instantiate site class (some take (base_url, ua), some take (ua) or ())
        try:
            if base_url:
                site = site_cls(base_url, UA)
            else:
                site = site_cls(UA)
        except TypeError:
            try:
                site = site_cls(base_url)
            except TypeError:
                site = site_cls()

        cats = site.categories()
        result["categories"] = len(cats) if cats else 0
        if not cats:
            result["status"] = "NO_CATEGORIES"
            return result

        first_cat = cats[0]
        if isinstance(first_cat, (tuple, list)):
            cat_title, cat_url = first_cat[0], first_cat[1]
        elif isinstance(first_cat, dict):
            cat_title, cat_url = first_cat.get("title", ""), first_cat.get("url", "")
        else:
            cat_title, cat_url = str(first_cat), ""

        # Fetch page 1 items
        items = []
        if hasattr(site, "get_page_items"):
            try:
                items = site.get_page_items(cat_url, 1)
            except TypeError:
                items = site.get_page_items(cat_url)
        elif hasattr(site, "list_items"):
            items = site.list_items(cat_url, 1)
        elif hasattr(site, "get_items"):
            items = site.get_items(cat_url, 1)

        result["items"] = len(items) if items else 0
        if items:
            first = items[0]
            result["sample_title"] = first.get("title", "") if isinstance(first, dict) else str(first)
            img = (first.get("image") or first.get("poster") or first.get("thumb") or "") if isinstance(first, dict) else ""
            result["sample_image"] = img
            if img and img.startswith(("http://", "https://")):
                try:
                    sess = getattr(site, "session", None) or manituxhttp.Session()
                    r = sess.get(img, headers={"User-Agent": UA, "Referer": (base_url or img).rstrip("/") + "/"}, timeout=10)
                    ct = r.headers.get("Content-Type", "")
                    result["image_status"] = f"{r.status_code} ({ct}, {len(r.content)}B)"
                except Exception as ie:
                    result["image_status"] = f"ERR: {type(ie).__name__}: {ie}"
            else:
                result["image_status"] = "EMPTY"

            # Check detail on HDFilmCehennemi specifically
            if plugin_name == "plugin.video.hdfilmcehennemi" and isinstance(first, dict) and first.get("url"):
                try:
                    page = site.get(first["url"])
                    det = site.parse_detail(page, first["url"])
                    result["detail_sources"] = len(det.get("sources") or [])
                    result["detail_image"] = det.get("image", "")
                    result["detail_backdrop"] = det.get("backdrop", "")
                except Exception as de:
                    result["detail_sources"] = f"ERR: {de}"

            result["status"] = "OK"
        else:
            result["status"] = "EMPTY_LIST"
    except Exception as e:
        result["status"] = "ERROR"
        result["error"] = f"{type(e).__name__}: {e}"
    finally:
        if plugin_dir in sys.path:
            sys.path.remove(plugin_dir)
    return result


def main():
    plugins = sorted(d for d in os.listdir(SRC) if d.startswith("plugin.video."))
    for p in plugins:
        res = test_plugin(p)
        print(f"=== {res['plugin']} ({res['base_url'] or 'built-in'}) ===")
        print(f"  Status: {res['status']} | Categories: {res['categories']} | Page1 Items: {res['items']}")
        if res["sample_title"]:
            print(f"  Sample: {res['sample_title']}")
            print(f"  Poster: {res['sample_image']} -> {res['image_status']}")
        if res.get("detail_sources") is not None:
            print(f"  Detail sources: {res['detail_sources']} | Detail img: {res.get('detail_image')} | Backdrop: {res.get('detail_backdrop')}")
        if res["error"]:
            print(f"  Error:  {res['error']}")


if __name__ == "__main__":
    main()
