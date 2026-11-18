# -*- coding: utf-8 -*-
"""Έλεγχος του site/ μετά το build: σύνδεσμοι, εικόνες, JSON-LD, τίτλοι, περιγραφές, h1.

    python3 tools/check.py
"""
import collections
import glob
import html
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
pages = sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True))
problems, titles, descs, types = [], collections.Counter(), collections.Counter(), collections.Counter()


def exists(url):
    path = url.split("#")[0].split("?")[0]
    full = os.path.join(ROOT, path.lstrip("/"))
    return os.path.isfile(os.path.join(full, "index.html")) if path.endswith("/") else os.path.isfile(full)


def walk(node):
    if isinstance(node, dict):
        t = node.get("@type")
        for x in (t if isinstance(t, list) else [t]):
            if x:
                types[x] += 1
        for v in node.values():
            walk(v)
    elif isinstance(node, list):
        for v in node:
            walk(v)


for f in pages:
    rel = "/" + os.path.relpath(f, ROOT).replace("index.html", "")
    t = open(f, encoding="utf-8").read()
    title = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', t).group(1))
    titles[title] += 1
    descs[desc] += 1
    if len(title) > 65:
        problems.append(f"{rel}: τίτλος {len(title)} χαρακτήρες: {title}")
    if not 70 <= len(desc) <= 160 and "404" not in rel:
        problems.append(f"{rel}: περιγραφή {len(desc)} χαρακτήρες")
    h1 = len(re.findall(r"<h1[ >]", t))
    if h1 != 1:
        problems.append(f"{rel}: {h1} h1")
    for href in set(re.findall(r'(?:href|src|poster)="(/[^"]*)"', t)):
        if not exists(href):
            problems.append(f"{rel}: σπασμένο {href}")
    for srcset in re.findall(r'srcset="([^"]*)"', t):
        for part in srcset.split(","):
            if not exists(part.strip().split(" ")[0]):
                problems.append(f"{rel}: σπασμένο srcset {part}")
    if "wp-content" in t or "drlamprinaki.gr/wp-" in t:
        problems.append(f"{rel}: αναφορά σε wp-content")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            walk(json.loads(block))
        except ValueError as err:
            problems.append(f"{rel}: άκυρο JSON-LD ({err})")
    for m in re.finditer(r"<img (?![^>]*alt=\"[^\"]+\")[^>]*>", t):
        if 'dialog class="zoom"' not in t[max(0, m.start() - 300):m.start()]:
            problems.append(f"{rel}: εικόνα χωρίς alt")
for k, n in titles.items():
    if n > 1:
        problems.append(f"διπλός τίτλος ×{n}: {k}")
for k, n in descs.items():
    if n > 1:
        problems.append(f"διπλή περιγραφή ×{n}: {k[:60]}")
print(len(pages), "σελίδες HTML")
print("schema:", dict(types.most_common()))
print(len(problems), "προβλήματα")
for p in problems:
    print(" -", p)
