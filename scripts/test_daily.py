"""Network-free tests for scheduled repair and removal."""
import unittest
from unittest.mock import patch
from scripts import daily as d


class DailyChecks(unittest.TestCase):
    def setUp(self):
        self.row = {"type": "youtube", "mode": "playlist", "channelId": "UC" + "x"*22,
                    "fallbackUrl": d.YOUTUBE + "/@example", "name": "예능"}
        self.state = {}

    def record(self, day, value):
        d.update_health(self.row, value, self.state, day)

    def test_three_distinct_days_and_recovery(self):
        self.record("2026-12-01", False)
        self.record("2026-12-01", False)
        self.record("2026-12-02", None)
        self.record("2026-12-03", False)
        self.assertNotIn("removed", self.row)
        self.record("2026-12-04", False)
        self.assertTrue(self.row["removed"])
        self.record("2026-12-05", True)
        self.assertNotIn("removed", self.row)
        self.assertFalse(self.state)

    def test_success_resets_and_priority_stays(self):
        self.record("a", False)
        self.record("b", True)
        self.assertFalse(self.state)
        self.row["priority"] = True
        for day in "cdefg":
            self.record(day, False)
        self.assertNotIn("removed", self.row)

    def test_confirmed_repair_only(self):
        with patch.object(d, "youtube_page", side_effect=[False, True]):
            self.assertEqual(d.check_address(self.row), (True, d.YOUTUBE + "/channel/" + self.row["channelId"]))
        with patch.object(d, "youtube_page", side_effect=[None, None]):
            self.assertIsNone(d.check_address(self.row)[0])
        with patch.object(d, "youtube_page", side_effect=[False, False]):
            self.assertFalse(d.check_address(self.row)[0])

    def test_priority_reserve(self):
        self.row["priority"] = True
        body = b'{"contentId":"abcdefghijk"},{"contentId":"lmnopqrstuv"}'
        with patch.object(d, "youtube_page", return_value=True), \
             patch.object(d.tv, "curl", return_value=({}, body, "")), \
             patch.object(d, "video_status", return_value=True) as probe:
            self.assertEqual(d.check_youtube(self.row)[2], "lmnopqrstuv")
            probe.assert_called_once_with(self.row["channelId"], "lmnopqrstuv")

    def test_runner_errors_are_not_channel_failures(self):
        self.assertIsNone(d.tv_result({"disabled": True}, "iframe 200 (playback unconfirmed; state preserved)"))
        self.assertIsNone(d.tv_result({"disabled": True}, "TV Garden skipped (ValueError)"))
        self.assertFalse(d.tv_result({"disabled": True}, "no replacement"))

    def test_oembed_rejects_other_publishers(self):
        data = {"type": "video", "provider_name": "YouTube", "html": "/embed/abcdefghijk",
                "author_url": self.row["fallbackUrl"]}
        with patch.object(d.tv, "curl", return_value=({}, d.json.dumps(data), "")):
            self.assertTrue(d.public_embed(self.row, "abcdefghijk"))
        data["author_url"] = "https://www.youtube.com/@unrelated"
        with patch.object(d.tv, "curl", return_value=({}, d.json.dumps(data), "")):
            self.assertFalse(d.public_embed(self.row, "abcdefghijk"))
