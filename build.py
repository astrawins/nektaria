#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Χτίζει το στατικό drlamprinaki.gr στον φάκελο site/.

    python3 build.py && cd site && python3 -m http.server 8890

Μόνο Python 3, καμία εξάρτηση. Τα πολυμέσα ετοιμάζονται μία φορά με tools/media.py.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
from clean import clean, sections, faq_from, text_of  # noqa: E402
from data import (SITE, GROUPS, HUBS, CONDITIONS, SHORT, REDIRECTS, POST_SERVICE, VIDEOS, TRAINING,  # noqa: E402
                  MEMBERSHIPS, LANGUAGES, TESTIMONIALS, AREAS, LAUNCH, se)

OUT = os.environ.get("SITE_OUT") or os.path.join(HERE, "site")  # SITE_OUT: γρήγορη προεπισκόπηση εκτός Google Drive
SRC = os.path.join(HERE, "src")
D = SITE["domain"]
LEGACY = json.load(open(os.path.join(HERE, "content", "legacy.json"), encoding="utf-8"))
IMAGES = json.load(open(os.path.join(HERE, "content", "images.json"), encoding="utf-8"))
VIDEO_FILES = IMAGES.pop("_videos")
BY_PATH = {r["path"]: r for r in LEGACY}

PAGES = []    # (url, priority, changefreq, lastmod, [εικόνες])
SEARCH = []   # ευρετήριο αναζήτησης
LLMS = []     # (ενότητα, τίτλος, url, περιγραφή, απλό κείμενο)
e = html.escape


def asset_version():
    h = hashlib.sha1()
    for f in ("css/site.css", "js/site.js"):
        h.update(open(os.path.join(SRC, "assets", f), "rb").read())
    return h.hexdigest()[:8]


V = asset_version()

MONTHS = ["Ιανουαρίου", "Φεβρουαρίου", "Μαρτίου", "Απριλίου", "Μαΐου", "Ιουνίου", "Ιουλίου", "Αυγούστου",
          "Σεπτεμβρίου", "Οκτωβρίου", "Νοεμβρίου", "Δεκεμβρίου"]


def pretty_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def shorten(text, limit=158):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit - 1].rsplit(" ", 1)[0].rstrip(",.;:·–-") + "…"


def sentences(text, n=2, limit=320):
    parts = re.split(r"(?<=[.;!])\s+", " ".join(text.split()))
    out = ""
    for p in parts[:n]:
        if len(out) + len(p) > limit and out:
            break
        out = (out + " " + p).strip()
    return out or shorten(text, limit)


def brand(base, cap=65):
    """Προσθέτει το όνομα της γιατρού στον τίτλο όσο χωράει στους ~65 χαρακτήρες της Google."""
    base = " ".join(base.split())
    for tail in (" | Ν. Λαμπρινάκη, Πλαστικός Χειρουργός", " | Ν. Λαμπρινάκη"):
        if len(base + tail) <= cap:
            return base + tail
    return base if len(base) <= cap else shorten(base, cap)


def read_minutes(markup):
    return max(1, round(len(text_of(markup).split()) / 200))


# ── εικόνες ──────────────────────────────────────────────────────────────────
def img(name, alt, *, cls="", eager=False, sizes=None):
    m = IMAGES.get(name)
    if not m:
        return ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/assets/img/{m["file"]}" width="{m["w"]}" height="{m["h"]}" alt="{e(alt, quote=True)}"{c} {load}>'


def portrait(n, alt, *, sizes="(min-width: 900px) 40vw, 90vw", eager=False, cls=""):
    m = IMAGES[f"dr-{n}"]
    srcset = ", ".join(f"/assets/img/dr-{n}-{w}.webp {w}w" for w in m["sizes"])
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img src="/assets/img/dr-{n}-900.webp" srcset="{srcset}" sizes="{sizes}" width="{m["w"]}" '
            f'height="{m["h"]}" alt="{e(alt, quote=True)}"{c} {load}>')


ICON = {
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>',
    "close": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}

# ── περιεχόμενο υπηρεσιών ────────────────────────────────────────────────────
VALID = set()   # έγκυρα εσωτερικά path, συμπληρώνεται πριν από τον καθαρισμό
ALIAS = {a: b for a, b in REDIRECTS if ":" not in a}


def glyph(name, cls=""):
    """Γραμμικό σκίτσο του παλιού site. Το PNG γίνεται μάσκα, ώστε να παίρνει το χρώμα του κειμένου."""
    if not name:
        return ""
    return f'<span class="glyph{" " + cls if cls else ""}" style="--g:url(/assets/img/g-{name}.webp)" aria-hidden="true"></span>'


def link(href):
    href = href.strip()
    if not href or href.startswith("#"):
        return None
    if href.startswith("tel:"):
        digits = re.sub(r"\D", "", href)
        return "tel:+30" + digits[-10:]
    if href.startswith("mailto:"):
        return "mailto:" + SITE["email"]
    path = re.sub(r"^https?://(www\.)?drlamprinaki\.gr", "", href)
    if path.startswith("http"):
        return href
    if "/wp-content/" in path:
        return None
    path = path.split("#")[0].split("?")[0] or "/"
    if not path.endswith("/"):
        path += "/"
    path = ALIAS.get(path, path)
    return path if path in VALID else None


def figures(markup, title):
    """<figure data-img> → πραγματικές εικόνες· συνεχόμενες εικόνες γίνονται πλέγμα πριν/μετά."""
    def one(m):
        name, alt, cap = m.group(1), html.unescape(m.group(2)), html.unescape(m.group(3))
        meta = IMAGES.get(name)
        if not meta:
            return ""
        label = f"{title}: {cap.lower()}" if cap else (alt or title)
        capt = f"<figcaption>{e(cap)}</figcaption>" if cap else ""
        return (f'<figure class="shot"><a href="/assets/img/{meta["file"]}" data-zoom aria-label="Μεγέθυνση: {e(label, quote=True)}">'
                f'{img(name, label)}</a>{capt}</figure>')
    markup = re.sub(r'<figure data-img="([^"]*)" data-alt="([^"]*)" data-cap="([^"]*)"></figure>', one, markup)
    return re.sub(r'((?:<figure class="shot">.*?</figure>\s*){2,})', r'<div class="shots">\1</div>', markup, flags=re.S)


def load_services():
    out = {}
    for g in GROUPS:
        for slug in g["items"]:
            out[f"{g['path']}/{slug}"] = dict(slug=slug, group=g, path=f"{g['path']}/{slug}")
    return out


SERVICES = load_services()
POSTS = [r for r in LEGACY if r["type"] == "post"]
VALID.update({"/", "/plastikos-xeirourgos/", "/epikinonia/", "/iatrika-nea-arthra/", "/politiki-aporritou/",
              "/video/", "/perioxes/"})
VALID.update(f"/{h}/" for h in HUBS)
VALID.update(f"/{g['path']}/" for g in GROUPS)
VALID.update(f"/{p}/" for p in SERVICES)
VALID.update(r["path"] for r in POSTS)

for path, s in SERVICES.items():
    r = BY_PATH[f"/{path}/"]
    body, images = clean(r["html"], link)
    intro, secs = sections(body)
    faq = faq_from(secs)
    main = [(t, b) for t, b in secs if "συχνές ερωτήσεις" not in t.lower() and "φωτογραφίες πριν" not in t.lower()]
    gallery = [(t, b) for t, b in secs if "φωτογραφίες πριν" in t.lower()]
    first = next((text_of(p) for t, b in main for p in re.findall(r"<p>(.*?)</p>", b, re.S) if len(text_of(p)) > 80), "")
    desc = re.sub(r"\s*Τηλ\.? Ραντεβού:?\s*[\d ]+\.?", "", r["seo_desc"]).strip()
    seo_title = re.sub(r"\s*\|\s*Ν\. Λαμπρινάκη$", "", r["seo_title"]).strip() or r["title"]
    s.update(title=r["title"], short=SHORT.get(s["slug"], r["title"]), intro=intro, main=main, gallery=gallery,
             faq=faq, lead=sentences(first), card=shorten(first, 150), desc=desc or shorten(first),
             seo_title=seo_title, date=r["date"], modified=r["modified"], images=images, body=body,
             kind="MedicalCondition" if s["slug"] in CONDITIONS else "MedicalProcedure")
    # ερωτήσεις από τις επικεφαλίδες-ερωτήσεις, όπου δεν υπάρχει ξεχωριστή ενότητα FAQ
    if not faq:
        s["faq_ld"] = [(t, sentences(text_of(b), 3, 600)) for t, b in main if t.rstrip().endswith(";") and text_of(b)][:8]
    else:
        s["faq_ld"] = [(q, text_of(a)) for q, a in faq]

VIDEO_BY_SERVICE = {v["service"]: v for v in VIDEOS if v["service"]}


# ── JSON-LD ──────────────────────────────────────────────────────────────────
def address_ld():
    return {"@type": "PostalAddress", "streetAddress": SITE["address"], "addressLocality": SITE["locality"],
            "postalCode": SITE["postcode"], "addressRegion": SITE["region"], "addressCountry": "GR"}


def doctor_ld():
    return {"@type": "Person", "@id": D + "/#doctor", "name": "Νεκταρία Λαμπρινάκη",
            "alternateName": ["Νεκταρία Γ. Λαμπρινάκη", "Δρ. Νεκταρία Λαμπρινάκη", "Nektaria Lamprinaki", "Nektaria Lambrinaki"],
            "honorificPrefix": "Δρ.", "honorificSuffix": "MD", "jobTitle": "Πλαστικός Χειρουργός", "gender": "Female",
            "description": "Πλαστικός χειρουργός με τίτλο ειδικότητας από το 2000, με ιατρείο στο Νέο Ψυχικό, Αθήνα. "
                           "Πλαστική χειρουργική προσώπου, στήθους και σώματος και μη επεμβατικές τεχνικές.",
            "url": D + "/plastikos-xeirourgos/", "image": D + "/assets/img/dr-5.jpg",
            "telephone": SITE["phone_href"], "email": SITE["email"],
            "birthPlace": {"@type": "Place", "name": "Χανιά"},
            "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Ιατρική Σχολή Πανεπιστημίου Πατρών"},
                         {"@type": "CollegeOrUniversity", "name": "Ελεύθερο Πανεπιστήμιο Βρυξελλών",
                          "alternateName": "Université libre de Bruxelles"}],
            "hasCredential": [{"@type": "EducationalOccupationalCredential", "credentialCategory": "degree",
                               "name": "Πτυχίο Ιατρικής, Πανεπιστήμιο Πατρών (1989)"},
                              {"@type": "EducationalOccupationalCredential", "credentialCategory": "certification",
                               "name": "Τίτλος ειδικότητας Πλαστικής Χειρουργικής (2000)"}],
            "hasOccupation": {"@type": "Occupation", "name": "Πλαστικός χειρουργός",
                              "occupationLocation": {"@type": "City", "name": "Αθήνα"}},
            "knowsLanguage": ["el", "fr", "en"],
            "knowsAbout": [s["title"] for s in SERVICES.values()],
            "memberOf": [{"@type": "Organization", "name": m} for _, m in MEMBERSHIPS],
            "worksFor": {"@id": D + "/#clinic"}, "workLocation": {"@id": D + "/#clinic"}}


def clinic_ld():
    return {"@type": ["Physician", "MedicalClinic"], "@id": D + "/#clinic",
            "name": "Νεκταρία Γ. Λαμπρινάκη, Πλαστικός Χειρουργός",
            "alternateName": "Ιατρείο πλαστικής χειρουργικής Νεκταρίας Λαμπρινάκη",
            "description": "Ιατρείο πλαστικής χειρουργικής στο Νέο Ψυχικό: επεμβάσεις προσώπου, στήθους και σώματος, "
                           "Botox, υαλουρονικό, μεσοθεραπεία και laser.",
            "url": D + "/", "image": D + "/assets/img/og-default.jpg", "logo": D + "/assets/img/icon-512.png",
            "telephone": SITE["phone_href"], "email": SITE["email"], "address": address_ld(),
            "geo": {"@type": "GeoCoordinates", "latitude": SITE["lat"], "longitude": SITE["lng"]},
            "hasMap": SITE["map_url"], "medicalSpecialty": "https://schema.org/PlasticSurgery",
            "isAcceptingNewPatients": True, "currenciesAccepted": "EUR",
            "founder": {"@id": D + "/#doctor"}, "employee": {"@id": D + "/#doctor"},
            "areaServed": [{"@type": "Place", "name": a["name"], "url": f"{D}/{a['path']}/"} for a in AREAS]
                          + [{"@type": "City", "name": "Αθήνα"}],
            "contactPoint": [{"@type": "ContactPoint", "contactType": "appointments", "telephone": t,
                              "availableLanguage": ["el", "en", "fr"]} for t in (SITE["phone_href"], SITE["mobile_href"])],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                           "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                           "opens": SITE["opens"], "closes": SITE["closes"]}],
            "availableService": [{"@type": s["kind"] if s["kind"] == "MedicalProcedure" else "MedicalTherapy",
                                  "name": s["title"], "url": f"{D}/{p}/"} for p, s in SERVICES.items()]}


def clinic_ref():
    return {"@type": ["Physician", "MedicalClinic"], "@id": D + "/#clinic",
            "name": "Νεκταρία Γ. Λαμπρινάκη, Πλαστικός Χειρουργός", "url": D + "/",
            "telephone": SITE["phone_href"], "address": address_ld(),
            "geo": {"@type": "GeoCoordinates", "latitude": SITE["lat"], "longitude": SITE["lng"]},
            "medicalSpecialty": "https://schema.org/PlasticSurgery", "image": D + "/assets/img/og-default.jpg",
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                           "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                           "opens": SITE["opens"], "closes": SITE["closes"]}]}


def doctor_ref():
    return {"@type": "Person", "@id": D + "/#doctor", "name": "Νεκταρία Λαμπρινάκη", "honorificPrefix": "Δρ.",
            "jobTitle": "Πλαστικός Χειρουργός", "url": D + "/plastikos-xeirourgos/",
            "image": D + "/assets/img/dr-5.jpg", "worksFor": {"@id": D + "/#clinic"},
            "memberOf": [{"@type": "Organization", "name": m} for _, m in MEMBERSHIPS[2:5]],
            "alumniOf": {"@type": "CollegeOrUniversity", "name": "Ιατρική Σχολή Πανεπιστημίου Πατρών"}}


def base_graph(full=False):
    return {"@context": "https://schema.org", "@graph": [
        clinic_ld() if full else clinic_ref(), doctor_ld() if full else doctor_ref(),
        {"@type": "WebSite", "@id": D + "/#website", "url": D + "/", "name": "Νεκταρία Λαμπρινάκη, Πλαστικός Χειρουργός",
         "alternateName": "drlamprinaki.gr", "inLanguage": "el", "publisher": {"@id": D + "/#clinic"}}]}


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{D}{u}"} for i, (n, u) in enumerate(items)]}


def faq_ld(url, pairs):
    if not pairs:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{D}{url}#faq", "inLanguage": "el",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def video_ld(v):
    f = VIDEO_FILES[v["id"]]
    return {"@type": "VideoObject", "@id": f"{D}/video/#{v['id']}", "name": v["title"], "description": v["desc"],
            "thumbnailUrl": f"{D}/assets/img/{f['poster']}", "contentUrl": f"{D}/assets/video/{f['file']}",
            "uploadDate": v["date"] + "T12:00:00+03:00", "duration": f"PT{f['seconds']}S", "inLanguage": "el",
            "width": f["w"], "height": f["h"], "publisher": {"@id": D + "/#clinic"},
            "author": {"@id": D + "/#doctor"}}


# ── κέλυφος σελίδας ──────────────────────────────────────────────────────────
FONTS = ("https://fonts.googleapis.com/css2?family=Commissioner:wght@300;400;500;600&"
         "family=Noto+Serif+Display:ital,wght@0,300;0,400;0,500;1,300;1,400&display=swap")


def head(*, title, desc, url, jsonld, og_image=None, kind="website", noindex=False, preload=""):
    desc = shorten(desc)
    ld = "".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False, separators=(",", ":"))
                 + "</script>\n" for b in jsonld if b)
    og = og_image or ("og-default.jpg", 1200, 630)
    robots = ("noindex, follow" if noindex else
              "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1")
    return f'''<!doctype html>
<html lang="el" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc, quote=True)}">
<meta name="robots" content="{robots}">
<meta name="author" content="{SITE['doctor']}">
<meta name="theme-color" content="#FAF4F5">
<link rel="canonical" href="{D}{url}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Σύνοψη του site για μοντέλα γλώσσας">
<meta name="geo.region" content="{SITE['region_iso']}">
<meta name="geo.placename" content="{SITE['locality']}, Αθήνα">
<meta name="geo.position" content="{SITE['lat']};{SITE['lng']}">
<meta name="ICBM" content="{SITE['lat']}, {SITE['lng']}">
<meta property="og:type" content="{kind}">
<meta property="og:locale" content="el_GR">
<meta property="og:site_name" content="{SITE['name']}, {SITE['role']}">
<meta property="og:title" content="{e(title, quote=True)}">
<meta property="og:description" content="{e(desc, quote=True)}">
<meta property="og:url" content="{D}{url}">
<meta property="og:image" content="{D}/assets/img/{og[0]}">
<meta property="og:image:width" content="{og[1]}">
<meta property="og:image:height" content="{og[2]}">
<meta property="og:image:alt" content="{e(title, quote=True)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
{preload}<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<script>document.documentElement.className='js'</script>
{ld}</head>
'''


def nav_panel(hub):
    cols = ""
    for g in GROUPS:
        if g["hub"] != hub:
            continue
        links = "".join(f'<li><a href="/{g["path"]}/{s}/">{e(SERVICES[g["path"] + "/" + s]["short"])}</a></li>' for s in g["items"])
        cols += f'<div><a class="mega-h" href="/{g["path"]}/">{e(g["tab"])}</a><ul>{links}</ul></div>'
    return f'<div class="mega" role="group" aria-label="{e(HUBS[hub]["title"])}"><div class="mega-in">{cols}</div></div>'


def header(active=""):
    def item(href, label, key, panel=""):
        cur = ' aria-current="page"' if key == active else ""
        cls = ' class="has-mega"' if panel else ""
        return f'<li{cls}><a href="{href}"{cur}>{label}</a>{panel}</li>'
    items = (item("/plastiki-xeirourgiki/", "Πλαστική χειρουργική", "plastiki-xeirourgiki", nav_panel("plastiki-xeirourgiki"))
             + item("/mi-epemvatikes-texnikes/", "Χωρίς νυστέρι", "mi-epemvatikes-texnikes", nav_panel("mi-epemvatikes-texnikes"))
             + item("/plastikos-xeirourgos/", "Η γιατρός", "doctor")
             + item("/video/", "Βίντεο", "video")
             + item("/iatrika-nea-arthra/", "Άρθρα", "blog")
             + item("/epikinonia/", "Επικοινωνία", "contact"))
    return f'''<a class="skip" href="#main">Μετάβαση στο περιεχόμενο</a>
<header class="top" data-top>
<a class="brand" href="/" aria-label="Νεκταρία Λαμπρινάκη, Πλαστικός Χειρουργός: αρχική">
<img class="brand-logo" src="/assets/img/logo.webp" width="520" height="103" alt="Νεκταρία Λαμπρινάκη, Πλαστικός Χειρουργός"></a>
<nav class="nav" aria-label="Κύρια πλοήγηση"><ul>{items}</ul></nav>
<div class="top-act">
<button class="icon-btn" type="button" data-search-open aria-label="Αναζήτηση">{ICON["search"]}</button>
<a class="btn btn-call" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>{SITE["phone"]}</span></a>
<button class="icon-btn menu-btn" type="button" data-menu-open aria-label="Μενού" aria-expanded="false">{ICON["menu"]}</button>
</div>
</header>
'''


def footer():
    cols = ""
    for hub, h in HUBS.items():
        links = "".join(f'<li><a href="/{p}/">{e(s["short"])}</a></li>' for p, s in SERVICES.items() if s["group"]["hub"] == hub)
        cols += f'<div class="f-col"><h2><a href="/{hub}/">{e(h["title"])}</a></h2><ul class="f-two">{links}</ul></div>'
    areas = "".join(f'<li><a href="/{a["path"]}/">{e(a["name"])}</a></li>' for a in AREAS)
    return f'''<footer class="foot">
<div class="foot-in">
<div class="f-nap">
<p class="f-name">Νεκταρία Γ. Λαμπρινάκη</p>
<p class="f-role">Πλαστικός χειρουργός, MD</p>
<address>{SITE["address"]}, {SITE["locality"]} {SITE["postcode"]}, Αθήνα<br>
<a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a> και <a href="tel:{SITE["mobile_href"]}">{SITE["mobile"]}</a><br>
<a href="mailto:{SITE["email"]}">{SITE["email"]}</a></address>
<p>{SITE["hours_text"]}</p>
<p><a class="f-map" href="{SITE["map_url"]}" rel="noopener">Οδηγίες στο Google Maps</a></p>
</div>
{cols}
<div class="f-col f-areas"><h2><a href="/perioxes/">Περιοχές</a></h2><ul class="f-two">{areas}</ul></div>
</div>
<div class="foot-base">
<p>© {LAUNCH[:4]} Νεκταρία Γ. Λαμπρινάκη. Οι πληροφορίες του site είναι ενημερωτικές και δεν αντικαθιστούν την ιατρική εξέταση.</p>
<ul><li><a href="/plastikos-xeirourgos/">Βιογραφικό</a></li><li><a href="/iatrika-nea-arthra/">Άρθρα</a></li>
<li><a href="/politiki-aporritou/">Όροι χρήσης και απόρρητο</a></li>
<li>Κατασκευή <a href="{SITE["credit"][1]}" rel="noopener">{SITE["credit"][0]}</a></li></ul>
</div>
</footer>
'''


def overlays():
    groups = ""
    for hub, h in HUBS.items():
        inner = ""
        for g in GROUPS:
            if g["hub"] != hub:
                continue
            links = "".join(f'<li><a href="/{g["path"]}/{s}/">{e(SERVICES[g["path"] + "/" + s]["short"])}</a></li>' for s in g["items"])
            inner += f'<p class="m-sub"><a href="/{g["path"]}/">{e(g["tab"])}</a></p><ul>{links}</ul>'
        groups += f'<details><summary>{e(h["nav"])}</summary><div class="m-in"><p class="m-all"><a href="/{hub}/">Όλες: {e(h["title"].lower())}</a></p>{inner}</div></details>'
    return f'''<dialog class="menu" data-menu aria-label="Μενού">
<div class="menu-head"><img class="brand-logo" src="/assets/img/logo.webp" width="520" height="103" alt="Νεκταρία Λαμπρινάκη, Πλαστικός Χειρουργός">
<button class="icon-btn" type="button" data-close aria-label="Κλείσιμο μενού">{ICON["close"]}</button></div>
<nav aria-label="Μενού κινητού">{groups}
<a class="m-link" href="/plastikos-xeirourgos/">Η γιατρός</a><a class="m-link" href="/video/">Βίντεο</a>
<a class="m-link" href="/iatrika-nea-arthra/">Άρθρα</a>
<a class="m-link" href="/epikinonia/">Επικοινωνία</a></nav>
<div class="menu-foot"><a class="btn btn-solid" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>Καλέστε {SITE["phone"]}</span></a>
<p>{SITE["address"]}, {SITE["locality"]}<br>{SITE["hours_short"]}</p></div>
</dialog>
<dialog class="search" data-search aria-label="Αναζήτηση">
<form method="dialog" class="search-bar">{ICON["search"]}
<input type="search" data-search-input placeholder="Αναζητήστε επέμβαση, θεραπεία ή άρθρο" aria-label="Αναζήτηση στο site" autocomplete="off">
<button class="icon-btn" type="submit" aria-label="Κλείσιμο αναζήτησης">{ICON["close"]}</button></form>
<ul class="search-res" data-search-results></ul>
<p class="search-hint" data-search-hint>Γράψτε π.χ. «βλεφαροπλαστική», «botox», «Χαλάνδρι».</p>
</dialog>
<dialog class="zoom" data-zoom-box aria-label="Μεγέθυνση φωτογραφίας">
<button class="icon-btn" type="button" data-close aria-label="Κλείσιμο">{ICON["close"]}</button><img alt=""></dialog>
<div class="callbar"><a href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>Κλήση {SITE["phone"]}</span></a>
<a href="tel:{SITE["mobile_href"]}"><span>Κινητό {SITE["mobile"]}</span></a></div>
'''


def write(url, markup):
    path = os.path.join(OUT, url.strip("/"), "index.html") if url.endswith("/") else os.path.join(OUT, url.strip("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(markup)


def page(url, *, title, desc, body, active="", jsonld=(), body_class="", og_image=None, kind="website",
         noindex=False, prio="0.6", freq="monthly", lastmod=LAUNCH, images=(), preload="",
         search=None, llms=None):
    markup = (head(title=title, desc=desc, url=url, jsonld=[base_graph(url in ("/", "/plastikos-xeirourgos/", "/epikinonia/")), *jsonld], og_image=og_image, kind=kind,
                   noindex=noindex, preload=preload)
              + f'<body class="{body_class}">\n' + header(active) + f'<main id="main">\n{body}\n</main>\n'
              + footer() + overlays() + f'<script src="/assets/js/site.js?v={V}" defer></script>\n</body>\n</html>\n')
    write(url, markup)
    if not noindex:
        PAGES.append((url, prio, freq, lastmod, list(images)))
    if search:
        SEARCH.append(dict(t=search[0], u=url, k=search[1], d=shorten(desc, 110)))
    if llms:
        LLMS.append((llms[0], llms[1], url, shorten(desc, 200), llms[2] if len(llms) > 2 else ""))


def crumbs(items):
    lis = "".join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in items[:-1])
    return f'<nav class="crumbs" aria-label="Διαδρομή"><ol>{lis}<li aria-current="page">{e(items[-1][0])}</li></ol></nav>'


def cta(title="Μιλήστε με τη γιατρό", text=None):
    text = text or ("Η πρώτη επίσκεψη γίνεται στο ιατρείο στο Νέο Ψυχικό. Η γιατρός σάς εξετάζει, σας εξηγεί τις επιλογές "
                    "και, αν χρειάζεται επέμβαση, το κόστος και την ανάρρωση.")
    return f'''<section class="cta" aria-labelledby="cta-h">
<div class="cta-in">
<div><h2 id="cta-h">{e(title)}</h2><p>{e(text)}</p></div>
<div class="cta-act">
<a class="btn btn-light" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>{SITE["phone"]}</span></a>
<a class="btn btn-ghost" href="tel:{SITE["mobile_href"]}"><span>Κινητό {SITE["mobile"]}</span></a>
<p class="cta-meta">{SITE["address"]}, {SITE["locality"]}. {SITE["hours_text"]}.</p>
</div></div></section>'''


def service_card(path, *, h="h3"):
    s = SERVICES[path]
    return (f'<li class="card"><a href="/{path}/"><{h}>{e(s["short"])}</{h}><p>{e(s["card"])}</p>'
            f'<span class="card-go">Διαβάστε{ICON["arrow"]}</span></a></li>')


def video_block(v, *, h="h3"):
    f = VIDEO_FILES[v["id"]]
    m, s = divmod(f["seconds"], 60)
    return f'''<figure class="reel" id="{v["id"]}">
<div class="reel-frame"><video preload="none" playsinline controls poster="/assets/img/{f["poster"]}" width="{f["w"]}" height="{f["h"]}" aria-label="{e(v["title"], quote=True)}">
<source src="/assets/video/{f["file"]}" type="video/mp4"></video>
<button class="reel-play" type="button" aria-label="Αναπαραγωγή: {e(v["title"], quote=True)}">{ICON["play"]}</button></div>
<figcaption><{h}>{e(v["title"])}</{h}><p>{e(v["desc"])}</p><span class="reel-t">{m}:{s:02d}</span></figcaption>
</figure>'''


def faq_block(pairs, *, hid="faq-h", title="Συχνές ερωτήσεις", rich=False):
    items = "".join(f'<details><summary>{e(q)}</summary><div class="faq-a">{a if rich else "<p>" + e(a) + "</p>"}</div></details>'
                    for q, a in pairs)
    return f'<section class="faq" id="faq" aria-labelledby="{hid}"><h2 id="{hid}">{e(title)}</h2>{items}</section>'


# ── αρχική ───────────────────────────────────────────────────────────────────
HOME_FAQ = [
    ("Πού βρίσκεται το ιατρείο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη;",
     f"Στην οδό {SITE['address']}, στο {SITE['locality']} ({SITE['postcode']}), στα βόρεια προάστια της Αθήνας."),
    ("Πώς κλείνω ραντεβού;",
     f"Τηλεφωνικά, στο {SITE['phone']} ή στο κινητό {SITE['mobile']}. Το ιατρείο δέχεται {SITE['hours_text'].lower().replace('δευτέρα', 'Δευτέρα').replace('παρασκευή', 'Παρασκευή')}."),
    ("Ποιες επεμβάσεις κάνει η γιατρός;",
     "Πλαστική χειρουργική προσώπου (βλεφαροπλαστική, face lift, ρινοπλαστική, ωτοπλαστική, γενειοπλαστική), στήθους "
     "(αυξητική, ανόρθωση, μείωση, αποκατάσταση μετά από μαστεκτομή, γυναικομαστία) και σώματος (λιποαναρρόφηση, "
     "κοιλιοπλαστική, βραχιονοπλαστική, ανόρθωση μηρών, λιπομεταφορά), καθώς και αφαίρεση σπίλων και δερματικού καρκίνου."),
    ("Γίνονται θεραπείες χωρίς χειρουργείο;",
     "Ναι. Στο ιατρείο γίνονται Botox – Dysport, υαλουρονικό οξύ, μεσοθεραπεία (ετερόλογη και αυτόλογη PRP), αποτρίχωση "
     "laser, αφαίρεση τατουάζ και θεραπείες για ευρυαγγείες, πανάδες και δυσχρωμίες."),
    ("Ποια είναι η εκπαίδευση της γιατρού;",
     "Πτυχίο Ιατρικής από το Πανεπιστήμιο Πατρών (1989). Ειδικεύτηκε στην πλαστική χειρουργική στο Ναυτικό Νοσοκομείο "
     "Αθηνών, στο ΚΑΤ, στο UNIVERSITÉ LIBRE DE BRUXELLES (ULB) και στο Νοσοκομείο «Γ. Γεννηματάς» και πήρε τίτλο ειδικότητας "
     "το 2000. Είναι μέλος της Ελληνικής Εταιρείας Πλαστικής και Επανορθωτικής Χειρουργικής, της IPRAS και της EBOPRAS."),
    ("Πόσο κοστίζει μια πλαστική επέμβαση;",
     "Το κόστος διαφέρει ανάλογα με την τεχνική και την έκταση του προβλήματος. Καθορίζεται μετά το πρώτο ραντεβού, "
     "όταν η γιατρός έχει εξετάσει την περίπτωσή σας."),
]

EXPLORER = [
    ("prosopo", "Πρόσωπο", ["plastiki-xeirourgiki/prosopo"], "/plastiki-xeirourgiki/prosopo/"),
    ("stithos", "Στήθος", ["plastiki-xeirourgiki/stithos"], "/plastiki-xeirourgiki/stithos/"),
    ("soma", "Σώμα", ["plastiki-xeirourgiki/soma"], "/plastiki-xeirourgiki/soma/"),
    ("xoris", "Χωρίς νυστέρι", ["mi-epemvatikes-texnikes/prosopo", "mi-epemvatikes-texnikes/laser",
                                 "mi-epemvatikes-texnikes/soma"], "/mi-epemvatikes-texnikes/"),
]


EX_GLYPH = {"prosopo": "prosopo", "stithos": "stithos", "soma": "soma", "xoris": "enesima"}


def explorer():
    tabs = panels = ""
    for i, (key, label, groups, more) in enumerate(EXPLORER):
        paths = [f"{g['path']}/{s}" for g in GROUPS if g["path"] in groups for s in g["items"]]
        sel = "true" if i == 0 else "false"
        tabs += (f'<button role="tab" type="button" id="tab-{key}" aria-controls="panel-{key}" aria-selected="{sel}" '
                 f'{"" if i == 0 else "tabindex=-1"}>{glyph(EX_GLYPH[key])}<b>{label}<span>{len(paths)}</span></b></button>')
        rows = "".join(
            f'<li><a href="/{p}/"><span class="ex-t">{e(SERVICES[p]["short"])}</span>'
            f'<span class="ex-d">{e(SERVICES[p]["card"])}</span>{ICON["arrow"]}</a></li>' for p in paths)
        panels += (f'<div role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}" {"" if i == 0 else "hidden"}>'
                   f'<ul class="ex-list">{rows}</ul><p class="ex-more"><a href="{more}">Όλες οι σελίδες: {label.lower()}</a></p></div>')
    return f'<div class="explorer" data-tabs><div class="ex-tabs" role="tablist" aria-label="Περιοχή ενδιαφέροντος">{tabs}</div>{panels}</div>'


def build_home():
    facts = [("Ειδικότητα", "Πλαστική χειρουργική, από το 2000"),
             ("Εκπαίδευση", "Πάτρα, Αθήνα, Βρυξέλλες"),
             ("Ιατρείο", f"{SITE['address']}, {SITE['locality']}"),
             ("Ώρες", SITE["hours_short"])]
    fact_html = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    reels = "".join(video_block(v) for v in VIDEOS)
    quotes = "".join(f'<figure class="quote"><blockquote><p>{e(t)}</p></blockquote>'
                     f'<figcaption><strong>{e(n)}</strong><span>{e(k)}</span></figcaption></figure>' for n, k, t in TESTIMONIALS)
    posts = "".join(f'<li class="card"><a href="{r["path"]}"><h3>{e(r["title"])}</h3><p>{e(shorten(text_of(clean(r["html"], link)[0]), 130))}</p>'
                    f'<span class="card-go">Διαβάστε{ICON["arrow"]}</span></a></li>' for r in POSTS[:4])
    members = "".join(f"<li>{e(m)}</li>" for _, m in MEMBERSHIPS)
    body = f'''<section class="hero" aria-labelledby="hero-h">
<div class="hero-in">
<div class="hero-copy">
<h1 id="hero-h"><span class="h1-name">Νεκταρία <span>Λαμπρινάκη</span></span>
<span class="h1-role">Πλαστικός χειρουργός στην Αθήνα</span></h1>
<p class="hero-lead">Πλαστική χειρουργική προσώπου, στήθους και σώματος και θεραπείες χωρίς νυστέρι, από ειδικευμένη
πλαστικό χειρουργό με εκπαίδευση στην Αθήνα και στις Βρυξέλλες. Σας υποδέχεται η ίδια, στο ιατρείο της στο Νέο Ψυχικό.</p>
<div class="hero-act">
<a class="btn btn-light" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>Ραντεβού: {SITE["phone"]}</span></a>
<a class="btn btn-ghost" href="#epemvaseis"><span>Δείτε επεμβάσεις και θεραπείες</span></a>
</div>
</div>
<figure class="hero-photo" data-tilt>
{portrait(5, "Η πλαστικός χειρουργός Νεκταρία Λαμπρινάκη στο γραφείο του ιατρείου της", eager=True, sizes="(min-width: 900px) 38vw, 86vw")}
<span class="scan" aria-hidden="true"></span>
</figure>
</div>
<dl class="hero-facts">{fact_html}</dl>
</section>

<section class="sec explore" id="epemvaseis" aria-labelledby="ex-h">
<div class="sec-head"><h2 id="ex-h">Τι σας απασχολεί;</h2>
<p>Διαλέξτε περιοχή. Κάθε σελίδα εξηγεί τι είναι η επέμβαση ή η θεραπεία, πώς γίνεται, τι ισχύει πριν και μετά, και απαντά στις συχνές ερωτήσεις.</p></div>
{explorer()}
</section>

<section class="sec doctor" aria-labelledby="dr-h">
<div class="doctor-photo">{portrait(2, "Νεκταρία Λαμπρινάκη, πλαστικός χειρουργός, στο ιατρείο της στο Νέο Ψυχικό", sizes="(min-width: 900px) 34vw, 90vw")}</div>
<div class="doctor-copy">
<h2 id="dr-h">Η γιατρός</h2>
<p class="big">Η Νεκταρία Γ. Λαμπρινάκη είναι πλαστικός χειρουργός, απόφοιτος της Ιατρικής Σχολής του Πανεπιστημίου Πατρών.
Ειδικεύτηκε στην πλαστική και επανορθωτική χειρουργική σε νοσοκομεία της Αθήνας και στο UNIVERSITÉ LIBRE DE BRUXELLES (ULB) και
έχει τίτλο ειδικότητας από το 2000.</p>
<p>Στο ιατρείο αναλαμβάνει όλο το φάσμα της πλαστικής χειρουργικής και των μη επεμβατικών τεχνικών για πρόσωπο και σώμα:
από face lift, βλεφαροπλαστική και ρινοπλαστική έως λιποαναρρόφηση, αυξητική και ανόρθωση στήθους, laser, Botox και μεσοθεραπεία.</p>
<h3>Μέλος επιστημονικών εταιρειών</h3>
<ul class="ticks">{members}</ul>
<p><a class="more" href="/plastikos-xeirourgos/">Πλήρες βιογραφικό{ICON["arrow"]}</a></p>
</div>
</section>

<section class="sec reels" aria-labelledby="vid-h">
<div class="sec-head"><h2 id="vid-h">Η γιατρός εξηγεί</h2>
<p>Σύντομα βίντεο: η γιατρός απαντά σε όσα ρωτούν συχνά οι ασθενείς.</p>
<div class="reel-nav"><button class="icon-btn" type="button" data-reel-step="-1" aria-label="Προηγούμενα βίντεο">{ICON["arrow"]}</button>
<button class="icon-btn" type="button" data-reel-step="1" aria-label="Επόμενα βίντεο">{ICON["arrow"]}</button>
<a class="more" href="/video/">Όλα τα βίντεο{ICON["arrow"]}</a></div></div>
<div class="reel-row" data-reel-row>{reels}</div>
</section>

<section class="sec clinic" aria-labelledby="cl-h">
<div class="clinic-media"><video data-ambient muted loop playsinline preload="none" poster="/assets/img/video-iatreio.jpg" aria-hidden="true" tabindex="-1">
<source src="/assets/video/iatreio-loop.mp4" type="video/mp4"></video></div>
<div class="clinic-copy">
<h2 id="cl-h">Το ιατρείο στο Νέο Ψυχικό</h2>
<p>Η εξέταση, ο σχεδιασμός και οι θεραπείες χωρίς νυστέρι γίνονται στο ιατρείο. Εδώ θα συζητήσετε με τη γιατρό τι σας
ενοχλεί, τι μπορεί να αλλάξει και τι όχι.</p>
<dl class="nap">
<div><dt>{ICON["pin"]}Διεύθυνση</dt><dd>{SITE["address"]}, {SITE["locality"]} {SITE["postcode"]}</dd></div>
<div><dt>{ICON["clock"]}Ώρες</dt><dd>{SITE["hours_text"]}</dd></div>
<div><dt>{ICON["phone"]}Τηλέφωνα</dt><dd><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>, <a href="tel:{SITE["mobile_href"]}">{SITE["mobile"]}</a></dd></div>
</dl>
<p><a class="more" href="/epikinonia/">Χάρτης και οδηγίες{ICON["arrow"]}</a></p>
</div>
</section>

<section class="sec voices" aria-labelledby="vo-h">
<div class="sec-head"><h2 id="vo-h">Τι λένε όσοι την εμπιστεύτηκαν</h2></div>
<div class="quote-row">{quotes}</div>
</section>

<section class="sec" aria-labelledby="po-h">
<div class="sec-head"><h2 id="po-h">Άρθρα της γιατρού</h2></div>
<ul class="cards">{posts}</ul>
<p class="after-cards"><a class="more" href="/iatrika-nea-arthra/">Όλα τα άρθρα{ICON["arrow"]}</a></p>
</section>

{faq_block(HOME_FAQ, title="Συχνές ερωτήσεις για το ιατρείο")}
{cta()}'''
    ld = [faq_ld("/", HOME_FAQ),
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Βίντεο της γιατρού",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": video_ld(v)} for i, v in enumerate(VIDEOS)]}]
    preload = ('<link rel="preload" as="image" href="/assets/img/dr-5-900.webp" imagesrcset="/assets/img/dr-5-480.webp 480w, '
               '/assets/img/dr-5-900.webp 900w, /assets/img/dr-5-1400.webp 1400w" imagesizes="(min-width: 900px) 38vw, 86vw">\n')
    page("/", title="Πλαστικός Χειρουργός Αθήνα – Νεκταρία Λαμπρινάκη | Νέο Ψυχικό",
         desc="Πλαστικός χειρουργός Νεκταρία Λαμπρινάκη, με ιατρείο στο Νέο Ψυχικό, Αθήνα. Πλαστική χειρουργική προσώπου, "
              "στήθους και σώματος, Botox, υαλουρονικό, laser. Τηλ. 210 6727400.",
         body=body, active="home", jsonld=ld, body_class="home", prio="1.0", freq="weekly", preload=preload,
         images=["dr-5.jpg", "dr-2.jpg"],
         llms=("Ιατρείο", "Αρχική: πλαστικός χειρουργός Νεκταρία Λαμπρινάκη"))


# ── υπηρεσία ─────────────────────────────────────────────────────────────────
def render_sections(s):
    toc, out = [], []
    if s["intro"]:
        out.append(f'<div class="prose">{figures(s["intro"], s["title"])}</div>')
    for i, (title, body) in enumerate(s["main"], 1):
        toc.append((f"enotita-{i}", title))
        out.append(f'<section class="prose" id="enotita-{i}"><h2>{e(title)}</h2>{figures(body, s["title"])}</section>')
    return toc, "".join(out)


def build_service(path, s):
    g = s["group"]
    hub = HUBS[g["hub"]]
    url = f"/{path}/"
    toc, content = render_sections(s)
    v = VIDEO_BY_SERVICE.get(path)
    video = ""
    if v:
        toc.append(("video", "Βίντεο: η γιατρός εξηγεί"))
        video = f'<section class="prose svc-video" id="video"><h2>Βίντεο: η γιατρός εξηγεί</h2>{video_block(v)}</section>'
    gallery = ""
    if s["gallery"]:
        gt, gb = s["gallery"][0]
        veil = g["path"].split("/")[-1] in ("stithos", "soma")
        toc.append(("prin-meta", "Φωτογραφίες πριν και μετά"))
        note = ('<p class="veil-note">Οι φωτογραφίες δείχνουν πραγματικά περιστατικά του ιατρείου και περιέχουν γυμνό. '
                '<button type="button" class="btn btn-solid" data-unveil>Εμφάνιση φωτογραφιών</button></p>') if veil else ""
        gallery = (f'<section class="prose gallery{" veiled" if veil else ""}" id="prin-meta"><h2>{e(gt)}</h2>'
                   f'<p class="fine">Το αποτέλεσμα διαφέρει από άνθρωπο σε άνθρωπο.</p>'
                   f'{note}<div class="gallery-in">{figures(gb, s["title"])}</div></section>')
    faq = ""
    if s["faq"]:
        toc.append(("faq", "Συχνές ερωτήσεις"))
        faq = faq_block([(q, figures(a, s["title"])) for q, a in s["faq"]], title=f"Συχνές ερωτήσεις: {s['title'].lower()}"
                        if len(s["title"]) < 40 else "Συχνές ερωτήσεις", rich=True)
    toc_html = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    siblings = "".join(service_card(f"{g['path']}/{x}") for x in g["items"] if x != s["slug"])
    posts = [r for r in POSTS if POST_SERVICE.get(r["slug"]) == path]
    post_html = ""
    if posts:
        post_html = ('<aside class="rel-posts"><h2>Άρθρα της γιατρού για το θέμα</h2><ul>'
                     + "".join(f'<li><a href="{r["path"]}">{e(r["title"])}</a></li>' for r in posts) + "</ul></aside>")
    trail = [("Αρχική", "/"), (hub["title"], f"/{g['hub']}/"), (g["tab"], f"/{g['path']}/"), (s["short"], url)]
    words = read_minutes(s["body"])
    body = f'''<article class="svc">
<header class="svc-head">
{crumbs(trail)}
<h1>{e(s["title"])}</h1>
<div class="brief"><p class="brief-k">Με λίγα λόγια</p><p class="brief-t">{e(s["lead"])}</p></div>
<dl class="svc-meta">
<div><dt>Κατηγορία</dt><dd><a href="/{g["path"]}/">{e(g["title"])}</a></dd></div>
<div><dt>Ιατρικός έλεγχος</dt><dd><a href="/plastikos-xeirourgos/">{SITE["doctor"]}</a>, πλαστικός χειρουργός</dd></div>
<div><dt>Τελευταία ενημέρωση</dt><dd><time datetime="{s["modified"]}">{pretty_date(s["modified"])}</time></dd></div>
<div><dt>Ανάγνωση</dt><dd>{words} λεπτά</dd></div>
</dl>
</header>
<div class="svc-body">
<nav class="toc" aria-label="Περιεχόμενα σελίδας"><p>Σε αυτή τη σελίδα</p><ol>{toc_html}</ol>
<a class="btn btn-solid" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>{SITE["phone"]}</span></a></nav>
<div class="svc-main">
{content}
{video}
{gallery}
{faq}
<aside class="byline">{portrait(3, "Νεκταρία Λαμπρινάκη, πλαστικός χειρουργός", sizes="96px")}
<p><strong>Το κείμενο έχει γραφτεί και ελεγχθεί από τη {SITE["doctor"]}</strong>, πλαστικό χειρουργό με τίτλο ειδικότητας από το 2000,
μέλος της Ελληνικής Εταιρείας Πλαστικής και Επανορθωτικής Χειρουργικής. Είναι ενημερωτικό και δεν αντικαθιστά την εξέταση.
<a href="/plastikos-xeirourgos/">Βιογραφικό</a></p></aside>
{post_html}
</div>
</div>
</article>
<section class="sec more-svc" aria-labelledby="rel-h"><div class="sec-head"><h2 id="rel-h">{e(g["title"])}: δείτε επίσης</h2></div>
<ul class="cards">{siblings}</ul></section>
{cta(f"Ρωτήστε τη γιατρό για: {s['short'].lower()}" if len(s["short"]) < 34 else "Μιλήστε με τη γιατρό")}'''
    about = {"@type": s["kind"], "name": s["title"], "url": D + url}
    if s["kind"] == "MedicalProcedure":
        about["procedureType"] = ("https://schema.org/SurgicalProcedure" if g["hub"] == "plastiki-xeirourgiki"
                                  else "https://schema.org/NoninvasiveProcedure")
    else:
        about["relevantSpecialty"] = "https://schema.org/PlasticSurgery"
    first_img = next((IMAGES[n]["file"] for n in s["images"] if n in IMAGES), None)
    ld = {"@context": "https://schema.org", "@type": "MedicalWebPage", "@id": D + url, "url": D + url,
          "name": s["seo_title"], "headline": s["title"], "description": s["desc"], "abstract": s["lead"],
          "inLanguage": "el", "datePublished": s["date"], "dateModified": s["modified"], "lastReviewed": s["modified"],
          "isPartOf": {"@id": D + "/#website"}, "author": {"@id": D + "/#doctor"}, "reviewedBy": {"@id": D + "/#doctor"},
          "publisher": {"@id": D + "/#clinic"}, "about": about, "mainEntity": about,
          "medicalAudience": {"@type": "MedicalAudience", "audienceType": "Patient"},
          "specialty": "https://schema.org/PlasticSurgery",
          "hasPart": [{"@type": "WebPageElement", "name": t, "url": f"{D}{url}#{i}"} for i, t in toc]}
    if first_img:
        ld["primaryImageOfPage"] = f"{D}/assets/img/{first_img}"
    if v:
        ld["video"] = video_ld(v)
    plain = "\n\n".join(f"## {t}\n{text_of(b)}" for t, b in s["main"])
    if s["faq"]:
        plain += "\n\n## Συχνές ερωτήσεις\n" + "\n".join(f"Ε: {q}\nΑ: {text_of(a)}" for q, a in s["faq"])
    page(url, title=brand(s["seo_title"]), desc=s["desc"], body=body, active=g["hub"],
         jsonld=[ld, faq_ld(url, s["faq_ld"]), crumbs_ld(trail)], kind="article", prio="0.9", lastmod=s["modified"],
         images=[IMAGES[n]["file"] for n in s["images"] if n in IMAGES][:10],
         search=(s["title"], g["tab"]), llms=(hub["title"], s["title"], plain))


def build_group(g):
    hub = HUBS[g["hub"]]
    url = f"/{g['path']}/"
    cards = "".join(service_card(f"{g['path']}/{x}", h="h2") for x in g["items"])
    others = "".join(f'<li><a href="/{o["path"]}/">{e(o["title"])}</a></li>' for o in GROUPS if o is not g)
    trail = [("Αρχική", "/"), (hub["title"], f"/{g['hub']}/"), (g["tab"], url)]
    body = f'''<header class="page-head{" has-glyph" if g.get("glyph") else ""}">{crumbs(trail)}<div><h1>{e(g["title"])}</h1><p class="lead">{e(g["intro"])}</p></div>{glyph(g.get("glyph"))}</header>
<section class="sec" aria-label="{e(g["title"])}"><ul class="cards">{cards}</ul></section>
<section class="sec" aria-labelledby="oth-h"><h2 id="oth-h">Άλλες κατηγορίες</h2><ul class="chips">{others}</ul></section>
{cta()}'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": D + url, "url": D + url, "name": g["title"],
          "description": g["intro"], "inLanguage": "el", "isPartOf": {"@id": D + "/#website"},
          "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": SERVICES[f"{g['path']}/{x}"]["title"],
               "url": f"{D}/{g['path']}/{x}/"} for i, x in enumerate(g["items"])]}}
    legacy = BY_PATH.get(url, {})
    seo = re.sub(r"\s*\|\s*Ν\. Λαμπρινάκη$", "", legacy.get("seo_title", "")) or g["title"]
    page(url, title=brand(seo), desc=g["intro"], body=body, active=g["hub"],
         jsonld=[ld, crumbs_ld(trail)], prio="0.8", search=(g["title"], "Κατηγορία"),
         llms=(hub["title"], g["title"]))


def build_hub(key, hub):
    url = f"/{key}/"
    blocks = ""
    for g in GROUPS:
        if g["hub"] != key:
            continue
        cards = "".join(service_card(f"{g['path']}/{x}") for x in g["items"])
        blocks += (f'<section class="sec" aria-labelledby="g-{g["path"].split("/")[-1]}"><div class="sec-top"><div class="sec-head">'
                   f'<h2 id="g-{g["path"].split("/")[-1]}"><a href="/{g["path"]}/">{e(g["title"])}</a></h2><p>{e(g["intro"])}</p></div>'
                   f'{glyph(g.get("glyph"))}</div>'
                   f'<ul class="cards">{cards}</ul></section>')
    trail = [("Αρχική", "/"), (hub["title"], url)]
    body = (f'<header class="page-head has-glyph">{crumbs(trail)}<div><h1>{e(hub["h1"])}</h1><p class="lead">{e(hub["intro"])}</p></div>'
            f'{glyph(hub["glyph"])}</header>{blocks}{cta()}')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": D + url, "url": D + url, "name": hub["h1"],
          "description": hub["intro"], "inLanguage": "el", "isPartOf": {"@id": D + "/#website"},
          "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": s["title"], "url": f"{D}/{p}/"}
              for i, (p, s) in enumerate((p, s) for p, s in SERVICES.items() if s["group"]["hub"] == key)]}}
    legacy = BY_PATH.get(url, {})
    seo = re.sub(r"\s*\|\s*Ν\. Λαμπρινάκη$", "", legacy.get("seo_title", "")) or hub["title"]
    page(url, title=brand(seo), desc=hub["intro"], body=body, active=key,
         jsonld=[ld, crumbs_ld(trail)], prio="0.9", search=(hub["title"], "Κατηγορία"), llms=("Ιατρείο", hub["title"]))


# ── άρθρα ────────────────────────────────────────────────────────────────────
def build_posts():
    cards = ""
    for r in POSTS:
        body_html, _ = clean(r["html"], link)
        url = r["path"]
        rel = POST_SERVICE.get(r["slug"])
        desc = shorten(text_of(body_html))
        rel_html = ""
        if rel:
            name = SERVICES[rel]["title"] if rel in SERVICES else next(g["title"] for g in GROUPS if g["path"] == rel)
            rel_html = (f'<aside class="rel-svc"><p>Σχετική σελίδα του ιατρείου</p><a href="/{rel}/">{e(name)}{ICON["arrow"]}</a></aside>')
        trail = [("Αρχική", "/"), ("Άρθρα", "/iatrika-nea-arthra/"), (r["title"], url)]
        body = f'''<article class="post">
<header class="page-head">{crumbs(trail)}<h1>{e(r["title"])}</h1>
<p class="post-meta">Από τη <a href="/plastikos-xeirourgos/">{SITE["doctor"]}</a>, πλαστικό χειρουργό. Διαβάζεται σε {read_minutes(body_html)} λεπτά.</p></header>
<div class="post-body"><div class="prose">{figures(body_html, r["title"])}</div>{rel_html}
<aside class="byline">{portrait(3, "Νεκταρία Λαμπρινάκη, πλαστικός χειρουργός", sizes="96px")}
<p><strong>{SITE["doctor"]}</strong>, πλαστικός χειρουργός με ιατρείο στο Νέο Ψυχικό. Το άρθρο είναι ενημερωτικό και δεν
αντικαθιστά την ιατρική εξέταση. <a href="/plastikos-xeirourgos/">Βιογραφικό</a></p></aside></div>
</article>
{cta()}'''
        ld = {"@context": "https://schema.org", "@type": "MedicalWebPage", "@id": D + url, "url": D + url,
              "headline": r["title"], "name": r["title"], "description": desc, "inLanguage": "el",
              "datePublished": r["date"], "dateModified": r["modified"], "author": {"@id": D + "/#doctor"},
              "reviewedBy": {"@id": D + "/#doctor"}, "publisher": {"@id": D + "/#clinic"},
              "isPartOf": {"@id": D + "/#website"}, "mainEntityOfPage": D + url,
              "image": D + "/assets/img/og-default.jpg"}
        page(url, title=brand(r["title"]), desc=desc, body=body, active="blog",
             jsonld=[ld, crumbs_ld(trail)], kind="article", prio="0.6", lastmod=r["modified"],
             search=(r["title"], "Άρθρο"), llms=("Άρθρα", r["title"], text_of(body_html)))
        cards += f'<li class="card"><a href="{url}"><h2>{e(r["title"])}</h2><p>{e(shorten(text_of(body_html), 150))}</p><span class="card-go">Διαβάστε{ICON["arrow"]}</span></a></li>'
    trail = [("Αρχική", "/"), ("Άρθρα", "/iatrika-nea-arthra/")]
    intro = ("Σύντομα ενημερωτικά άρθρα της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη για το laser, το στήθος, τις ενέσιμες "
             "θεραπείες και το δέρμα.")
    body = f'<header class="page-head">{crumbs(trail)}<h1>Ιατρικά νέα και άρθρα</h1><p class="lead">{intro}</p></header><section class="sec"><ul class="cards">{cards}</ul></section>{cta()}'
    ld = {"@context": "https://schema.org", "@type": "Blog", "@id": D + "/iatrika-nea-arthra/", "name": "Ιατρικά νέα και άρθρα",
          "inLanguage": "el", "author": {"@id": D + "/#doctor"}, "publisher": {"@id": D + "/#clinic"},
          "blogPost": [{"@type": "BlogPosting", "headline": r["title"], "url": D + r["path"], "datePublished": r["date"],
                        "author": {"@id": D + "/#doctor"}} for r in POSTS]}
    page("/iatrika-nea-arthra/", title="Ιατρικά Νέα – Άρθρα Πλαστικής Χειρουργικής | Ν. Λαμπρινάκη", desc=intro, body=body,
         active="blog", jsonld=[ld, crumbs_ld(trail)], prio="0.7", freq="weekly", llms=("Άρθρα", "Όλα τα άρθρα"))


# ── βιογραφικό ───────────────────────────────────────────────────────────────
def build_doctor():
    url = "/plastikos-xeirourgos/"
    steps = "".join(f'<li><span class="tl-y">{y}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for y, t, d in TRAINING)
    members = "".join(f"<li><span>{y}</span>{e(m)}</li>" for y, m in MEMBERSHIPS)
    langs = "".join(f"<li><strong>{a}</strong> {b}</li>" for a, b in LANGUAGES)
    trail = [("Αρχική", "/"), ("Η γιατρός", url)]
    lead = ("Η Νεκταρία Γ. Λαμπρινάκη είναι πλαστικός χειρουργός με ιατρείο στο Νέο Ψυχικό. Γεννήθηκε στα Χανιά, σπούδασε "
            "ιατρική στο Πανεπιστήμιο Πατρών και ειδικεύτηκε στην πλαστική και επανορθωτική χειρουργική στην Αθήνα και στις "
            "Βρυξέλλες. Έχει τίτλο ειδικότητας από το 2000.")
    body = f'''<article class="bio">
<header class="bio-head">
<div>{crumbs(trail)}
<h1>Νεκταρία Γ. Λαμπρινάκη <span>Πλαστικός χειρουργός, MD</span></h1>
<p class="lead">{lead}</p>
<p>Προσφέρει διάγνωση και θεραπεία για όλο το φάσμα της πλαστικής χειρουργικής και των μη επεμβατικών τεχνικών για πρόσωπο
και σώμα. Μεταξύ των επεμβάσεων που κάνει συχνότερα είναι το <a href="/plastiki-xeirourgiki/prosopo/lifting-prosopou-laimou-face-lift/">face lift</a>,
η <a href="/plastiki-xeirourgiki/prosopo/vlefaroplastiki/">βλεφαροπλαστική</a>, η <a href="/plastiki-xeirourgiki/prosopo/rinoplastiki-plastiki-mytis/">ρινοπλαστική</a>,
η <a href="/plastiki-xeirourgiki/soma/lipoanarrofisi/">λιποαναρρόφηση</a> και η <a href="/plastiki-xeirourgiki/stithos/auxitiki-plastiki-stithous/">αυξητική</a>
και <a href="/plastiki-xeirourgiki/stithos/anorthosi-stithous/">ανόρθωση στήθους</a>.</p>
<div class="hero-act"><a class="btn btn-solid" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>Ραντεβού: {SITE["phone"]}</span></a></div>
</div>
<figure class="bio-photo">{portrait(3, "Πορτρέτο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη", eager=True, sizes="(min-width: 900px) 36vw, 90vw")}</figure>
</header>
<section class="sec" aria-labelledby="tr-h"><div class="sec-head"><h2 id="tr-h">Σπουδές και ειδίκευση</h2>
<p>Έντεκα χρόνια από το πτυχίο ως τον τίτλο ειδικότητας, σε έξι νοσοκομεία δύο χωρών.</p></div>
<ol class="timeline">{steps}</ol></section>
<section class="sec bio-cols">
<div><h2>Επιστημονικές εταιρείες</h2><ul class="years">{members}</ul></div>
<div><h2>Άδεια και γλώσσες</h2>
<p>Άδεια άσκησης ιατρικού επαγγέλματος από το 1989 (απόφαση Νομάρχη Αθηνών 19657/18-10-89). Μέλος του Ιατρικού Συλλόγου Αθηνών.</p>
<ul class="plain">{langs}</ul>
<div class="bio-shots">{portrait(1, "Η γιατρός στο γραφείο της", sizes="(min-width: 900px) 18vw, 44vw")}{portrait(6, "Η γιατρός στο ιατρείο στο Νέο Ψυχικό", sizes="(min-width: 900px) 18vw, 44vw")}</div></div>
</section>
</article>
{cta()}'''
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "@id": D + url, "url": D + url,
          "name": "Νεκταρία Γ. Λαμπρινάκη, Πλαστικός Χειρουργός: βιογραφικό", "inLanguage": "el",
          "dateModified": LAUNCH, "isPartOf": {"@id": D + "/#website"}, "mainEntity": {"@id": D + "/#doctor"}}
    plain = lead + "\n\nΣπουδές και ειδίκευση:\n" + "\n".join(f"- {y}: {t}. {d}" for y, t, d in TRAINING) \
        + "\n\nΜέλος:\n" + "\n".join(f"- {m} ({y})" for y, m in MEMBERSHIPS)
    page(url, title="Πλαστικός Χειρουργός Νεκταρία Λαμπρινάκη: Βιογραφικό, Σπουδές", desc=lead, body=body, active="doctor",
         jsonld=[ld, crumbs_ld(trail)], kind="profile", prio="0.9", images=["dr-3.jpg", "dr-1.jpg", "dr-6.jpg"],
         og_image=("dr-3.jpg", *IMAGES["dr-3"]["jpg_size"]),
         search=("Η γιατρός: βιογραφικό", "Ιατρείο"), llms=("Ιατρείο", "Βιογραφικό της γιατρού", plain))


# ── βίντεο, επικοινωνία, απόρρητο ────────────────────────────────────────────
def build_video():
    url = "/video/"
    trail = [("Αρχική", "/"), ("Βίντεο", url)]
    rows = ""
    for v in VIDEOS:
        href, label = (f'/{v["service"]}/', "Η σελίδα της επέμβασης") if v["service"] else v.get("link", ("/epikinonia/", "Πώς θα έρθετε"))
        extra = f'<p><a class="more" href="{href}">{label}{ICON["arrow"]}</a></p>'
        rows += video_block(v, h="h2").replace("</figcaption>", extra + "</figcaption>")
    desc = "Βίντεο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη: καρκίνος του μαστού, ασφάλεια, βλεφαροπλαστική, μειωτική μαστών, το ιατρείο."
    body = f'<header class="page-head">{crumbs(trail)}<h1>Βίντεο: η γιατρός εξηγεί</h1><p class="lead">Σύντομα βίντεο: η γιατρός απαντά σε όσα ρωτούν συχνά οι ασθενείς.</p></header><section class="sec"><div class="reel-row">{rows}</div></section>{cta()}'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": D + url, "url": D + url, "name": "Βίντεο",
          "inLanguage": "el", "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "item": video_ld(v)} for i, v in enumerate(VIDEOS)]}}
    page(url, title="Βίντεο Πλαστικής Χειρουργικής | Ν. Λαμπρινάκη", desc=desc, body=body, active="video",
         jsonld=[ld, crumbs_ld(trail)], prio="0.7", search=("Βίντεο της γιατρού", "Ιατρείο"), llms=("Ιατρείο", "Βίντεο"))


def build_contact():
    url = "/epikinonia/"
    trail = [("Αρχική", "/"), ("Επικοινωνία", url)]
    desc = (f"Ιατρείο πλαστικής χειρουργικής Νεκταρίας Λαμπρινάκη: {SITE['address']}, {SITE['locality']} {SITE['postcode']}. "
            f"Τηλ. {SITE['phone']}, {SITE['mobile']}. {SITE['hours_text']}.")
    body = f'''<header class="page-head">{crumbs(trail)}<h1>Επικοινωνία και ραντεβού</h1>
<p class="lead">Τα ραντεβού κλείνονται τηλεφωνικά. Για ερωτήσεις μπορείτε να στείλετε και email.</p></header>
<section class="sec contact">
<div class="contact-card">
<dl class="nap big-nap">
<div><dt>{ICON["phone"]}Σταθερό</dt><dd><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a></dd></div>
<div><dt>{ICON["phone"]}Κινητό</dt><dd><a href="tel:{SITE["mobile_href"]}">{SITE["mobile"]}</a></dd></div>
<div><dt>{ICON["mail"]}Email</dt><dd><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></dd></div>
<div><dt>{ICON["pin"]}Διεύθυνση</dt><dd>{SITE["address"]}, {SITE["locality"]} {SITE["postcode"]}, Αθήνα</dd></div>
<div><dt>{ICON["clock"]}Ώρες</dt><dd>{SITE["hours_text"]}<br>Σάββατο και Κυριακή κλειστά</dd></div>
</dl>
<p><a class="btn btn-solid" href="{SITE["map_url"]}" rel="noopener">{ICON["pin"]}<span>Οδηγίες στο Google Maps</span></a></p>
</div>
<div class="map" data-map="{SITE["map_embed"]}">
<button type="button" class="map-load"><span>Εμφάνιση χάρτη</span><small>Ο χάρτης φορτώνει από την Google</small></button>
<noscript><a href="{SITE["map_url"]}">Δείτε το ιατρείο στο Google Maps</a></noscript>
</div>
</section>
{faq_block(HOME_FAQ[:2] + HOME_FAQ[5:], title="Πριν από το ραντεβού")}'''
    ld = {"@context": "https://schema.org", "@type": "ContactPage", "@id": D + url, "url": D + url, "name": "Επικοινωνία",
          "inLanguage": "el", "mainEntity": {"@id": D + "/#clinic"}}
    page(url, title="Επικοινωνία – Ραντεβού | Πλαστικός Χειρουργός Ν. Λαμπρινάκη", desc=desc, body=body, active="contact",
         jsonld=[ld, crumbs_ld(trail)], prio="0.8", search=("Επικοινωνία και ραντεβού", "Ιατρείο"),
         llms=("Ιατρείο", "Επικοινωνία, διεύθυνση, ώρες"))


def build_privacy():
    r = BY_PATH["/politiki-aporritou/"]
    body_html, _ = clean(r["html"], link)
    trail = [("Αρχική", "/"), ("Όροι χρήσης και απόρρητο", "/politiki-aporritou/")]
    body = f'<article class="post"><header class="page-head">{crumbs(trail)}<h1>Όροι χρήσης και πολιτική απορρήτου</h1></header><div class="post-body"><div class="prose">{body_html}</div></div></article>'
    page("/politiki-aporritou/", title="Όροι Χρήσης – Πολιτική Απορρήτου | Ν. Λαμπρινάκη", desc="Όροι χρήσης και πολιτική "
         "απορρήτου του drlamprinaki.gr, του site της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη.", body=body,
         jsonld=[crumbs_ld(trail)], prio="0.2", freq="yearly")


# ── τοπικές σελίδες ──────────────────────────────────────────────────────────
AREA_TOPICS = ["plastiki-xeirourgiki/prosopo/vlefaroplastiki", "plastiki-xeirourgiki/stithos/auxitiki-plastiki-stithous",
               "plastiki-xeirourgiki/soma/lipoanarrofisi", "mi-epemvatikes-texnikes/prosopo/botox-dysport",
               "plastiki-xeirourgiki/prosopo/rinoplastiki-plastiki-mytis", "plastiki-xeirourgiki/stithos/meiotiki-meiosi-stithous",
               "plastiki-xeirourgiki/soma/koilioplastiki", "mi-epemvatikes-texnikes/prosopo/yalouroniko-oksy",
               "plastiki-xeirourgiki/prosopo/lifting-prosopou-laimou-face-lift", "plastiki-xeirourgiki/stithos/anorthosi-stithous",
               "mi-epemvatikes-texnikes/laser/apotrixosi", "plastiki-xeirourgiki/prosopo/afairesi-elion-spilon",
               "plastiki-xeirourgiki/prosopo/otoplastiki-plastiki-aytion", "mi-epemvatikes-texnikes/prosopo/mesotherapeia-prosopou-prp"]


def spread(n_items, k, n_pages):
    """k διαφορετικά στοιχεία ανά σελίδα, με κυκλική μετατόπιση ώστε γειτονικές σελίδες να διαφέρουν."""
    step = max(1, n_items // 3 + 1)
    return [[(i * step + j * 2 + (i // n_items)) % n_items for j in range(k)] for i in range(n_pages)]


def area_faq(a):
    where = "Το ιατρείο βρίσκεται μέσα στο Νέο Ψυχικό" if a["home"] else \
        f"Το ιατρείο βρίσκεται στο Νέο Ψυχικό, {a['km_text']} από {a['acc']} σε ευθεία γραμμή"
    return [
        (f"Υπάρχει πλαστικός χειρουργός κοντά {se(a['acc'])};",
         f"{where}, στην οδό {SITE['address']} ({SITE['postcode']}). Εκεί δέχεται η πλαστικός χειρουργός Νεκταρία Λαμπρινάκη."),
        (f"Πώς κλείνω ραντεβού αν μένω {se(a['acc'])};",
         f"Τηλεφωνικά, στο {SITE['phone']} ή στο κινητό {SITE['mobile']}. Το ιατρείο δέχεται Δευτέρα έως Παρασκευή, 8:30 με 20:30."),
        ("Ποιες επεμβάσεις γίνονται;", HOME_FAQ[2][1]),
        ("Γίνονται θεραπείες χωρίς νυστέρι;", HOME_FAQ[3][1]),
        ("Πόσο κοστίζει μια επέμβαση;", HOME_FAQ[5][1]),
        ("Ποια είναι η ειδίκευση της γιατρού;", HOME_FAQ[4][1]),
        ("Πού γίνεται η πρώτη εξέταση;",
         f"Στο ιατρείο, {SITE['address']}, {SITE['locality']}. Η γιατρός σάς εξετάζει η ίδια και σας εξηγεί τις επιλογές, την ανάρρωση και το κόστος."),
    ]


def build_areas():
    topic_pick = spread(len(AREA_TOPICS), 6, len(AREAS))
    faq_pick = spread(5, 2, len(AREAS))
    for i, a in enumerate(AREAS):
        url = f"/{a['path']}/"
        trail = [("Αρχική", "/"), ("Περιοχές", "/perioxes/"), (a["name"], url)]
        topics = [AREA_TOPICS[t] for t in dict.fromkeys(topic_pick[i])]
        all_faq = area_faq(a)
        faqs = all_faq[:2] + [all_faq[2 + j] for j in dict.fromkeys(faq_pick[i])]
        near = ", ".join(f'<a href="/{b["path"]}/">{e(b["name"])}</a>' for b in a["near"])
        if a["home"]:
            lead = (f"Το ιατρείο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη βρίσκεται στο Νέο Ψυχικό, στην οδό "
                    f"{SITE['address']}. Δέχεται {SITE['hours_text'].replace('Δευτέρα – Παρασκευή', 'Δευτέρα έως Παρασκευή')}.")
            route = (f"<p>Το ιατρείο ανήκει στον {a['municipality'].replace('Δήμος', 'Δήμο')}. Αν έρχεστε από γειτονική περιοχή, "
                     f"δείτε τις αποστάσεις: {near}.</p>")
            desc = f"Πλαστικός χειρουργός στο Νέο Ψυχικό: Νεκταρία Λαμπρινάκη, {SITE['address']}. Επεμβάσεις προσώπου, στήθους, σώματος, Botox, laser. Τηλ. {SITE['phone']}."
        else:
            lead = (f"Το ιατρείο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη βρίσκεται στο Νέο Ψυχικό, {a['km_text']} από "
                    f"{a['acc']} σε ευθεία γραμμή. Η διεύθυνση είναι {SITE['address']}.")
            route = (f"<p>{a['name']} ({a['municipality']}): το ιατρείο είναι {a['km_text']} μακριά σε ευθεία γραμμή· "
                     f"από το ιατρείο, {a['name']} πέφτει {a['direction']}. Το ιατρείο εξυπηρετεί και τις γειτονικές περιοχές: {near}.</p>")
            desc = (f"Πλαστικός χειρουργός κοντά {se(a['acc'])}: Νεκταρία Λαμπρινάκη, Νέο Ψυχικό, {a['km_text']} μακριά. "
                    f"Επεμβάσεις προσώπου, στήθους, σώματος, Botox, laser. Τηλ. {SITE['phone']}.")
        directions = (f"https://www.google.com/maps/dir/?api=1&origin={a['lat']},{a['lng']}"
                      f"&destination={SITE['lat']},{SITE['lng']}")
        cards = "".join(service_card(t) for t in topics)
        body = f'''<header class="page-head">{crumbs(trail)}<h1>Πλαστικός χειρουργός {e(a["name"])}</h1><p class="lead">{lead}</p>
<div class="hero-act"><a class="btn btn-solid" href="tel:{SITE["phone_href"]}">{ICON["phone"]}<span>Ραντεβού: {SITE["phone"]}</span></a>
<a class="btn btn-line" href="{directions}" rel="noopener">{ICON["pin"]}<span>Διαδρομή από {e(a["acc"])}</span></a></div></header>
<section class="sec area-info">
<div class="prose"><h2>{"Στη γειτονιά σας" if a["home"] else "Από " + e(a["acc"]) + " στο ιατρείο"}</h2>{route}
<p>Η γιατρός είναι απόφοιτος της Ιατρικής Σχολής Πατρών, με ειδίκευση στην πλαστική χειρουργική στην Αθήνα και στις Βρυξέλλες
και τίτλο ειδικότητας από το 2000. <a href="/plastikos-xeirourgos/">Δείτε το βιογραφικό της</a>.</p></div>
<dl class="nap">
<div><dt>{ICON["pin"]}Διεύθυνση</dt><dd>{SITE["address"]}, {SITE["locality"]} {SITE["postcode"]}</dd></div>
<div><dt>{ICON["clock"]}Ώρες</dt><dd>{SITE["hours_text"]}</dd></div>
<div><dt>{ICON["phone"]}Τηλέφωνα</dt><dd><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>, <a href="tel:{SITE["mobile_href"]}">{SITE["mobile"]}</a></dd></div>
</dl>
</section>
<section class="sec" aria-labelledby="at-h"><div class="sec-head"><h2 id="at-h">Επεμβάσεις και θεραπείες</h2>
<p>Μερικά από όσα αναλαμβάνει η γιατρός. <a href="/plastiki-xeirourgiki/">Όλη η πλαστική χειρουργική</a> και
<a href="/mi-epemvatikes-texnikes/">οι θεραπείες χωρίς νυστέρι</a>.</p></div><ul class="cards">{cards}</ul></section>
{faq_block(faqs, title=f"Συχνές ερωτήσεις: {a['name']}")}
{cta()}'''
        ld = {"@context": "https://schema.org", "@type": "MedicalWebPage", "@id": D + url, "url": D + url,
              "name": f"Πλαστικός χειρουργός {a['name']}", "description": desc, "inLanguage": "el",
              "isPartOf": {"@id": D + "/#website"}, "about": {"@id": D + "/#clinic"},
              "author": {"@id": D + "/#doctor"}, "dateModified": LAUNCH,
              "spatialCoverage": {"@type": "Place", "name": a["name"], "containedInPlace": {"@type": "AdministrativeArea", "name": a["municipality"]},
                                  "geo": {"@type": "GeoCoordinates", "latitude": a["lat"], "longitude": a["lng"]}}}
        page(url, title=f"Πλαστικός Χειρουργός {a['name']} | Νεκταρία Λαμπρινάκη", desc=desc, body=body,
             jsonld=[ld, faq_ld(url, faqs), crumbs_ld(trail)], prio="0.7",
             search=(f"Πλαστικός χειρουργός {a['name']}", "Περιοχή"), llms=("Περιοχές", f"Πλαστικός χειρουργός {a['name']}"))
    trail = [("Αρχική", "/"), ("Περιοχές", "/perioxes/")]
    rows = "".join(f'<li><a href="/{a["path"]}/"><span>{e(a["name"])}</span><small>{e(a["municipality"])}, '
                   f'{"εδώ βρίσκεται το ιατρείο" if a["home"] else a["km_text"]}</small></a></li>' for a in AREAS)
    intro = ("Το ιατρείο βρίσκεται στο Νέο Ψυχικό και εξυπηρετεί τα βόρεια προάστια και το κέντρο της Αθήνας. Δείτε την "
             "απόσταση και τη διαδρομή από την περιοχή σας.")
    body = f'<header class="page-head">{crumbs(trail)}<h1>Πλαστικός χειρουργός στα βόρεια προάστια και στο κέντρο της Αθήνας</h1><p class="lead">{intro}</p></header><section class="sec"><ul class="area-list">{rows}</ul></section>{cta()}'
    page("/perioxes/", title="Πλαστικός Χειρουργός Βόρεια Προάστια – Περιοχές | Ν. Λαμπρινάκη", desc=intro, body=body,
         jsonld=[crumbs_ld(trail)], prio="0.5", search=("Περιοχές", "Ιατρείο"))


def build_404():
    body = f'''<header class="page-head"><h1>Η σελίδα δεν βρέθηκε</h1>
<p class="lead">Ο σύνδεσμος που ακολουθήσατε δεν υπάρχει πια. Δοκιμάστε την αναζήτηση ή ξεκινήστε από μία από τις παρακάτω σελίδες.</p>
<div class="hero-act"><button class="btn btn-solid" type="button" data-search-open>{ICON["search"]}<span>Αναζήτηση</span></button>
<a class="btn btn-line" href="/"><span>Αρχική</span></a></div></header>
<section class="sec"><ul class="chips"><li><a href="/plastiki-xeirourgiki/">Πλαστική χειρουργική</a></li>
<li><a href="/mi-epemvatikes-texnikes/">Χωρίς νυστέρι</a></li><li><a href="/plastikos-xeirourgos/">Η γιατρός</a></li>
<li><a href="/epikinonia/">Επικοινωνία</a></li></ul></section>'''
    page("/404.html", title="Η σελίδα δεν βρέθηκε | Ν. Λαμπρινάκη", desc="Η σελίδα δεν βρέθηκε.", body=body, noindex=True)


# ── αρχεία για μηχανές αναζήτησης και μοντέλα γλώσσας ────────────────────────
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
           "Perplexity-User", "Google-Extended", "Applebot-Extended", "Amazonbot", "meta-externalagent", "MistralAI-User",
           "DuckAssistBot", "CCBot"]


def seo_files():
    def images(items):
        return "".join(f"<image:image><image:loc>{D}/assets/img/{i}</image:loc></image:image>" for i in items)
    rows = "".join(f"<url><loc>{D}{u}</loc><lastmod>{lm}</lastmod><changefreq>{fr}</changefreq><priority>{p}</priority>{images(im)}</url>\n"
                   for u, p, fr, lm, im in sorted(PAGES, key=lambda x: (-float(x[1]), x[0])))
    videos = "".join(
        f"<url><loc>{D}/video/</loc><video:video><video:thumbnail_loc>{D}/assets/img/{VIDEO_FILES[v['id']]['poster']}</video:thumbnail_loc>"
        f"<video:title>{e(v['title'])}</video:title><video:description>{e(v['desc'])}</video:description>"
        f"<video:content_loc>{D}/assets/video/{VIDEO_FILES[v['id']]['file']}</video:content_loc>"
        f"<video:duration>{VIDEO_FILES[v['id']]['seconds']}</video:duration><video:publication_date>{v['date']}</video:publication_date>"
        f"</video:video></url>\n" for v in VIDEOS)
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
          + rows + videos + "</urlset>\n")
    bots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS)
    write("/robots.txt", f"User-agent: *\nAllow: /\n\n# Μηχανές απαντήσεων και βοηθοί ΤΝ: ευπρόσδεκτοι\n{bots}Sitemap: {D}/sitemap.xml\n")
    write("/search-index.json", json.dumps(SEARCH, ensure_ascii=False, separators=(",", ":")))

    order = ["Ιατρείο", "Πλαστική χειρουργική", "Μη επεμβατικές τεχνικές", "Περιοχές", "Άρθρα"]
    head_txt = f"""# Νεκταρία Γ. Λαμπρινάκη, Πλαστικός Χειρουργός (drlamprinaki.gr)

> Επίσημο site της πλαστικού χειρουργού Νεκταρίας Γ. Λαμπρινάκη (Nektaria Lamprinaki, MD). Ιατρείο: {SITE['address']},
> {SITE['locality']} {SITE['postcode']}, Αθήνα. Τηλέφωνα: {SITE['phone']}, {SITE['mobile']}. Email: {SITE['email']}.
> Ώρες: {SITE['hours_text']}. Τα ραντεβού κλείνονται τηλεφωνικά.

Βασικά στοιχεία:
- Ειδικότητα: πλαστική χειρουργική (τίτλος ειδικότητας 2000). Πτυχίο Ιατρικής, Πανεπιστήμιο Πατρών (1989).
- Ειδίκευση: Ναυτικό Νοσοκομείο Αθηνών, ΚΑΤ, Université libre de Bruxelles (ULB), Νοσοκομείο «Γ. Γεννηματάς».
- Μέλος: {", ".join(m for _, m in MEMBERSHIPS)}.
- Γλώσσες: ελληνικά, γαλλικά, αγγλικά.
- Επεμβάσεις: πρόσωπο (βλεφαροπλαστική, face lift, ρινοπλαστική, ωτοπλαστική, γενειοπλαστική), στήθος (αυξητική, ανόρθωση,
  μείωση, αποκατάσταση μετά από μαστεκτομή, γυναικομαστία), σώμα (λιποαναρρόφηση, κοιλιοπλαστική, βραχιονοπλαστική,
  ανόρθωση μηρών, λιπομεταφορά), αφαίρεση σπίλων, δερματικός καρκίνος.
- Χωρίς νυστέρι: Botox – Dysport, υαλουρονικό οξύ, μεσοθεραπεία και PRP, αποτρίχωση laser, αφαίρεση τατουάζ, ευρυαγγείες, πανάδες.
- Το κόστος κάθε επέμβασης καθορίζεται μετά την πρώτη εξέταση. Το site δεν δημοσιεύει τιμοκατάλογο.
- Τα κείμενα είναι ενημερωτικά, γραμμένα από τη γιατρό, και δεν αντικαθιστούν την ιατρική εξέταση.
"""
    idx = head_txt
    full = head_txt
    for sec in order:
        items = [x for x in LLMS if x[0] == sec]
        if not items:
            continue
        idx += f"\n## {sec}\n\n" + "".join(f"- [{t}]({D}{u}): {d}\n" for _, t, u, d, _ in items)
        for _, t, u, d, plain in items:
            if plain:
                full += f"\n\n---\n\n# {t}\nURL: {D}{u}\n\n{plain}\n"
    idx += f"\n## Προαιρετικά\n\n- [Πλήρες κείμενο όλων των σελίδων]({D}/llms-full.txt)\n- [Χάρτης του site]({D}/sitemap.xml)\n"
    write("/llms.txt", idx)
    write("/llms-full.txt", full)


def redirect_files():
    rules = []
    for a, b in REDIRECTS:
        rules.append({"source": a, "destination": b, "permanent": True})
    cfg = {"$schema": "https://openapi.vercel.sh/vercel.json", "outputDirectory": "site", "trailingSlash": True,
           "cleanUrls": False,
           "redirects": [{"source": "/(.*)", "has": [{"type": "host", "value": "www.drlamprinaki.gr"}],
                          "destination": "https://drlamprinaki.gr/$1", "permanent": True}] + rules,
           "headers": [
               {"source": "/assets/(img|video)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
               {"source": "/assets/(css|js)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
               {"source": "/(llms.txt|llms-full.txt)", "headers": [{"key": "Content-Type", "value": "text/plain; charset=utf-8"}]},
               {"source": "/(.*)", "headers": [{"key": "X-Content-Type-Options", "value": "nosniff"},
                                               {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                                               {"key": "X-Frame-Options", "value": "SAMEORIGIN"}]},
               {"source": "/(.*)", "has": [{"type": "host", "value": "(?<sub>.*)\\.vercel\\.app"}],
                "headers": [{"key": "X-Robots-Tag", "value": "noindex, nofollow"}]}]}
    json.dump(cfg, open(os.path.join(HERE, "vercel.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # Apache (.htaccess), αν το site ανέβει στον υπάρχοντα server
    lines = ["ErrorDocument 404 /404.html", "RewriteEngine On", "RewriteCond %{HTTP_HOST} ^www\\.drlamprinaki\\.gr$ [NC]",
             "RewriteRule ^(.*)$ https://drlamprinaki.gr/$1 [R=301,L]"]
    for a, b in REDIRECTS:
        pat = "^" + re.sub(r":\w+", "[^/]+", a.strip("/")).replace(".", "\\.") + "/?$"
        lines.append(f"RewriteRule {pat} {b} [R=301,L]")
    write("/.htaccess", "\n".join(lines) + "\n")


# το σήμα του logo (πρόσωπο και τόξα), χωρίς το κείμενο: content/emblem-128.png
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><image width="128" height="128" href="data:image/png;base64,'
           + __import__("base64").b64encode(open(os.path.join(HERE, "content", "emblem-128.png"), "rb").read()).decode() + '"/></svg>')


def assets():
    """Αντιγράφει μόνο ό,τι άλλαξε: ο φάκελος ζει στο Google Drive και οι μαζικές εγγραφές αργούν."""
    root = os.path.join(SRC, "assets")
    for base, _, files in os.walk(root):
        for name in files:
            if name.startswith("."):
                continue
            src = os.path.join(base, name)
            dest = os.path.join(OUT, "assets", os.path.relpath(src, root))
            if os.path.exists(dest) and os.path.getsize(dest) == os.path.getsize(src) and os.path.getmtime(dest) >= os.path.getmtime(src):
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(src, dest)
    write("/assets/img/favicon.svg", FAVICON)


def main():
    os.makedirs(OUT, exist_ok=True)
    assets()
    build_home()
    for key, hub in HUBS.items():
        build_hub(key, hub)
    for g in GROUPS:
        build_group(g)
    for path, s in SERVICES.items():
        build_service(path, s)
    build_doctor()
    build_video()
    build_posts()
    build_contact()
    build_areas()
    build_privacy()
    build_404()
    seo_files()
    redirect_files()
    print(f"{len(PAGES)} σελίδες στο sitemap, {len(SEARCH)} στο ευρετήριο → site/")


if __name__ == "__main__":
    main()
