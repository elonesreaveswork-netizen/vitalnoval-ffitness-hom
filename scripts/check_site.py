#!/usr/bin/env python3
"""Dependency-free checks for VitalNoval's static HTML pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys

ROOT = Path(__file__).resolve().parents[1]
SKIP_SCHEMES = {"http", "https", "mailto", "tel", "data", "javascript"}

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.ids = set()
        self.images_without_alt = []
        self.has_title = False
        self.has_lang = False
        self.has_viewport = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html" and attrs.get("lang"):
            self.has_lang = True
        if tag == "title":
            self.has_title = True
        if tag == "meta" and attrs.get("name", "").lower() == "viewport":
            self.has_viewport = True
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "img" and "alt" not in attrs:
            self.images_without_alt.append(self.getpos()[0])
        for key in ("href", "src"):
            value = attrs.get(key)
            if value:
                self.refs.append((key, value, self.getpos()[0]))

def main():
    pages = sorted(ROOT.glob("*.html"))
    errors = []
    warnings = []
    if not pages:
        print("ERROR: no top-level HTML pages found")
        return 1

    parsed = {}
    for page in pages:
        parser = PageParser()
        try:
            parser.feed(page.read_text(encoding="utf-8"))
            parser.close()
        except (OSError, UnicodeError) as exc:
            errors.append(f"{page.name}: cannot read/parse: {exc}")
            continue
        parsed[page.resolve()] = parser
        if not parser.has_lang:
            errors.append(f"{page.name}: missing html lang attribute")
        if not parser.has_title:
            errors.append(f"{page.name}: missing title element")
        if not parser.has_viewport:
            warnings.append(f"{page.name}: missing responsive viewport meta tag")
        for line in parser.images_without_alt:
            errors.append(f"{page.name}:{line}: image missing alt attribute")

    for page_path, parser in parsed.items():
        for kind, raw, line in parser.refs:
            parts = urlsplit(raw.strip())
            if parts.scheme.lower() in SKIP_SCHEMES or raw.startswith("//"):
                continue
            target_text = unquote(parts.path)
            if target_text:
                target = (page_path.parent / target_text).resolve()
                if not target.exists():
                    errors.append(f"{page_path.name}:{line}: broken {kind} target: {raw}")
                    continue
                if parts.fragment and target.suffix.lower() == ".html":
                    target_parser = parsed.get(target)
                    if target_parser is None:
                        target_parser = PageParser()
                        try:
                            target_parser.feed(target.read_text(encoding="utf-8"))
                            target_parser.close()
                        except (OSError, UnicodeError):
                            errors.append(f"{page_path.name}:{line}: cannot inspect anchor target: {raw}")
                            continue
                    if unquote(parts.fragment) not in target_parser.ids:
                        errors.append(f"{page_path.name}:{line}: missing anchor target: {raw}")
            elif parts.fragment and unquote(parts.fragment) not in parser.ids:
                errors.append(f"{page_path.name}:{line}: missing same-page anchor: {raw}")

    print(f"Checked {len(parsed)} HTML page(s).")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAILED: {len(errors)} issue(s), {len(warnings)} warning(s).")
        return 1
    print(f"PASSED: no broken local links/assets or required metadata issues; {len(warnings)} warning(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
