# -*- coding: utf-8 -*-
"""站点审计：检查构建产物中的内部链接与图片引用是否全部可达。"""
import os, re, sys
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
LINK_RE = re.compile(r'(?:href|src)="([^"]+)"')
bad = []
total_links = 0
pages = 0

for dirpath, _, files in os.walk(SITE):
    for f in files:
        if not f.endswith(".html"):
            continue
        pages += 1
        p = os.path.join(dirpath, f)
        with open(p, encoding="utf-8") as fh:
            html = fh.read()
        for raw in LINK_RE.findall(html):
            if raw.startswith(("http://", "https://", "data:", "#", "mailto:")):
                continue
            target = unquote(urlparse(raw).path)
            if not target:
                continue
            total_links += 1
            full = os.path.normpath(os.path.join(dirpath, target))
            if not os.path.exists(full):
                bad.append(os.path.relpath(p, SITE) + " -> " + raw)

uniq = sorted(set(bad))
print("站点页面数: %d   检查内部链接: %d   失效: %d" % (pages, total_links, len(uniq)))
for b in uniq[:8]:
    print("  - " + b)
if len(uniq) > 8:
    print("  ... 共 %d 条" % len(uniq))
sys.exit(1 if uniq else 0)
