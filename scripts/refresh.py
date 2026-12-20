"""Refresh only the direct URLs and disabled flags in koreatv.html. No pip packages."""
import argparse
import concurrent.futures
import json
import ipaddress
import os
from pathlib import Path
import re
import socket
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "koreatv.html"
LOG = ROOT / "logs" / "refresh.log"
SOURCES = "https://iptv-org.github.io/api/"
ARRAY = re.compile(r'(<script id="channels" type="application/json">\s*)(\[.*?\])(\s*</script>)', re.S)
SUFFIX = " - Watch South Korea TV Channel Free | tvgarden.world"
M3U8 = {"application/vnd.apple.mpegurl", "application/x-mpegurl", "audio/x-mpegurl",
        "audio/mpegurl", "application/mpegurl", "audio/vnd.apple.mpegurl"}
TS = {"video/mp2t", "video/mpegts", "video/x-mpegts", "application/mp2t"}


class Unavailable(Exception):
    pass


def logged_url(url):
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", "")) or "-"


def log(message):
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as file:
        file.write(datetime.now(timezone.utc).isoformat(timespec="seconds") + " " + message + "\n")
    print(message, flush=True)


def resolve_public(url):
    """Only public destinations. Pin DNS separately for every redirect."""
    parts = urlsplit(url)
    host = parts.hostname
    if (parts.scheme not in ("http", "https") or not host or parts.username is not None
            or "\\" in url or re.search(r"[\x00-\x20\x7f]", url)
            or not re.fullmatch(r"[a-zA-Z0-9.-]+", host)):
        raise Unavailable("unsafe URL")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    addresses = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
    for _, _, _, _, (addr, _) in addresses:
        ip = ipaddress.ip_address(addr)
        if ip.is_global and not ip.is_multicast:
            return f"{host}:{port}:{addr}"
    raise Unavailable("nonpublic address")


def curl(url, head=False, limit=16_000_000):
    """Use real HEAD requests and check body separately when accepting HLS candidates."""
    visited = set()
    with tempfile.TemporaryDirectory() as tmp:
        header, output = Path(tmp) / "headers", Path(tmp) / "body"
        for _ in range(6):
            if url in visited:
                raise Unavailable("redirect loop")
            visited.add(url)
            try:
                args = ["curl", "-q", "--silent", "--show-error", "--globoff", "--noproxy", "*",
                        "--connect-timeout", "6", "--max-time", "18", "--proto", "=https,http",
                        "--resolve", resolve_public(url), "--dump-header", str(header),
                        "--output", str(output), "--write-out", "%{http_code}"]
                args += ["--head"] if head else ["--max-filesize", str(limit)]
                proc = subprocess.run(args + ["--url", url], capture_output=True, timeout=22)
                if proc.returncode:
                    raise Unavailable(f"curl {proc.returncode}")
                code = int(proc.stdout)
                fields = {}
                for line in header.read_text(encoding="latin1").splitlines():
                    if ":" in line:
                        key, val = line.split(":", 1)
                        fields[key.strip().lower()] = val.strip()
                if code in (301,302,303,307,308) and fields.get("location"):
                    url = urljoin(url, fields["location"])
                    continue
                if code != 200:
                    raise Unavailable(f"HTTP {code}")
                return fields, b"" if head else output.read_bytes(), url
            except (OSError, ValueError, subprocess.TimeoutExpired) as err:
                raise Unavailable(type(err).__name__) from err
    raise Unavailable("redirect limit")


def mime(headers):
    return headers.get("content-type", "").split(";")[0].strip().lower()


def check(url, candidate=False):
    if not url:
        return False, "no direct URL"
    try:
        kind = mime(curl(url, head=True)[0])
        if kind not in M3U8 | TS:
            return False, "invalid HEAD content-type"
        if candidate and kind in M3U8:
            headers, body, _ = curl(url, limit=1024 * 1024)
            body = body.removeprefix(b"\xef\xbb\xbf").lstrip()
            if (mime(headers) not in M3U8 or not body.startswith(b"#EXTM3U")
                    or not (b"#EXT-X-STREAM-INF:" in body or b"#EXTINF:" in body)):
                return False, "invalid HLS body"
        return True, f"200 {kind}"
    except Unavailable as err:
        return False, str(err)


class Garden(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = self.video = False
        self.sources = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "video":
            marker = f"{attrs.get('id','')} {attrs.get('class','')}"
            self.video = not re.search(r"\b(?:ad|ads|vast|advert)\b", marker, re.I)
        if tag in ("video", "source") and self.video:
            source = attrs.get("src") or attrs.get("data-src")
            if source:
                self.sources.append(source)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "video":
            self.video = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    @property
    def name(self):
        if not self.title.endswith(SUFFIX) or not self.title.removesuffix(SUFFIX).strip():
            raise ValueError("unexpected title")
        return self.title.removesuffix(SUFFIX)


def garden_page(url):
    headers, raw, final = curl(url, limit=3_000_000)
    if urlsplit(final).hostname not in ("tvgarden.world", "www.tvgarden.world"):
        raise ValueError("unexpected redirect")
    page = Garden()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    page.sources = list(dict.fromkeys(urljoin(final, s) for s in page.sources))
    xfo = headers.get("x-frame-options", "").lower()
    csp = headers.get("content-security-policy", "").lower()
    page.blocked = ("deny" in xfo or "sameorigin" in xfo or
                    bool(re.search(r"frame-ancestors\s+(?!\*)(?:'none'|'self')", csp)))
    return page


def index_by_name(names):
    """Exact Korean channel names via channels.json, then streams.json.channel or exact title."""
    channels = json.loads(curl(urljoin(SOURCES, "channels.json"))[1])
    streams = json.loads(curl(urljoin(SOURCES, "streams.json"))[1])
    if not channels or not streams:
        raise ValueError("empty metadata")
    by_id = {c["id"]: c["name"] for c in channels if c["country"] == "KR"}
    matches = {name: [] for name in names}
    for s in streams:
        name = by_id.get(s.get("channel"))
        if name not in matches and not s.get("channel"):
            name = s.get("title")
        if name not in matches or not s.get("url"):
            continue
        if s["url"] not in matches[name]:
            matches[name].append(s["url"])
    for urls in matches.values():
        urls.sort(key=lambda u: (not u.startswith("https://"), "?" in u))
    return matches


def source_name(row):
    """Match the original station even when its viewer-facing name is shortened."""
    return row.get("sourceName", row["name"])


def is_tv(row):
    return row.get("type") != "youtube"


def load(text):
    found = list(ARRAY.finditer(text))
    if len(found) != 1:
        raise ValueError("expected exactly one channel array")
    rows = json.loads(found[0][2])
    tv = [r for r in rows if is_tv(r)]
    names = [r["name"] for r in tv]
    if (not rows or len(names) != len(set(names)) or
            any(not n or re.search(r"[\x00-\x1f]", n) for n in names)):
        raise ValueError("empty or duplicate key")
    for row in tv:
        if row["title"] != source_name(row) + SUFFIX:
            raise ValueError("fixed name and source title do not match")
    return rows


def dump(rows):
    return json.dumps(rows, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def replace(text, rows):
    old = load(text)

    def immutable(row):
        if not is_tv(row):
            return row
        return {k: v for k, v in row.items() if k not in ("url", "disabled", "iframe")}

    if list(map(immutable, old)) != list(map(immutable, rows)):
        raise ValueError("channel key or order changed")
    if rows == old:
        return text
    return ARRAY.sub(lambda m: m[1] + dump(rows) + m[3], text, count=1)


def check_player(browser, link):
    """Test a genuine local web origin. A TV Garden page load alone is insufficient."""
    tab = browser.new_page()
    try:
        url = "http://127.0.0.1:8765/koreatv.html"
        tab.route(url, lambda route: route.fulfill(
            content_type="text/html; charset=utf-8",
            body=f'<iframe width="896" height="504" allow="autoplay; encrypted-media; fullscreen" '
                 f'sandbox="allow-scripts allow-same-origin allow-presentation" '
                 f'src="{link}?enablejsapi=1&amp;autoplay=1&amp;mute=1&amp;playsinline=1&amp;origin=http%3A%2F%2F127.0.0.1%3A8765"></iframe>'
                 """<script>
                 const dest='https://www.youtube-nocookie.com';
                 const f=document.querySelector('iframe');
                 const send=obj=>f.contentWindow.postMessage(JSON.stringify(obj),dest);
                 window.addEventListener('message',e=>{
                   if(e.origin!==dest||e.source!==f.contentWindow)return;
                   let d;try{d=JSON.parse(e.data)}catch(_){return}
                   if(d.event==='onError')window.playbackError=d.info;
                   if(d.event==='onReady'||d.event==='initialDelivery'){
                     send({event:'command',func:'addEventListener',args:['onError']});
                     send({event:'command',func:'playVideo',args:[]});
                   }
                 });
                 setInterval(()=>send({event:'listening',id:'player'}),800);
                 </script>"""))
        tab.goto(url, wait_until="domcontentloaded", timeout=18000)
        frame = tab.locator("iframe").element_handle().content_frame()
        for _ in range(40):
            tab.wait_for_timeout(500)
            error = tab.evaluate("window.playbackError || 0")
            if error:
                print(f"Embedded player error {error}", flush=True)
                if error in (101, 150) and os.environ.get("GITHUB_ACTIONS") == "true":
                    # Embedded playback can be refused only at the runner's origin.
                    # Keep the last viewer-tested state unless HTTP/frame headers also fail.
                    raise Unavailable("runner-specific embedding refusal")
                if error in (100, 101, 150):
                    return False
                raise Unavailable("inconclusive player error")
            if frame.evaluate("""() => {
                const v=document.querySelector('video');
                return !!(v && !v.paused && v.videoWidth && v.currentTime>0 && v.readyState>=2
                          && !document.querySelector('.ad-showing'));
            }"""):
                return True
        raise Unavailable("playback not confirmed")
    finally:
        tab.close()


def find_player(row):
    """Read the public watch link in the active TV Garden player, never a recommendation."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        options = {"channel": "chrome"} if shutil.which("google-chrome") else {}
        browser = p.chromium.launch(headless=True, args=["--mute-audio"], **options)
        try:
            tab = browser.new_page(viewport={"width": 1060, "height": 600})
            tab.goto(row["page"], wait_until="domcontentloaded", timeout=25000)
            if tab.title() != row["title"]:
                raise ValueError("unexpected title")
            box = tab.locator("iframe#youtube-player")
            box.wait_for(state="attached", timeout=15000)
            tab.wait_for_timeout(7500)
            rect = box.bounding_box()
            tab.mouse.click(rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2)
            frame = box.element_handle().content_frame()
            if urlsplit(frame.url).hostname not in ("www.youtube-nocookie.com","www.youtube.com"):
                raise ValueError("not an embedded player")
            # The channel can expose its public title link without starting autoplay.
            # Check actual video playback in the separate player below.
            title = frame.locator('a.ytp-title-link[href], a.ytmVideoInfoVideoTitle[href]').first
            try:
                href = title.get_attribute("href", timeout=14000)
            except Exception:
                print(f"{row['name']} | player title unavailable; checking saved iframe", flush=True)
                return row["iframe"], check_player(browser, row["iframe"])
            code = re.search(r"(?:watch\?v=|/live/)([A-Za-z0-9_-]{11})(?:&|$|\?)", href)
            if not code or urlsplit(href).hostname not in ("www.youtube.com","youtube.com"):
                raise ValueError("missing watch ID")
            link = "https://www.youtube-nocookie.com/embed/" + code[1]
            return link, check_player(browser, link)
        finally:
            browser.close()


def decide(row, status, candidates, frames=False):
    next_row = row.copy()
    if status[0]:
        next_row["disabled"] = False
        return next_row, status[1]
    seen = {row["url"]}
    for link in candidates:
        if link in seen:
            continue
        seen.add(link)
        ok, reason = check(link, candidate=True)
        if ok:
            next_row.update(url=link, disabled=False)
            return next_row, "iptv-org " + reason
    try:
        page = garden_page(row["page"])
        if page.name != source_name(row):
            raise ValueError("title changed")
        for link in page.sources:
            if link not in seen:
                ok, reason = check(link, candidate=True)
                if ok:
                    next_row.update(url=link, disabled=False)
                    return next_row, "TV Garden " + reason
    except Exception as exc:
        # Do not allow a parser change to destroy a known iframe or affect other channels.
        next_row["disabled"] = True if row["url"] else row["disabled"]
        return next_row, f"TV Garden skipped ({type(exc).__name__})"
    if not row["url"] and row.get("iframe"):
        if frames:
            try:
                link, playable = find_player(row)
                if playable:
                    next_row.update(iframe=link, disabled=False)
                    return next_row, "iframe video verified"
                next_row["disabled"] = True
                return next_row, "iframe playback rejected"
            except Exception as exc:
                # A runner timeout alone does not prove the user's player is blocked.
                print(f"{row['name']} | playback not confirmed ({type(exc).__name__})")
                # Still check response status and frame restrictions on the stored link.
        try:
            headers, _, _ = curl(row["iframe"], head=True)
            blocked = headers.get("x-frame-options","").lower() in ("deny","sameorigin")
            next_row["disabled"] = row["disabled"] or blocked
            return next_row, "iframe blocked" if blocked else "iframe 200 (playback unconfirmed; state preserved)"
        except Unavailable:
            next_row["disabled"] = True
            return next_row, "iframe unavailable"
    # Retain the failed URL so the next run can also detect its recovery.
    next_row["disabled"] = True
    return next_row, "no replacement"


def summary(row):
    return ("disabled " if row["disabled"] else "") + logged_url(row["url"] or row["iframe"])


def refresh(frames=False, message=None):
    raw = HTML.read_bytes().decode("utf-8")
    after = load(raw)
    # Preserve positions even when a YouTube channel has the same name as a TV station.
    positions = [i for i, row in enumerate(after) if is_tv(row)]
    rows = [after[i] for i in positions]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(check, (r["url"] for r in rows)))
    candidates = {}
    if not all(ok for ok,_ in results):
        try:
            candidates = index_by_name([source_name(r) for r in rows])
        except (Unavailable, ValueError, KeyError, TypeError) as err:
            print("iptv-org skipped:", type(err).__name__)
    changes = []
    def evaluate(item):
        row, status = item
        return decide(row, status, candidates.get(source_name(row), []), frames)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(evaluate, zip(rows, results)))
    for i, row, result, (current, source) in zip(positions, rows, results, outcomes):
        name = row["name"]
        print(f"{name} | HEAD {result[1]} | {source}")
        after[i] = current
        if row != current:
            changes.append((name, f"{name} | {summary(row)} -> {summary(current)} | {source}"))
    new_text = replace(raw, after)
    if new_text != raw:
        if HTML.read_bytes().decode("utf-8") != raw:
            raise RuntimeError("concurrent edit to koreatv.html")
        tmp = HTML.with_suffix(".html.tmp")
        tmp.write_bytes(new_text.encode("utf-8"))
        os.replace(tmp, HTML)
        for _, line in changes:
            log(line)
    if message:
        message.write_text("Refresh channels: " + ", ".join(n for n,_ in changes) + "\n"
                           if changes else "", encoding="utf-8")
    print(f"TV: {len(rows)}, changed: {len(changes)}, disabled: {sum(after[i]['disabled'] for i in positions)}, "
          f"YouTube skipped: {len(after) - len(rows)}")
    return {source_name(row): reason for row, (_, reason) in zip(rows, outcomes)}


def serve():
    """Provide a stable origin for storage and players. Never serve logs or .git."""
    import webbrowser
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Player(BaseHTTPRequestHandler):
        def do_GET(self):
            if urlsplit(self.path).path not in ("/", "/koreatv.html"):
                self.send_error(404)
                return
            content = HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(content)

    with ThreadingHTTPServer(("127.0.0.1",8765),Player) as httpd:
        url = "http://127.0.0.1:8765/koreatv.html"
        print(url, flush=True)
        webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", action="store_true", help="Check embedded players with Playwright")
    parser.add_argument("--message-file", type=Path)
    parser.add_argument("--serve", action="store_true", help="Open local player without refreshing")
    args = parser.parse_args()
    if args.serve:
        serve()
        raise SystemExit(0)
    try:
        refresh(args.frames, args.message_file)
    except Exception as exc:
        log(f"ERROR {type(exc).__name__}")
        raise
