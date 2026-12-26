"""Generated public pages bake taxlib figures and keep crawl metadata intact."""
import json
import re
import unittest
from pathlib import Path

from helpers import ROOT  # noqa: F401
import taxlib as T

PUBLIC = ROOT / "public"
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
TAKE_RE = re.compile(r'id="out-takehome">(\$[0-9,]+)')
CANON_RE = re.compile(r'rel="canonical" href="([^"]+)"')


class GeneratedSiteTests(unittest.TestCase):
    def test_homepage_bakes_default_800_day_rate(self):
        html = (PUBLIC / "index.html").read_text(encoding="utf-8")
        expected = T.fmt_aud(T.calculate("day", 800)["takeHome"])
        match = TAKE_RE.search(html)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), expected)
        self.assertIn("FY2026-27", html)

    def test_day_rate_preset_matches_taxlib(self):
        html = (PUBLIC / "800-day-rate" / "index.html").read_text(encoding="utf-8")
        r = T.calculate("day", 800)
        self.assertIn(T.fmt_aud(r["takeHome"]), html)
        self.assertIn(T.fmt_aud(r["tax"]), html)
        self.assertIn(T.fmt_aud(r["medicare"]), html)

    def test_salary_and_hourly_presets_match_taxlib(self):
        salary = (PUBLIC / "80000-salary-after-tax" / "index.html").read_text(encoding="utf-8")
        hourly = (PUBLIC / "100-hourly-rate" / "index.html").read_text(encoding="utf-8")
        self.assertIn(T.fmt_aud(T.calculate("employee", 80000)["takeHome"]), salary)
        self.assertIn(T.fmt_aud(T.calculate("hourly", 100)["takeHome"]), hourly)

    def test_titles_are_present_and_unique(self):
        seen = {}
        for path in PUBLIC.rglob("*.html"):
            match = TITLE_RE.search(path.read_text(encoding="utf-8"))
            self.assertIsNotNone(match, path)
            title = " ".join(match.group(1).split()).lower()
            self.assertTrue(title, path)
            self.assertNotIn(title, seen, f"{path} duplicates {seen.get(title)}")
            seen[title] = path

    def test_indexable_pages_have_canonicals_and_json_ld(self):
        for path in [PUBLIC / "index.html", PUBLIC / "800-day-rate" / "index.html"]:
            html = path.read_text(encoding="utf-8")
            self.assertRegex(html, CANON_RE)
            self.assertIn('application/ld+json', html)
            self.assertIn("FAQPage", html)
            self.assertIn("WebApplication", html)

    def test_sitemap_urls_exist_and_robots_allows_crawl(self):
        robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn("Sitemap:", robots)
        sitemap = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
        locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
        self.assertGreaterEqual(len(locs), 53)
        host = T.CONFIG["base_url"].rstrip("/")
        for loc in locs:
            path = loc[len(host):] or "/"
            target = PUBLIC / "index.html" if path == "/" else PUBLIC / path.strip("/") / "index.html"
            self.assertTrue(target.exists(), loc)

    def test_404_is_noindex(self):
        html = (PUBLIC / "404.html").read_text(encoding="utf-8")
        self.assertIn("noindex", html)

    def test_config_js_matches_cfg_json(self):
        cfg = json.loads((ROOT / "scripts" / "cfg.json").read_text(encoding="utf-8"))
        text = (PUBLIC / "config.js").read_text(encoding="utf-8")
        self.assertIn(cfg["base_url"], text)
        self.assertIn('"default_fy": "2026-27"', text)

    def test_compare_scenario_pages_bake_breakeven_and_schema(self):
        salary_page = PUBLIC / "120000-salary-vs-contractor" / "index.html"
        day_page = PUBLIC / "800-day-rate-vs-payg" / "index.html"
        salary_html = salary_page.read_text(encoding="utf-8")
        day_html = day_page.read_text(encoding="utf-8")
        be = T.solve_breakeven_contractor_day_rate(120000, 220, 0, "2026-27")
        self.assertIn(T.fmt_aud2(be), salary_html)
        self.assertIn("$0", salary_html)
        self.assertNotIn("$-0", salary_html)
        self.assertIn("Contractor vs PAYG", salary_html)
        self.assertIn("Cash to pocket (after super)", salary_html)
        self.assertIn("Total package (cash + super)", salary_html)
        self.assertIn("Net difference (contractor cash after super − PAYG total package)", salary_html)
        self.assertNotIn("PAYG cash + super", salary_html)
        self.assertNotIn("Take-home + super", salary_html)
        self.assertIn("not affiliated with or endorsed by the Australian Taxation Office (ATO)", salary_html)
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn("not affiliated with or endorsed by the Australian Taxation Office (ATO)", home)
        self.assertIn("FAQPage", salary_html)
        self.assertIn("WebApplication", salary_html)
        self.assertIn("BreadcrumbList", salary_html)
        self.assertIn('data-preset-mode="compare"', salary_html)
        equiv = T.solve_payg_salary_for_contractor(800, 220, 0, "2026-27")
        self.assertIn(T.fmt_aud(equiv), day_html)
        presets = (PUBLIC / "presets" / "index.html").read_text(encoding="utf-8")
        self.assertIn("/120000-salary-vs-contractor/", presets)
        self.assertIn("/800-day-rate-vs-payg/", presets)
        self.assertIn("/1000-day-rate-vs-payg/", presets)
        self.assertIn("/200000-salary-vs-contractor/", presets)


if __name__ == "__main__":
    unittest.main()
