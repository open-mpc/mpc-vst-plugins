#!/usr/bin/env python3
"""tools/catalog_browse.py: the v2 site's browse index, offline (a fake fetch, no network)."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import catalog_browse  # noqa: E402

FIX = os.path.join(HERE, "catalog_site", "fixture-catalog.json")


class BrowseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_screenshots_are_fetched_once_and_failures_only_warn(self):
        plugins = [{"id": "a", "screenshot": "https://x/a.png"}, {"id": "b", "screenshot": "https://x/b.png"},
                   {"id": "c"}, {"id": "d", "screenshot": "http://x/d.png"}]
        calls = []

        def get(url):
            calls.append(url)
            if url.endswith("b.png"):
                raise OSError("boom")
            return b"img"
        cache = os.path.join(self.tmp, "shots")
        self.assertEqual(catalog_browse.fetch_screenshots(plugins, cache, get), 1)
        self.assertEqual(sorted(os.listdir(cache)), ["a"])          # no .part left, none for http or missing
        self.assertEqual(catalog_browse.fetch_screenshots(plugins, cache, get), 0)   # only b is tried again, and fails again
        self.assertEqual(calls.count("https://x/a.png"), 1)
        self.assertEqual(calls.count("https://x/b.png"), 2)

    def test_it_writes_the_index_the_page_and_the_sheets(self):
        out = os.path.join(self.tmp, "v2")
        catalog_browse.main(["--catalog", FIX, "--out", out, "--cache", os.path.join(self.tmp, "c"), "--no-fetch"])
        for f in ("index.html", "app.js", "app.css", "browse.json"):
            self.assertTrue(os.path.exists(os.path.join(out, f)), f)
        idx = json.load(open(os.path.join(out, "browse.json")))
        ids = {e["id"] for e in idx["entries"]}
        cat = json.load(open(FIX))
        self.assertTrue(ids >= {p["id"] for p in cat["plugins"] if p.get("versions")})
        self.assertEqual([x["slug"] for x in idx["pages"]][-1], "support")   # the Guides group, in menu order
        self.assertTrue(idx["support"]["url"].startswith("https://") and idx["support"]["goal"] > 0)   # the Support card
        self.assertTrue(idx["apps"] and all(a["platforms"] and a["release"].startswith("https://") for a in idx["apps"]))   # Companion Apps
        self.assertIn("android", idx["platformNames"])
        self.assertFalse(idx["counts"])                              # --no-fetch: no community counts
        self.assertTrue(all(e["t"] == -1 for e in idx["entries"]))   # and no thumbnails


class TipTest(unittest.TestCase):
    def test_only_the_accepted_tip_jars_reach_the_index(self):
        import build
        ok = lambda u: bool(build.TIP_RE.match(u))
        for u in ("https://ko-fi.com/sd88me", "https://github.com/sponsors/x", "https://www.patreon.com/x", "https://paypal.me/x"):
            self.assertTrue(ok(u), u)
        for u in ("http://ko-fi.com/x", "https://evil.example/ko-fi.com/x", "https://ko-fi.com/", "javascript:alert(1)", "https://ko-fi.com.evil.example/x"):
            self.assertFalse(ok(u), u)


if __name__ == "__main__":
    unittest.main()
