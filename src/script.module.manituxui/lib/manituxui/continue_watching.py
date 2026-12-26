# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import json
import os
import time

import xbmc
import xbmcvfs


DATA_DIR = xbmcvfs.translatePath("special://profile/addon_data/script.module.manituxui")
DATA_PATH = os.path.join(DATA_DIR, "continue_watching.json")
MINIMUM_PROGRESS = 10.0
FINISHED_RATIO = 0.95
FINISHED_REMAINING = 60.0

LANGUAGE_NAMES = {
    "ara": "Arapça",
    "ar": "Arapça",
    "de": "Almanca",
    "deu": "Almanca",
    "eng": "İngilizce",
    "en": "İngilizce",
    "es": "İspanyolca",
    "spa": "İspanyolca",
    "fr": "Fransızca",
    "fra": "Fransızca",
    "fre": "Fransızca",
    "ita": "İtalyanca",
    "it": "İtalyanca",
    "por": "Portekizce",
    "pt": "Portekizce",
    "tr": "Türkçe",
    "tur": "Türkçe",
}


def _load():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, list) else []
    except (OSError, ValueError, TypeError):
        return []


def _save(items):
    if not os.path.isdir(DATA_DIR):
        os.makedirs(DATA_DIR)
    temporary_path = DATA_PATH + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as handle:
        json.dump(items, handle, ensure_ascii=False, indent=2, sort_keys=True)
    os.replace(temporary_path, DATA_PATH)


def _safe(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, dict):
        return {str(key): _safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe(item) for item in value]
    return str(value)


def _key(owner, url):
    return str(owner or "") + "|" + str(url or "")


def get_continue_items(owner=None):
    items = sorted(_load(), key=lambda item: float(item.get("updated") or 0), reverse=True)
    if owner:
        items = [item for item in items if item.get("owner") == owner]
    return items


def get_progress(owner, url):
    item_key = _key(owner, url)
    matches = []
    for item in _load():
        context = item.get("context") or {}
        exact_match = _key(item.get("owner"), item.get("url")) == item_key
        parent_match = item.get("owner") == owner and context.get("parent_url") == url
        if exact_match or parent_match:
            matches.append(item)
    return max(matches, key=lambda item: float(item.get("updated") or 0)) if matches else None


def remove_progress(owner, url):
    item_key = _key(owner, url)
    items = [item for item in _load() if _key(item.get("owner"), item.get("url")) != item_key]
    _save(items)


def save_progress(owner, video, source, position, total):
    video = dict(video or {})
    url = video.get("url") or ""
    if not url:
        return
    position = max(0.0, float(position or 0))
    total = max(0.0, float(total or 0))
    finished = total > 0 and (position / total >= FINISHED_RATIO or total - position <= FINISHED_REMAINING)
    if position < MINIMUM_PROGRESS or finished:
        remove_progress(owner, url)
        return

    record = {
        "owner": str(owner or ""),
        "url": str(url),
        "title": str(video.get("title") or video.get("label") or "Video"),
        "image": str(video.get("image") or video.get("poster") or video.get("thumb") or ""),
        "backdrop": str(video.get("backdrop") or video.get("fanart") or video.get("image") or ""),
        "plot": str(video.get("plot") or video.get("description") or ""),
        "year": str(video.get("year") or ""),
        "rating": str(video.get("rating") or ""),
        "position": position,
        "total": total,
        "source": _safe(source or {}),
        "context": _safe(video),
        "updated": time.time(),
    }
    item_key = _key(owner, url)
    items = [item for item in _load() if _key(item.get("owner"), item.get("url")) != item_key]
    items.append(record)
    _save(items)


def _apply_media_info(list_item, video):
    video = video or {}
    title = str(video.get("title") or video.get("label") or "Video")
    plot = str(video.get("plot") or video.get("description") or "")
    poster = str(video.get("image") or video.get("poster") or video.get("thumb") or "")
    fanart = str(video.get("backdrop") or video.get("fanart") or poster)
    list_item.setLabel(title)
    list_item.setInfo("video", {"title": title, "plot": plot})
    if poster or fanart:
        list_item.setArt({"thumb": poster, "icon": poster, "poster": poster, "fanart": fanart})


def _jsonrpc(method, params=None):
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
    }
    if params is not None:
        request["params"] = params
    try:
        response = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
        return response.get("result")
    except (TypeError, ValueError, AttributeError):
        return None


def _player_streams():
    active = _jsonrpc("Player.GetActivePlayers") or []
    player_id = next((item.get("playerid") for item in active if item.get("type") == "video"), None)
    if player_id is None:
        return None, [], [], None, None
    result = _jsonrpc(
        "Player.GetProperties",
        {
            "playerid": player_id,
            "properties": ["audiostreams", "currentaudiostream", "speed", "subtitles"],
        },
    ) or {}
    return (
        player_id,
        result.get("audiostreams") or [],
        result.get("subtitles") or [],
        result.get("currentaudiostream"),
        result.get("speed"),
    )


def _language_name(stream):
    language = str(stream.get("language") or "").strip().lower()
    name = str(stream.get("name") or "").strip()
    translated = LANGUAGE_NAMES.get(language)
    if translated:
        return translated
    if name and name.lower() not in ("unknown", "undetermined"):
        return name
    return language.upper() if language else "Bilinmeyen"


def _is_turkish(stream):
    language = str(stream.get("language") or "").strip().lower()
    name = str(stream.get("name") or "").strip().lower()
    return language in ("tr", "tur") or "türk" in name or "turk" in name


def _original_audio(audio_streams, current_audio=None):
    named_original = next(
        (
            item for item in audio_streams
            if "original" in str(item.get("name") or "").lower()
            or "orijinal" in str(item.get("name") or "").lower()
        ),
        None,
    )
    if named_original:
        return named_original
    non_turkish = next((item for item in audio_streams if not _is_turkish(item)), None)
    if non_turkish:
        return non_turkish
    current_index = (current_audio or {}).get("index")
    return next((item for item in audio_streams if item.get("index") == current_index), None) or (audio_streams[0] if audio_streams else None)


def _selection_options(audio_streams, subtitle_streams, current_audio=None):
    options = []
    seen = set()
    original_audio = _original_audio(audio_streams, current_audio)

    if original_audio:
        options.append({
            "label": "Altyazısız Orjinal Dil",
            "audio": original_audio.get("index"),
            "subtitle": "off",
        })
        seen.add((original_audio.get("index"), "off"))

    for stream in audio_streams:
        key = (stream.get("index"), "off")
        if key not in seen:
            seen.add(key)
            options.append({
                "label": _language_name(stream) + " Dublaj",
                "audio": stream.get("index"),
                "subtitle": "off",
            })

    for stream in subtitle_streams:
        label = "Türkçe Altyazılı" if _is_turkish(stream) else _language_name(stream) + " Altyazı"
        key = ((original_audio or {}).get("index"), stream.get("index"))
        if key not in seen:
            seen.add(key)
            options.append({
                "label": label,
                "audio": (original_audio or {}).get("index"),
                "subtitle": stream.get("index"),
            })
    counts = {}
    for item in options:
        counts[item["label"]] = counts.get(item["label"], 0) + 1
        if counts[item["label"]] > 1:
            item["label"] += " ({0})".format(counts[item["label"]])
    return options


def _set_playing(player_id, playing):
    if player_id is None:
        return None
    return _jsonrpc(
        "Player.PlayPause",
        {"playerid": player_id, "play": bool(playing)},
    )


def _choose_streams(player, monitor):
    player_id = None
    audio_streams = []
    subtitle_streams = []
    current_audio = None
    speed = None
    for _ in range(20):
        if monitor.abortRequested() or not player.isPlayingVideo():
            return False
        player_id, audio_streams, subtitle_streams, current_audio, speed = _player_streams()
        if player_id is not None:
            break
        xbmc.sleep(50)

    if player_id is None:
        return True

    _set_playing(player_id, False)
    for _ in range(30):
        if monitor.abortRequested() or not player.isPlayingVideo():
            return False
        player_id, audio_streams, subtitle_streams, current_audio, speed = _player_streams()
        if speed == 0:
            break
        _set_playing(player_id, False)
        xbmc.sleep(100)

    if speed != 0:
        try:
            player.pause()
        except Exception:
            return True
        xbmc.sleep(250)

    last_signature = None
    stable_count = 0
    for _ in range(30):
        if monitor.abortRequested() or not player.isPlayingVideo():
            return False
        player_id, audio_streams, subtitle_streams, current_audio, speed = _player_streams()
        signature = (
            tuple((item.get("index"), item.get("language"), item.get("name")) for item in audio_streams),
            tuple((item.get("index"), item.get("language"), item.get("name")) for item in subtitle_streams),
        )
        stable_count = stable_count + 1 if signature == last_signature else 0
        last_signature = signature
        if player_id is not None and (audio_streams or subtitle_streams) and stable_count >= 3:
            break
        xbmc.sleep(100)

    options = _selection_options(audio_streams, subtitle_streams, current_audio)
    if len(options) > 1:
        import xbmcgui

        selected = xbmcgui.Dialog().select(
            "Ses ve Altyazı Seçimi",
            [item["label"] for item in options],
        )
        if selected < 0:
            player.stop()
            return False
        choice = options[selected]
        if choice.get("audio") is not None:
            _jsonrpc("Player.SetAudioStream", {"playerid": player_id, "stream": choice["audio"]})
        subtitle = choice.get("subtitle")
        _jsonrpc(
            "Player.SetSubtitle",
            {
                "playerid": player_id,
                "subtitle": subtitle,
                "enable": subtitle != "off",
            },
        )

    _set_playing(player_id, True)
    return True


def play_and_track(stream, list_item, owner, video, source, resume_time=0):
    player = xbmc.Player()
    resume_time = max(0.0, float(resume_time or 0))
    _apply_media_info(list_item, video)
    if resume_time:
        list_item.setProperty("StartOffset", str(resume_time))
    player.play(stream, list_item)

    monitor = xbmc.Monitor()
    for _ in range(150):
        if monitor.abortRequested() or player.isPlayingVideo():
            break
        xbmc.sleep(100)
    if not player.isPlayingVideo():
        return

    if not _choose_streams(player, monitor):
        return

    if resume_time:
        xbmc.sleep(500)
        try:
            player.seekTime(resume_time)
        except Exception:
            pass

    position = resume_time
    total = 0.0
    while player.isPlayingVideo() and not monitor.abortRequested():
        try:
            position = player.getTime()
            total = player.getTotalTime()
        except Exception:
            pass
        if monitor.waitForAbort(0.5):
            break
    save_progress(owner, video, source, position, total)


def format_time(seconds):
    seconds = max(0, int(float(seconds or 0)))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return "{:02d}:{:02d}:{:02d}".format(hours, minutes, seconds) if hours else "{:02d}:{:02d}".format(minutes, seconds)
