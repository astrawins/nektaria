# -*- coding: utf-8 -*-
"""Τραβάει το περιεχόμενο του παλιού drlamprinaki.gr (WordPress REST API) στο content/.

    python3 tools/fetch.py

Γράφει content/legacy.json (σελίδες + άρθρα, με το HTML όπως το δίνει το WordPress και τα
title/description του Yoast) και κατεβάζει στο content/img-src/ κάθε εικόνα που αναφέρεται.
Τρέχει μία φορά· το build δεν χρειάζεται δίκτυο.
"""
import html
import json
import os
import re
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
IMG = os.path.join(CONTENT, "img-src")
BASE = "https://drlamprinaki.gr"
UA = {"User-Agent": "Mozilla/5.0 (site migration)"}

# εικόνες που δεν βρίσκονται μέσα στο κείμενο αλλά τις χρειάζεται το νέο site
EXTRA_IMAGES = [
    "/wp-content/uploads/2019/01/Logo-fin-2.png",
    "/wp-content/uploads/2019/01/bio-image.jpg",
    "/wp-content/uploads/2019/04/home-office-1.jpg",
    "/wp-content/uploads/2019/04/home-office-3.jpg",
    "/wp-content/uploads/2019/04/home-office-4.jpg",
    "/wp-content/uploads/2019/01/grafeio-ekso.jpg",
]


def get(url):
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%"), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def api(kind):
    out, page = [], 1
    while True:
        chunk = json.loads(get(f"{BASE}/wp-json/wp/v2/{kind}?per_page=100&page={page}"))
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def meta(head, pattern):
    m = re.search(pattern, head or "")
    return html.unescape(m.group(1)).strip() if m else ""


def local_name(path):
    """/wp-content/uploads/2019/07/ano-vlefaro-prin-300x97.jpg → 2019-07-ano-vlefaro-prin.jpg"""
    p = path.split("/wp-content/uploads/")[1]
    p = re.sub(r"-\d+x\d+(?=\.\w+$)", "", p)
    return p.replace("/", "-")


def full_size(path):
    return re.sub(r"-\d+x\d+(?=\.\w+$)", "", path)


def main():
    os.makedirs(IMG, exist_ok=True)
    records = []
    for kind in ("pages", "posts"):
        for p in api(kind):
            head = p.get("yoast_head") or ""
            records.append(dict(
                type=kind[:-1], id=p["id"], parent=p.get("parent", 0),
                path=p["link"].replace(BASE, ""), slug=p["slug"],
                title=html.unescape(p["title"]["rendered"]),
                seo_title=meta(head, r"<title>(.*?)</title>"),
                seo_desc=meta(head, r'<meta name="description" content="(.*?)"'),
                date=p["date"][:10], modified=p["modified"][:10],
                order=p.get("menu_order", 0),
                html=p["content"]["rendered"]))
    json.dump(records, open(os.path.join(CONTENT, "legacy.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(len(records), "εγγραφές → content/legacy.json")

    paths = set(EXTRA_IMAGES)
    for r in records:
        for m in re.finditer(r'(?:https?://drlamprinaki\.gr)?(/wp-content/uploads/[^"\'\s)]+?\.(?:jpe?g|png|webp|gif))',
                             r["html"], re.I):
            paths.add(m.group(1))
    wanted = {}
    for p in paths:
        wanted.setdefault(local_name(p), p)
    ok = miss = 0
    for name, p in sorted(wanted.items()):
        dest = os.path.join(IMG, name)
        if os.path.exists(dest):
            ok += 1
            continue
        for candidate in (full_size(p), p):
            try:
                data = get(BASE + candidate)
                open(dest, "wb").write(data)
                ok += 1
                break
            except Exception:
                continue
        else:
            miss += 1
            print("  δεν βρέθηκε:", p)
    print(ok, "εικόνες στο content/img-src,", miss, "χαμένες")


if __name__ == "__main__":
    main()
