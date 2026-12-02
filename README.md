# drlamprinaki.gr

Αναδόμηση του [drlamprinaki.gr](https://drlamprinaki.gr) (WordPress/Enfold) σε στατικό site, με την ίδια
αρχιτεκτονική του kmyrillas.gr. Στατικό HTML/CSS/JS, χωρίς frameworks. Το build θέλει μόνο Python 3.

```
build.py              ← τρέξτε αυτό
lib/data.py           στοιχεία ιατρείου, δομή υπηρεσιών, βιογραφικό, μαρτυρίες, περιοχές, βίντεο, redirects
lib/clean.py          καθαρισμός του HTML του WordPress σε απλό σημασιολογικό HTML
content/legacy.json   το κείμενο κάθε σελίδας, όπως τραβήχτηκε από το ζωντανό site (18/11/2026)
content/img-src/      93 πρωτότυπες εικόνες του παλιού site
content/media-src/    6 φωτογραφίες και 3 βίντεο της γιατρού (από το Drive της)
content/images.json   διαστάσεις εικόνων/βίντεο (το γράφει το tools/media.py)
src/assets/           css, js, έτοιμες εικόνες webp, βίντεο mp4
tools/fetch.py        ξανατραβάει περιεχόμενο και εικόνες από το WordPress
tools/media.py        webp, πορτρέτα σε 3 μεγέθη, βίντεο H.264 720p, posters (macOS: sips, cwebp, ffmpeg)
tools/glyphs.sh       τα γραμμικά σκίτσα του παλιού site → src/assets/img/g-*.webp (διαφανή, για μάσκα CSS· ffmpeg, cwebp)
tools/check.py        έλεγχος: σύνδεσμοι, JSON-LD, τίτλοι, περιγραφές, h1, alt
site/                 ← ΤΟ ΠΑΡΑΔΟΤΕΟ
```

```bash
python3 build.py && python3 tools/check.py
cd site && python3 -m http.server 8890
```

## Τι περιέχει

| Τι | Πόσα | Πού |
|---|---|---|
| Υπηρεσίες | 26, σε 6 ομάδες | ίδια URL με το WordPress (`/plastiki-xeirourgiki/…`, `/mi-epemvatikes-texnikes/…`) |
| Άρθρα | 15 | `/<slug>/`, `/iatrika-nea-arthra/` |
| Τοπικές σελίδες | 18 + `/perioxes/` | `/plastikos-xeirourgos-<περιοχή>/` |
| Βιογραφικό, βίντεο, επικοινωνία, απόρρητο | | `/plastikos-xeirourgos/`, `/video/`, `/epikinonia/`, `/politiki-aporritou/` |

## SEO και GEO

- Ίδια URL, τίτλοι και περιγραφές του Yoast (χωρίς το «Τηλ. Ραντεβού»), canonical, 301 για κάθε παλιό URL
  (`vercel.json` και `site/.htaccess`), www → apex, noindex στο `*.vercel.app`.
- JSON-LD: `Physician`+`MedicalClinic`, `Person` (σπουδές, τίτλοι, εταιρείες), `MedicalWebPage` με
  `MedicalProcedure`/`MedicalCondition`, `FAQPage` (44 σελίδες, 202 ερωτήσεις), `BreadcrumbList`, `VideoObject`,
  `ProfilePage`, `ContactPage`, `Blog`, `CollectionPage`.
- Κάθε υπηρεσία: «Με λίγα λόγια», ιατρικός έλεγχος με όνομα και ημερομηνία, περιεχόμενα, FAQ, σχετικές σελίδες.
- `sitemap.xml` με εικόνες και βίντεο, `robots.txt` που καλωσορίζει ρητά τα bots των μηχανών απαντήσεων,
  `llms.txt` και `llms-full.txt` (όλο το κείμενο σε απλή μορφή).
- Οι τοπικές σελίδες διαφέρουν μεταξύ τους: απόσταση, κατεύθυνση, δήμος, γειτονικές περιοχές, διαδρομή,
  διαφορετικές επεμβάσεις και ερωτήσεις ανά σελίδα.

## Πριν τη δημοσίευση

1. Επιβεβαιώστε τηλέφωνα, ώρες, διεύθυνση στο `lib/data.py` → `SITE`.
2. Η σελίδα «Νήματα Σώματος» του παλιού site ήταν άδεια: κάνει 301 στην κατηγορία.
3. Δεν μεταφέρθηκαν οι φράσεις «100% ασφάλεια / Μηδενικές επιπλοκές» της παλιάς αρχικής.
4. Δεν υπάρχει Analytics/Pixel (το παλιό είχε GA4 `G-3731EMVFSQ` και Meta Pixel): θέλουν banner συγκατάθεσης.
5. Μετά το ανέβασμα: έλεγχος 301, νέα υποβολή sitemap στο Search Console.
