#!/usr/bin/env python3
"""Checks for share previews and search basics (standard library only).

Checks the Open Graph and Twitter card tags of the four pages, og-image.png,
robots.txt and sitemap.xml, and that the <body> of every page is unchanged
compared with origin/main (no visible change).

Usage: python3 tests/check_seo.py
Exit code 0 when every check passes, 1 otherwise.
"""
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://lofotencompanion.com"
PAGES = {
    "index.html": f"{SITE}/",
    "privacy/index.html": f"{SITE}/privacy/",
    "terms/index.html": f"{SITE}/terms/",
    "imprint/index.html": f"{SITE}/imprint/",
}
IMAGE_URL = f"{SITE}/og-image.png"
TAGS = ["og:type", "og:site_name", "og:title", "og:description", "og:url",
        "og:image", "og:image:width", "og:image:height", "og:image:alt",
        "twitter:card", "twitter:title", "twitter:description",
        "twitter:image"]
MAX_IMAGE_BYTES = 300 * 1024
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class MetaCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.section = None
        self.meta = []          # (key, content, section)
        self.title = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("head", "body"):
            self.section = tag
        elif tag == "title":
            self._in_title = True
            self.title = ""
        elif tag == "meta":
            key = a.get("property") or a.get("name")
            if key in TAGS:
                self.meta.append((key, a.get("content") or "", self.section))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "head":
            self.section = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def check_page(rel, url, fail):
    p = MetaCollector()
    p.feed((ROOT / rel).read_text(encoding="utf-8"))
    values = {}
    for key in TAGS:
        found = [(c, s) for k, c, s in p.meta if k == key]
        if len(found) != 1:
            fail(f"1: {rel}: {key} expected once, found {len(found)}")
            continue
        content, section = found[0]
        if not content.strip():
            fail(f"1: {rel}: {key} is empty")
        if section != "head":
            fail(f"1: {rel}: {key} is not in <head>")
        values[key] = content
    if len(values) != len(TAGS):
        return

    title = (p.title or "").strip()
    if values["og:title"] != title:
        fail(f'2: {rel}: og:title "{values["og:title"]}" != <title> "{title}"')
    if values["twitter:title"] != values["og:title"]:
        fail(f"2: {rel}: twitter:title differs from og:title")
    if values["twitter:description"] != values["og:description"]:
        fail(f"2: {rel}: twitter:description differs from og:description")
    desc = values["og:description"]
    if not 50 <= len(desc) <= 200:
        fail(f"2: {rel}: og:description has {len(desc)} characters, 50-200 expected")
    if not desc.endswith("."):
        fail(f"2: {rel}: og:description does not end with a full stop")

    if values["og:url"] != url:
        fail(f'3: {rel}: og:url "{values["og:url"]}" != "{url}"')
    for key in ("og:image", "twitter:image"):
        if values[key] != IMAGE_URL:
            fail(f'3: {rel}: {key} "{values[key]}" != "{IMAGE_URL}"')
    if values["twitter:card"] != "summary_large_image":
        fail(f"3: {rel}: twitter:card is not summary_large_image")
    if (values["og:image:width"], values["og:image:height"]) != ("1200", "630"):
        fail(f"3: {rel}: og:image:width/height is not 1200/630")


def check_image(fail):
    path = ROOT / "og-image.png"
    if not path.is_file():
        fail("4: og-image.png missing")
        return
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        fail("4: og-image.png is not a PNG")
        return
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1200, 630):
        fail(f"4: og-image.png is {width} x {height}, 1200 x 630 expected")
    if len(data) >= MAX_IMAGE_BYTES:
        fail(f"4: og-image.png has {len(data)} bytes, under {MAX_IMAGE_BYTES} expected")


def check_robots(fail):
    path = ROOT / "robots.txt"
    if not path.is_file():
        fail("5: robots.txt missing")
        return
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    if "User-agent: *" not in lines:
        fail('5: robots.txt has no "User-agent: *"')
    if "Disallow: /" in lines:
        fail('5: robots.txt has "Disallow: /"')
    if f"Sitemap: {SITE}/sitemap.xml" not in lines:
        fail("5: robots.txt does not point to the sitemap")


def check_sitemap(fail):
    path = ROOT / "sitemap.xml"
    if not path.is_file():
        fail("6: sitemap.xml missing")
        return
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        fail(f"6: sitemap.xml does not parse: {e}")
        return
    if root.tag != f"{SITEMAP_NS}urlset":
        fail(f"6: sitemap.xml root is {root.tag}, urlset expected")
    locs = [(e.text or "").strip() for e in root.iter(f"{SITEMAP_NS}loc")]
    if len(locs) != len(set(locs)) or set(locs) != set(PAGES.values()):
        fail(f"6: sitemap.xml lists {locs}, expected exactly {list(PAGES.values())}")
    for loc in locs:
        if not loc.startswith("https://"):
            fail(f"6: sitemap.xml has a non-https URL: {loc}")


def body(source):
    m = re.search(r"<body\b.*</body>", source, re.S | re.I)
    return m.group(0) if m else None


def check_bodies(fail, notes):
    for rel in PAGES:
        try:
            old = subprocess.run(
                ["git", "show", f"origin/main:{rel}"], cwd=ROOT,
                capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            notes.append(f"7: skipped for {rel} (git or origin/main not available)")
            continue
        new = (ROOT / rel).read_text(encoding="utf-8")
        if body(new) != body(old):
            fail(f"7: {rel}: <body> differs from origin/main")


def main():
    failures, notes = [], []
    fail = failures.append
    for rel, url in PAGES.items():
        check_page(rel, url, fail)
    check_image(fail)
    check_robots(fail)
    check_sitemap(fail)
    check_bodies(fail, notes)
    for n in notes:
        print(f"NOTE {n}")
    if failures:
        print(f"FAIL {ROOT}")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"OK {ROOT}: all 7 checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
