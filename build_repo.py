import hashlib
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
REPO = os.path.join(ROOT, "repository.manitux")


def get_addon_meta(addon_dir):
    xml_path = os.path.join(addon_dir, "addon.xml")
    with open(xml_path, "r", encoding="utf-8") as f:
        raw = f.read()
    root = ET.fromstring(raw)
    return root.attrib["id"], root.attrib["version"], raw


def zip_addon(addon_dir, addon_id, version):
    out_dir = os.path.join(REPO, addon_id)
    os.makedirs(out_dir, exist_ok=True)
    zip_path = os.path.join(out_dir, f"{addon_id}-{version}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(addon_dir):
            dirnames[:] = [d for d in dirnames if d != "__pycache__" and not d.startswith(".")]
            for fn in filenames:
                if fn.endswith((".pyc", ".pyo")):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC)
                zf.write(full, rel)
    for asset in ("icon.png", "fanart.jpg"):
        src_asset = os.path.join(addon_dir, asset)
        if os.path.exists(src_asset):
            shutil.copy2(src_asset, os.path.join(out_dir, asset))
    return zip_path


def update_addons_xml(updates):
    addons_xml_path = os.path.join(REPO, "addons.xml")
    with open(addons_xml_path, "r", encoding="utf-8") as f:
        content = f.read()

    for addon_id, raw_xml in updates.items():
        # Strip XML declaration from individual addon.xml
        body = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", raw_xml, flags=re.I).strip()
        pattern = re.compile(
            rf'<addon\s+id="{re.escape(addon_id)}"(?:\s|>).*?</addon>',
            re.S,
        )
        if pattern.search(content):
            content = pattern.sub(lambda _: body, content, count=1)
        else:
            content = content.replace("</addons>", body + "\n</addons>")

    with open(addons_xml_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

    md5 = hashlib.md5(content.encode("utf-8")).hexdigest()
    with open(addons_xml_path + ".md5", "w", encoding="utf-8", newline="") as f:
        f.write(md5)
    return md5


def main(target_ids=None):
    updates = {}
    for name in sorted(os.listdir(SRC)):
        if target_ids and name not in target_ids:
            continue
        addon_dir = os.path.join(SRC, name)
        if not os.path.isdir(addon_dir) or not os.path.exists(os.path.join(addon_dir, "addon.xml")):
            continue
        addon_id, version, raw = get_addon_meta(addon_dir)
        zp = zip_addon(addon_dir, addon_id, version)
        updates[addon_id] = raw
        print(f"Packaged: {addon_id} {version} -> {zp}")

    if updates:
        md5 = update_addons_xml(updates)
        print(f"Updated addons.xml (md5={md5})")


if __name__ == "__main__":
    import sys
    targets = sys.argv[1:] or None
    main(targets)
