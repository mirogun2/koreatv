"""Offline regression checks. No streams are opened."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from scripts import refresh as r


class Tests(unittest.TestCase):
    def setUp(self):
        self.text = r.HTML.read_text(encoding="utf-8")
        self.rows = r.load(self.text)
        self.row = dict(self.rows[0], url="https://example.org/old.m3u8", disabled=False)
        self.missing = (False, "HTTP 404")
        self.page = SimpleNamespace(name=r.source_name(self.row), sources=[])

    def test_fixed_keys(self):
        self.assertEqual([row["name"] for row in self.rows if r.is_tv(row)], [
            "EBS 1 교육", "EBS 2 교육", "MBC 실시간", "SBS 실시간", "TV조선 예능", "tvN 예능방송",
            "연합 뉴스", "어서와 한국은"
        ])
        self.assertEqual(r.replace(self.text, self.rows), self.text)
        self.rows[0]["name"] += "?"
        with self.assertRaises(ValueError):
            r.replace(self.text, self.rows)

    def test_display_names_keep_station_keys(self):
        for row, key in zip(self.rows[2:4], ("HLCQ-DTV", "HLDP-DTV")):
            self.assertEqual(r.source_name(row), key)
            page = SimpleNamespace(name=key, sources=["https://example.org/recovered.m3u8"])
            with patch.object(r, "garden_page", return_value=page), patch.object(r, "check", return_value=(True, "200")):
                recovered, _ = r.decide(row, self.missing, [])
                self.assertEqual(recovered["url"], page.sources[0])
                self.assertEqual(recovered["name"], row["name"])
                self.assertEqual(r.source_name(recovered), key)

    def test_head(self):
        with patch.object(r,"curl",return_value=({"content-type":"text/html"},b"", "")) as req:
            self.assertFalse(r.check(self.row["url"])[0])
            req.assert_called_once_with(self.row["url"],head=True)
        with patch.object(r,"curl",return_value=({"content-type":"video/MP2T"},b"", "")):
            self.assertTrue(r.check(self.row["url"])[0])
        with patch.object(r,"curl",return_value=({"content-type":"application/x-mpegURL"},b"HTML","")):
            self.assertFalse(r.check(self.row["url"],True)[0])

    def test_alternatives(self):
        url = "https://example.org/new.m3u8"
        with patch.object(r,"check",return_value=(True,"200")), patch.object(r,"garden_page") as garden:
            changed,_ = r.decide(self.row,self.missing,[url])
            self.assertEqual(changed["url"],url)
            garden.assert_not_called()
            self.page.sources = [url]
            garden.return_value = self.page
            self.assertEqual(r.decide(self.row,self.missing,[])[0],changed)
            garden.side_effect = ValueError("changed layout")
            skipped,_ = r.decide(self.row,self.missing,[])
            self.assertTrue(skipped["disabled"])
            self.assertEqual(skipped["url"],self.row["url"])

    def test_retry(self):
        with patch.object(r,"garden_page",return_value=self.page):
            disabled,_ = r.decide(self.row,self.missing,[])
            self.assertTrue(disabled["disabled"])
            recovered,_ = r.decide(disabled,(True,"200"),[])
            self.assertEqual(recovered,self.row)
            frame = dict(self.row,url="",iframe="https://www.youtube-nocookie.com/embed/abcdefghijk")
            with patch.object(r,"find_player",return_value=(frame["iframe"],False)):
                rejected,_ = r.decide(frame,self.missing,[],True)
                self.assertTrue(rejected["disabled"])
            with patch.object(r,"find_player",return_value=(frame["iframe"],True)):
                self.assertEqual(r.decide(rejected,self.missing,[],True)[0],frame)

    def test_runner_does_not_override_viewer_on_embed_only_errors(self):
        link = "https://www.youtube-nocookie.com/embed/abcdefghijk"
        page = SimpleNamespace(name=r.source_name(self.row), sources=[])
        browser = MagicMock()
        browser.new_page.return_value.evaluate.return_value = 150
        with patch.dict(r.os.environ, {"GITHUB_ACTIONS":"true"}):
            with self.assertRaises(r.Unavailable):
                r.check_player(browser, link)
            with patch.object(r,"garden_page",return_value=page), \
                 patch.object(r,"find_player",side_effect=r.Unavailable("runner only")), \
                 patch.object(r,"curl",return_value=({},b"",link)) as head:
                for disabled in (False, True):
                    frame = dict(self.row,url="",iframe=link,disabled=disabled)
                    self.assertEqual(r.decide(frame,self.missing,[],True)[0],frame)
                head.return_value=({"x-frame-options":"DENY"},b"",link)
                self.assertTrue(r.decide(dict(frame,disabled=False),self.missing,[],True)[0]["disabled"])
            browser.new_page.return_value.evaluate.return_value = 100
            self.assertFalse(r.check_player(browser, link))
        with patch.dict(r.os.environ, {"GITHUB_ACTIONS":"false"}):
            browser.new_page.return_value.evaluate.return_value = 150
            self.assertFalse(r.check_player(browser, link))

    def test_markup(self):
        page = r.Garden()
        page.feed('<title>ABC'+r.SUFFIX+'</title><video id="vast-ad-video" src="ad.m3u8"></video>'
                  '<video><source src="/ok.m3u8"></video><source src="/other.mp4">')
        self.assertEqual(page.sources,["/ok.m3u8"])
        self.assertEqual(page.name,"ABC")

    def test_skip_youtube_even_when_tv_changes(self):
        youtube = [row for row in self.rows if row.get("type") == "youtube"]
        self.assertEqual(len(youtube), 19)
        self.assertEqual([row["name"] for row in youtube[:2]], ["나는 자연인이다", "KBS 교양"])
        self.assertEqual([row["name"] for row in youtube if row["mode"]=="live"], ["YTN 뉴스", "연합뉴스TV"])
        self.assertEqual([youtube[i]["name"] for i in (0,6,15)], [
            "나는 자연인이다", "MBC 옛날예능", "SBS 옛날예능"
        ])
        self.assertEqual(len({row["channelId"] for row in youtube}), len(youtube))
        for row in youtube:
            self.assertRegex(row["channelId"], r"^UC[A-Za-z0-9_-]{22}$")
            self.assertIn(row["mode"], ("playlist", "live"))
            self.assertTrue(row["fallbackUrl"].startswith("https://www.youtube.com/"))
        # Deliberately share a name and put YouTube entries on both sides of the TV row.
        tv = dict(self.row, sourceName=youtube[0]["name"], name=youtube[0]["name"], title=youtube[0]["name"] + r.SUFFIX)
        mixed = [youtube[0], tv, *youtube[1:]]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "mixed.html"
            path.write_text(r.ARRAY.sub(lambda m: m[1] + r.dump(mixed) + m[3], self.text),
                            encoding="utf-8")
            with patch.object(r, "HTML", path), patch.object(r, "log"), \
                 patch.object(r, "check", return_value=self.missing) as check, \
                 patch.object(r, "index_by_name", return_value={}) as index, \
                 patch.object(r, "decide", return_value=(dict(tv, disabled=True), "offline")) as decide:
                r.refresh(frames=True)
                check.assert_called_once_with(tv["url"])
                index.assert_called_once_with([tv["name"]])
                decide.assert_called_once_with(tv, self.missing, [], True)
            updated = path.read_text(encoding="utf-8")
            mixed[1]["disabled"] = True
            self.assertEqual(r.load(updated), mixed)
            mixed[0]["disabled"] = True
            with self.assertRaises(ValueError):
                r.replace(updated, mixed)

    def test_changes_only(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.html"
            log=Path(tmp)/"test.log"
            msg=Path(tmp)/"test.txt"
            rows=[dict(row, disabled=False, url=self.row["url"]) if r.is_tv(row) else row for row in self.rows]
            path.write_text(r.replace(self.text,rows),encoding="utf-8",newline="\n")
            with patch.object(r,"HTML",path), patch.object(r,"LOG",log), \
                 patch.object(r,"check",return_value=(True,"200")), patch.object(r,"index_by_name",return_value={}):
                r.refresh(message=msg)
                self.assertFalse(log.exists())
                self.assertFalse(msg.read_bytes())
                rows[0]["disabled"]=True
                path.write_text(r.replace(self.text,rows),encoding="utf-8",newline="\n")
                r.refresh(message=msg)
                self.assertIn(rows[0]["name"],msg.read_text(encoding="utf-8"))
                once=log.read_bytes()
                r.refresh(message=msg)
                self.assertEqual(once,log.read_bytes())
                self.assertFalse(msg.read_bytes())


if __name__ == "__main__":
    unittest.main()
