#!/usr/bin/env python3
"""Dependency-free structural and accessibility smoke checks for the portfolio."""
from __future__ import annotations
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "index.html"
CSS_FILE = ROOT / "assets" / "styles.css"
JS_FILE = ROOT / "assets" / "main.js"

class PortfolioParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.fragments, self.resources, self.errors = [], [], [], []
        self.images = self.h1_count = self.title_count = 0
        self.lang = self.description = ""
        self.main_count = self.nav_count = self.header_count = self.footer_count = 0
        self.button = None
        self.button_text = []
        self.button_count = 0

    def handle_starttag(self, tag, attrs):
        d = {k: v or "" for k, v in attrs}
        if tag == "html": self.lang = d.get("lang", "")
        if "id" in d: self.ids.append(d["id"])
        if tag == "a":
            href = d.get("href", "")
            if href.startswith("#") and len(href) > 1: self.fragments.append(href[1:])
            elif href and not urlparse(href).scheme and not href.startswith("//"):
                self.resources.append(href.split("?", 1)[0].split("#", 1)[0])
            if d.get("target") == "_blank":
                rel = set(d.get("rel", "").lower().split())
                if not {"noopener", "noreferrer"}.intersection(rel):
                    self.errors.append(f"New-tab link lacks rel protection: {href}")
        if tag in {"link", "script"}:
            src = d.get("href" if tag == "link" else "src", "")
            if src and not urlparse(src).scheme and not src.startswith("//"):
                self.resources.append(src.split("?", 1)[0].split("#", 1)[0])
        if tag == "img":
            self.images += 1
            if "alt" not in d: self.errors.append(f"Image missing alt attribute: {d.get('src', '(unknown)')}")
        if tag == "button":
            self.button, self.button_text = d, []
            if not d.get("type"): self.errors.append("Button missing explicit type attribute.")
        if tag == "h1": self.h1_count += 1
        if tag == "title": self.title_count += 1
        if tag == "meta" and d.get("name", "").lower() == "description":
            self.description = d.get("content", "").strip()
        if tag == "main": self.main_count += 1
        if tag == "nav": self.nav_count += 1
        if tag == "header": self.header_count += 1
        if tag == "footer": self.footer_count += 1

    def handle_data(self, data):
        if self.button is not None: self.button_text.append(data.strip())

    def handle_endtag(self, tag):
        if tag == "button" and self.button is not None:
            label = self.button.get("aria-label", "").strip() or " ".join(x for x in self.button_text if x)
            if not label: self.errors.append("Button has no accessible name.")
            self.button_count += 1
            self.button, self.button_text = None, []

def main():
    for path in (HTML_FILE, CSS_FILE, JS_FILE):
        if not path.is_file():
            print(f"FAIL: required file missing: {path.relative_to(ROOT)}")
            return 1
    p = PortfolioParser()
    p.feed(HTML_FILE.read_text(encoding="utf-8"))
    p.close()
    duplicates = sorted(k for k, n in Counter(p.ids).items() if n > 1)
    if duplicates: p.errors.append("Duplicate IDs: " + ", ".join(duplicates))
    broken = sorted(set(p.fragments) - set(p.ids))
    if broken: p.errors.append("Broken in-page links: " + ", ".join(broken))
    missing = []
    root = ROOT.resolve()
    for item in sorted(set(p.resources)):
        if not item: continue
        target = (ROOT / item).resolve()
        if not target.is_relative_to(root) or not target.exists(): missing.append(item)
    if missing: p.errors.append("Missing/unsafe local resources: " + ", ".join(missing))
    if not p.lang: p.errors.append("Document language is not declared.")
    if p.h1_count != 1: p.errors.append(f"Expected exactly one h1; found {p.h1_count}.")
    if p.title_count != 1: p.errors.append(f"Expected exactly one title; found {p.title_count}.")
    if not p.description: p.errors.append("Non-empty meta description is required.")
    if p.main_count != 1: p.errors.append(f"Expected one main landmark; found {p.main_count}.")
    if not (p.nav_count and p.header_count and p.footer_count):
        p.errors.append("Expected header, navigation, and footer landmarks.")
    css = CSS_FILE.read_text(encoding="utf-8")
    if css.count("{") != css.count("}"): p.errors.append("CSS brace counts do not balance.")
    if p.errors:
        print("Portfolio validation failed:")
        for error in p.errors: print(" - " + error)
        return 1
    print(f"Portfolio validation passed: {len(p.ids)} IDs, {p.images} images, "
          f"{len(p.fragments)} in-page links, {len(p.resources)} local resources, "
          f"{p.button_count} buttons.")
    print("Checked landmarks, metadata, local references, image alternatives, new-tab link protection, and CSS balance.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
