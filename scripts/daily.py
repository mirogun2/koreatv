"""Daily checks. Retry removed stations from their original metadata, once per Korean date."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit
if __package__:
    from . import refresh as tv
else:
    import refresh as tv

STATE = tv.ROOT / "logs" / "health.json"
LIMIT = 3
YOUTUBE = "https://www.youtube.com"


def channel_key(row):
    return "tv:" + tv.source_name(row) if tv.is_tv(row) else "youtube:" + row["channelId"]


def youtube_page(url, cid, live):
    """True = publisher verified, False = missing/wrong, None = cannot tell from this network."""
    try:
        _, body, final = tv.curl(url, limit=6000000)
    except tv.Unavailable as exc:
        return False if str(exc) in ("HTTP 404", "HTTP 410") else None
    if urlsplit(final).hostname not in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        return None
    text = body.decode("utf-8", "replace")
    key = "ytInitialPlayerResponse" if live else "ytInitialData"
    m = re.search(key + r"\s*=\s*(\{)", text)
    if not m:
        return None
    try:
        data, _ = json.JSONDecoder().raw_decode(text, m.start(1))
        if live:
            details = data["videoDetails"]
            if not details.get("isLive") or data["playabilityStatus"].get("status") != "OK":
                return None
            return details["channelId"] == cid
        return data["metadata"]["channelMetadataRenderer"]["externalId"] == cid
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def check_address(row):
    cid, url = row["channelId"], row["fallbackUrl"]
    if not re.fullmatch(r"UC[\w-]{22}", cid, re.ASCII):
        raise ValueError("Bad channel ID")
    live = row["mode"] == "live"
    canonical = f"{YOUTUBE}/channel/{cid}" + ("/live" if live else "")
    if not url.startswith(YOUTUBE + "/"):
        raise ValueError("Unexpected YouTube channel URL")
    result = youtube_page(url, cid, live)
    if result is True:
        return True, url
    other = youtube_page(canonical, cid, live)
    if other is True:
        # A temporary timeout must not replace a working handle.
        return True, canonical if result is False else url
    if row.get("priority"):
        for retry in (url, canonical):
            if youtube_page(retry, cid, live) is True:
                return True, retry if result is False else url
    if result is False and other is False:
        return False, url
    return None, url


def video_status(cid, video):
    try:
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            return None
        _, body, _ = tv.curl(YOUTUBE + "/watch?v=" + video, limit=7000000)
        html = body.decode("utf-8", "replace")
        start = re.search(r"ytInitialPlayerResponse\s*=\s*(\{)", html)
        if not start:
            return None
        player, _ = json.JSONDecoder().raw_decode(html, start.start(1))
        details = player["videoDetails"]
        info = player["playabilityStatus"]
        if details["channelId"] != cid or details["videoId"] != video or info["status"] != "OK":
            return None
        return info.get("playableInEmbed")
    except (tv.Unavailable, ValueError, KeyError, TypeError):
        return None


def public_embed(row, video):
    """Secondary availability signal when the runner gets no player metadata."""
    link = f"{YOUTUBE}/watch?v={video}"
    url = YOUTUBE + "/oembed?" + urlencode({"url": link, "format": "json"})
    try:
        _, raw, _ = tv.curl(url, limit=120000)
        data = json.loads(raw)
        author = data["author_url"].rstrip("/")
        allowed = {row["fallbackUrl"].rstrip("/"), YOUTUBE + "/channel/" + row["channelId"]}
        return (author in allowed and data["type"] == "video" and data["provider_name"] == "YouTube"
                and f"/embed/{video}" in data["html"])
    except (tv.Unavailable, KeyError, ValueError, AttributeError, TypeError):
        return False


def check_youtube(row):
    status, url = check_address(row)
    cid = row["channelId"]
    backup = row.get("backupVideo")
    if row["mode"] == "live" or status is False:
        return status, url, backup
    try:
        _, body, _ = tv.curl(YOUTUBE + "/playlist?list=UU" + cid[2:], limit=6000000)
    except tv.Unavailable:
        return None, url, backup
    candidates = list(dict.fromkeys(re.findall(
        r'"(?:contentId|videoId)":"([A-Za-z0-9_-]{11})"', body.decode("utf-8", "replace"))))
    if not candidates:
        return None, url, backup
    if row.get("priority") and len(candidates) > 1:
        # Keep a second upload in reserve if the newest one cannot start on this tablet.
        candidates = candidates[1:5] + candidates[:1]
    outcomes = []
    for video in candidates[:5 if row.get("priority") else 3]:
        playable = video_status(cid, video)
        if playable is True:
            if row.get("priority") or outcomes:
                backup = video
            return True, url, backup
        outcomes.append(playable)
        if playable is None and not row.get("priority"):
            if status is True and public_embed(row, video):
                print(row["name"], "| matched public embed metadata")
                return True, url, backup
            if len(outcomes) >= 2:
                break
    if backup and video_status(cid, backup) is True:
        return True, url, backup
    # A few blocked videos are insufficient evidence that an entire channel has closed.
    return None, url, backup


def tv_result(row, reason):
    if "skipped" in reason or "unconfirmed" in reason:
        return None
    if not row.get("disabled"):
        return True
    if reason in ("no replacement", "iframe playback rejected", "iframe blocked", "iframe unavailable"):
        return False
    return None


def update_health(row, status, state, today):
    """Hidden channels keep their original URLs and stay eligible for recovery."""
    key = channel_key(row)
    if status is True:
        state.pop(key, None)
        row.pop("removed", None)
    elif row.get("priority"):
        state.pop(key, None)
        row.pop("removed", None)
    elif status is False and not row.get("removed"):
        entry = state.setdefault(key, {"count": 0, "date": ""})
        if entry["date"] != today:
            entry.update(date=today, count=entry["count"] + 1)
        if entry["count"] >= LIMIT:
            row["removed"] = True
            state.pop(key, None)


def write_changed(path, text):
    if path.exists() and path.read_bytes() == text.encode():
        return
    path.parent.mkdir(exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_bytes(text.encode())
    os.replace(temp, path)


def run(frames=False, message=None):
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    state = json.loads(STATE.read_bytes()) if STATE.exists() else {}
    previous = dict((k, dict(v)) for k, v in state.items())
    initial = tv.load(tv.HTML.read_bytes().decode("utf-8"))
    youtube = [c for c in initial if not tv.is_tv(c)]
    results = {}
    for channel in youtube:
        if channel.get("priority"):
            print("Priority check:", channel["name"], flush=True)
            results[channel_key(channel)] = check_youtube(channel)
    with ThreadPoolExecutor(max_workers=3) as pool:
        others = [c for c in youtube if not c.get("priority")]
        pending = {channel_key(c): pool.submit(check_youtube, c) for c in others}
        reasons = tv.refresh(frames=frames)
        results.update({key: job.result() for key, job in pending.items()})
    raw = tv.HTML.read_bytes().decode("utf-8")
    rows = tv.load(raw)
    if [channel_key(c) for c in rows] != [channel_key(c) for c in initial]:
        raise RuntimeError("Channel list changed during the check")
    changes, notes = [], []
    for old, row in zip(initial, rows):
        name = row["name"]
        if tv.is_tv(row):
            status = tv_result(row, reasons[tv.source_name(row)])
        else:
            status, url, backup = results[channel_key(row)]
            if backup and backup != row.get("backupVideo"):
                row["backupVideo"] = backup
                notes.append(f"{name} | verified fallback video updated")
            print(name, "|", {True: "verified", False: "missing", None: "unconfirmed"}[status])
            if row["fallbackUrl"] != url:
                notes.append(f"{name} | verified canonical URL restored")
                row["fallbackUrl"] = url
        update_health(row, status, state, today)
        if bool(row.get("removed")) != bool(old.get("removed")):
            action = "removed from list" if row.get("removed") else "returned to list"
            notes.append(f"{name} | {action}")
        key = channel_key(row)
        if old != row or state.get(key) != previous.get(key):
            changes.append(name)
    if tv.HTML.read_bytes().decode("utf-8") != raw:
        raise RuntimeError("Concurrent page update")
    updated = tv.ARRAY.sub(lambda m: m[1] + tv.dump(rows) + m[3], raw, count=1)
    if tv.load(updated) != rows:
        raise ValueError("Invalid updated page")
    write_changed(tv.HTML, updated)
    write_changed(STATE, json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    for note in notes:
        tv.log(note)
    if message:
        message.write_text("Check and repair channels: " + ", ".join(changes) + "\n" if changes else "",
                           encoding="utf-8")
    print("Visible:", sum(not c.get("removed") for c in rows), "| pending:", len(state))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", action="store_true")
    parser.add_argument("--message-file", type=Path)
    args = parser.parse_args()
    run(args.frames, args.message_file)
