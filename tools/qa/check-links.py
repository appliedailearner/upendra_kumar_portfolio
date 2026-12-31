"""Fail if a page under site/ or the sitemap points to a local file that does not exist (case-sensitive)."""
import html, os, posixpath, re, sys, urllib.parse

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "site")
files, pages = set(), []
for d, _, names in os.walk(ROOT):
    for n in names:
        rel = posixpath.normpath(os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/"))
        files.add(rel)
        if n.endswith(".html"):
            pages.append(rel)
dirs = {posixpath.dirname(f) or "." for f in files}

def missing(base, link):
    link = urllib.parse.unquote(html.unescape(link).split("#")[0].split("?")[0])
    if not link or "${" in link or re.match(r"(?i)([a-z][a-z0-9+.-]*:|//)", link):
        return False
    target = posixpath.normpath(posixpath.join("" if link.startswith("/") else base, link.lstrip("/")))
    return target not in files and target not in dirs

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
        return f.read()

bad = []
for page in pages:
    text = re.sub(r"(?s)<(script|pre|code)\b[^>]*>.*?</\1>|<!--.*?-->", "", read(page))
    bad += [f"{page}: {l}" for l in re.findall(r'(?:href|src)="([^"]*)"', text) if missing(posixpath.dirname(page), l)]
for loc in re.findall(r"<loc>https?://[^/]+/([^<]*)</loc>", read("sitemap.xml")):
    if missing("", "/" + loc):
        bad.append(f"sitemap.xml: {loc}")
print("\n".join(bad) or f"OK: {len(pages)} pages, no broken local links")
sys.exit(1 if bad else 0)
