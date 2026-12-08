#!/usr/bin/env python3
"""Static checks for index.html (standard library only).

Usage: python3 tests/check_index.py [path/to/index.html]
Exit code 0 when every check passes, 1 otherwise.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}
LABELS = ["Places.", "Hikes.", "Ferries.", "Road messages.", "Weather.",
          "Northern lights.", "Day plan.", "Offline."]
REQUIRED_IDS = ["features", "get-the-app", "screenshots"]
ALLOWED_EXTERNAL = ("mailto:hei@lofotencompanion.com",)
ALLOWED_PREFIXES = ("https://play.google.com/store/apps/details?id=",)
TRACKERS = ["google-analytics", "googletagmanager", "gtag(", "plausible",
            "matomo", "facebook.net", "fbq(", "hotjar", "clarity.ms",
            "segment.", "umami"]
EXTERNAL = re.compile(r"^\s*(https?:|//)", re.I)


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors = []
        self.stack = []
        self.counts = {}
        self.ids = []
        self.tags = []          # (tag, attrs dict, ancestors tuple)
        self.style_text = []
        self.html_lang = None
        self.has_charset = False
        self.feature_li = 0
        self.feature_labels = []
        self._strong_in_feature_li = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        self.counts[tag] = self.counts.get(tag, 0) + 1
        if "id" in a:
            self.ids.append(a["id"])
        self.tags.append((tag, a, tuple(t for t, _ in self.stack)))
        if tag == "html":
            self.html_lang = a.get("lang")
        if tag == "meta" and a.get("charset", "").lower() == "utf-8":
            self.has_charset = True
        in_features_section = any(
            t == "section" and x.get("id") == "features" for t, x in self.stack)
        if tag == "li" and in_features_section:
            self.feature_li += 1
        if tag == "strong" and in_features_section and self.stack \
                and self.stack[-1][0] == "li":
            self._strong_in_feature_li = []
        if tag not in VOID:
            self.stack.append((tag, a))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.errors.append(f"<{tag}/> is not a void element and must be closed explicitly")
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            self.errors.append(f"end tag </{tag}> for void element (line {self.getpos()[0]})")
            return
        if not self.stack:
            self.errors.append(f"orphan end tag </{tag}> (line {self.getpos()[0]})")
            return
        open_tag = self.stack[-1][0]
        if open_tag != tag:
            self.errors.append(
                f"</{tag}> closes <{open_tag}> (line {self.getpos()[0]}): misnested or unclosed")
            if any(t == tag for t, _ in self.stack):
                while self.stack and self.stack[-1][0] != tag:
                    self.stack.pop()
                self.stack.pop()
            return
        self.stack.pop()
        if tag == "strong" and self._strong_in_feature_li is not None:
            self.feature_labels.append("".join(self._strong_in_feature_li).strip())
            self._strong_in_feature_li = None

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "style":
            self.style_text.append(data)
        if self._strong_in_feature_li is not None:
            self._strong_in_feature_li.append(data)


def check(source):
    failures = []
    fail = failures.append

    if not re.match(r"\s*<!doctype html>", source, re.I):
        fail("1: document does not start with <!doctype html>")

    p = Collector()
    p.feed(source)
    p.close()

    if p.html_lang != "en":
        fail(f'2: <html lang="en"> expected, found lang={p.html_lang!r}')

    if p.counts.get("h1", 0) != 1:
        fail(f"3: exactly one <h1> expected, found {p.counts.get('h1', 0)}")
    if p.counts.get("title", 0) != 1:
        fail(f"3: exactly one <title> expected, found {p.counts.get('title', 0)}")
    if not p.has_charset:
        fail('3: <meta charset="utf-8"> missing')

    for e in p.errors:
        fail(f"4: {e}")
    if p.stack:
        fail("4: unclosed elements at end of document: "
             + ", ".join(f"<{t}>" for t, _ in p.stack))

    seen = set()
    for i in p.ids:
        if i in seen:
            fail(f'5: duplicate id="{i}"')
        seen.add(i)
    for i in REQUIRED_IDS:
        if i not in seen:
            fail(f'5: id="{i}" missing')

    for label in LABELS:
        if label not in p.feature_labels:
            fail(f"6: feature label <strong>{label}</strong> missing in a <li> of #features")
    if p.feature_li != 8:
        fail(f"6: exactly 8 <li> expected in #features, found {p.feature_li}")

    if "Coming soon to Google Play" not in source:
        fail('7: text "Coming soon to Google Play" missing')
    for tag, a, _ in p.tags:
        if tag == "a" and "href" in a:
            href = a["href"].strip()
            if href in ("", "#") or href.lower().startswith("javascript:"):
                fail(f'7: dead link <a href="{a["href"]}">')

    for tag, attr in (("script", "src"), ("link", "href"), ("img", "src"),
                      ("source", "src"), ("iframe", "src")):
        for t, a, _ in p.tags:
            if t == tag and EXTERNAL.match(a.get(attr, "")):
                fail(f'8: external resource <{tag} {attr}="{a[attr]}">')
    if p.counts.get("script"):
        fail("8: <script> is not allowed")
    if p.counts.get("iframe"):
        fail("8: <iframe> is not allowed")
    style = "".join(p.style_text)
    if "@import" in style.lower():
        fail("8: @import in <style>")
    if "@font-face" in style.lower():
        fail("8: @font-face in <style>")
    if re.search(r"url\(\s*['\"]?\s*(https?:|//)", style, re.I):
        fail("8: external url() in <style>")

    for t, a, _ in p.tags:
        if t != "a" or "href" not in a:
            continue
        href = a["href"].strip()
        if href.startswith("./") or href in ALLOWED_EXTERNAL \
                or href.startswith(ALLOWED_PREFIXES):
            continue
        if re.match(r"^[a-z][a-z0-9+.-]*:|^//", href, re.I):
            fail(f'9: external link not on the allow list: "{href}"')

    if "http://" in source.lower():
        fail("10: http:// found in the document")
    low = source.lower()
    for s in TRACKERS:
        if s in low:
            fail(f'10: tracker string "{s}" found')

    return failures


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 \
        else Path(__file__).resolve().parent.parent / "index.html"
    failures = check(path.read_text(encoding="utf-8"))
    if failures:
        print(f"FAIL {path}")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"OK {path}: all 10 checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
