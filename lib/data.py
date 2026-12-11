# -*- coding: utf-8 -*-
"""Στοιχεία ιατρείου, δομή υπηρεσιών, βιογραφικό, περιοχές. Ό,τι αλλάζει χωρίς να αγγίξετε templates."""
import math

LAUNCH = "2026-11-18"

SITE = dict(
    domain="https://drlamprinaki.gr",
    name="Νεκταρία Λαμπρινάκη",
    doctor="Δρ. Νεκταρία Γ. Λαμπρινάκη",
    doctor_latin="Nektaria Lamprinaki",
    role="Πλαστικός Χειρουργός",
    phone="210 6727400", phone_href="+302106727400",
    mobile="697 7454393", mobile_href="+306977454393",
    email="info@drlamprinaki.gr",
    address="Δημ. Βασιλείου 11", locality="Νέο Ψυχικό", postcode="154 51", region="Αττική",
    region_iso="GR-I", lat=38.0018852, lng=23.7768378,
    map_url="https://www.google.com/maps/place/Dim.+Vasiliou+11,+Neo+Psichiko+154+51/@38.001885,23.776838,16z",
    map_embed="https://www.google.com/maps?q=38.0018852,23.7768378&z=16&hl=el&output=embed",
    hours_text="Δευτέρα – Παρασκευή, 8:30 – 20:30", hours_short="Δευ – Παρ 8:30 – 20:30",
    opens="08:30", closes="20:30",
    credit=("Astra Marketing", "https://astramarketing.gr"),
)

# ── Δομή υπηρεσιών: ίδια URL με το WordPress ─────────────────────────────────
# (path ομάδας, τίτλος, τίτλος καρτέλας, περιγραφή, [slugs με τη σειρά του μενού])
# glyph: γραμμικό σκίτσο του παλιού site, src/assets/img/g-<όνομα>.webp
GROUPS = [
    dict(path="plastiki-xeirourgiki/prosopo", glyph="prosopo", hub="plastiki-xeirourgiki", tab="Πρόσωπο",
         title="Πλαστική χειρουργική προσώπου",
         intro="Επεμβάσεις για τα βλέφαρα, τη μύτη, το πηγούνι, τα αυτιά και τη χαλάρωση του προσώπου και του λαιμού, "
               "καθώς και αφαίρεση σπίλων. Κάθε σελίδα εξηγεί τη διαδικασία, την προετοιμασία, την ανάρρωση και τις συχνές ερωτήσεις.",
         items=["vlefaroplastiki", "lifting-prosopou-laimou-face-lift", "rinoplastiki-plastiki-mytis",
                "otoplastiki-plastiki-aytion", "geneioplastiki-pogonoplastiki", "autometamosxeusi-lipous",
                "afairesi-elion-spilon"]),
    dict(path="plastiki-xeirourgiki/stithos", glyph="stithos", hub="plastiki-xeirourgiki", tab="Στήθος",
         title="Πλαστική χειρουργική στήθους",
         intro="Αυξητική, ανόρθωση και μείωση στήθους, αποκατάσταση μαστού μετά από μαστεκτομή και αντιμετώπιση της "
               "γυναικομαστίας. Η γιατρός είναι μέλος της Ελληνικής Μαστολογικής Εταιρείας.",
         items=["auxitiki-plastiki-stithous", "anorthosi-stithous", "meiotiki-meiosi-stithous",
                "apokatastasi-mastou-meta-apo-mastektomi", "gynaikomastia"]),
    dict(path="plastiki-xeirourgiki/soma", glyph="soma", hub="plastiki-xeirourgiki", tab="Σώμα",
         title="Πλαστική χειρουργική σώματος",
         intro="Λιποαναρρόφηση, κοιλιοπλαστική, βραχιονοπλαστική, ανόρθωση μηρών και λιπομεταφορά, μαζί με τη "
               "χειρουργική αντιμετώπιση του καρκίνου του δέρματος.",
         items=["lipoanarrofisi", "koilioplastiki", "vraxionoplastiki", "anorthosi-miron",
                "lipometafora-fat-grafting", "dermatikos-karkinos"]),
    dict(path="mi-epemvatikes-texnikes/prosopo", glyph="enesima", hub="mi-epemvatikes-texnikes", tab="Ενέσιμα προσώπου",
         title="Μη επεμβατικές τεχνικές προσώπου",
         intro="Botox – Dysport, υαλουρονικό οξύ και μεσοθεραπεία (ετερόλογη και αυτόλογη PRP): θεραπείες χωρίς νυστέρι "
               "που γίνονται στο ιατρείο.",
         items=["botox-dysport", "yalouroniko-oksy", "mesotherapeia-prosopou-prp"]),
    dict(path="mi-epemvatikes-texnikes/laser", glyph="laser", hub="mi-epemvatikes-texnikes", tab="Laser",
         title="Μη επεμβατικές τεχνικές laser",
         intro="Αποτρίχωση με laser και αφαίρεση τατουάζ, με τον τύπο laser που ταιριάζει σε κάθε περίπτωση.",
         items=["apotrixosi", "afairesi-tatouaz"]),
    dict(path="mi-epemvatikes-texnikes/soma", hub="mi-epemvatikes-texnikes", tab="Δέρμα και σώμα",
         title="Μη επεμβατικές τεχνικές σώματος",
         intro="Αντιμετώπιση ευρυαγγειών σε πρόσωπο και σώμα και θεραπεία για πανάδες και δυσχρωμίες.",
         items=["eyriaggeies", "panades-laser"]),
]

HUBS = {
    "plastiki-xeirourgiki": dict(
        glyph="xeirourgiki", title="Πλαστική χειρουργική", nav="Πλαστική χειρουργική",
        h1="Πλαστική χειρουργική στην Αθήνα: πρόσωπο, στήθος, σώμα",
        intro="Η πλαστική χειρουργική για το πρόσωπο, το στήθος και το σώμα αφορά όσους θέλουν αναδιαμόρφωση, "
              "αναζωογόνηση ή επανόρθωση. Η Δρ. Νεκταρία Λαμπρινάκη, ειδικευμένη πλαστικός χειρουργός από το 2000, "
              "εξετάζει κάθε περίπτωση στο ιατρείο της στο Νέο Ψυχικό και προτείνει την τεχνική που ταιριάζει."),
    "mi-epemvatikes-texnikes": dict(
        glyph="derma", title="Μη επεμβατικές τεχνικές", nav="Χωρίς νυστέρι",
        h1="Μη επεμβατικές τεχνικές: θεραπείες χωρίς νυστέρι",
        intro="Θεραπείες χωρίς νυστέρι για όσους θέλουν να αποφύγουν ή να καθυστερήσουν μια επέμβαση: ενέσιμες "
              "θεραπείες προσώπου, laser και αντιμετώπιση αγγειακών και μελαγχρωματικών βλαβών του δέρματος. "
              "Γίνονται από την ίδια τη γιατρό, στο ιατρείο."),
}

# Σελίδες που περιγράφουν πάθηση και όχι επέμβαση (για το schema)
CONDITIONS = {"dermatikos-karkinos", "gynaikomastia", "eyriaggeies", "panades-laser"}

# Σύντομο όνομα για μενού/κάρτες όπου ο τίτλος του WordPress είναι μακρύς
SHORT = {
    "lifting-prosopou-laimou-face-lift": "Face lift προσώπου – λαιμού",
    "apokatastasi-mastou-meta-apo-mastektomi": "Αποκατάσταση μαστού",
    "mesotherapeia-prosopou-prp": "Μεσοθεραπεία – PRP",
    "eyriaggeies": "Ευρυαγγείες",
    "afairesi-elion-spilon": "Αφαίρεση σπίλων (ελιών)",
    "lipometafora-fat-grafting": "Λιπομεταφορά (fat grafting)",
}

# Παλιά URL → νέα (301). Όσα έδινε ήδη το WordPress + ό,τι καταργείται.
REDIRECTS = [
    ("/viografiko/", "/plastikos-xeirourgos/"),
    ("/arxiki/", "/"),
    ("/plastiki-xeirourgiki/prosopo/anaimakti-vlefaroplastiki/", "/plastiki-xeirourgiki/prosopo/vlefaroplastiki/"),
    ("/plastiki-xeirourgiki/prosopo/anaimakti-geneioplastiki/", "/plastiki-xeirourgiki/prosopo/geneioplastiki-pogonoplastiki/"),
    ("/plastiki-xeirourgiki/soma/anaimakti-lipoanarrofisi/", "/plastiki-xeirourgiki/soma/lipoanarrofisi/"),
    ("/plastiki-xeirourgiki/prosopo/afairesi-elion-spilon-prosopou/", "/plastiki-xeirourgiki/prosopo/afairesi-elion-spilon/"),
    ("/mi-epemvatikes-texnikes/soma/eyriaggeies-somatos/", "/mi-epemvatikes-texnikes/soma/eyriaggeies/"),
    ("/mi-epemvatikes-texnikes/soma/panades-somatos-laser/", "/mi-epemvatikes-texnikes/soma/panades-laser/"),
    ("/mi-epemvatikes-texnikes/soma/nimata-somatos/", "/mi-epemvatikes-texnikes/soma/"),
    ("/category/:slug/", "/iatrika-nea-arthra/"),
    ("/category/:slug/page/:n/", "/iatrika-nea-arthra/"),
    ("/author/:slug/", "/plastikos-xeirourgos/"),
    ("/feed/", "/iatrika-nea-arthra/"),
    ("/comments/feed/", "/iatrika-nea-arthra/"),
    ("/sitemap_index.xml", "/sitemap.xml"),
    ("/page-sitemap.xml", "/sitemap.xml"),
    ("/post-sitemap.xml", "/sitemap.xml"),
    ("/category-sitemap.xml", "/sitemap.xml"),
]

# Άρθρο → σχετική υπηρεσία (για εσωτερικούς συνδέσμους)
POST_SERVICE = {
    "laser": "mi-epemvatikes-texnikes/laser",
    "skin-resurfacing": "mi-epemvatikes-texnikes/laser",
    "fotoananeosi": "mi-epemvatikes-texnikes/soma/panades-laser",
    "laser-apotrichosis": "mi-epemvatikes-texnikes/laser/apotrixosi",
    "therapeia-tileangeiektasia": "mi-epemvatikes-texnikes/soma/eyriaggeies",
    "afairesi-tatouaz": "mi-epemvatikes-texnikes/laser/afairesi-tatouaz",
    "afksisi-maston": "plastiki-xeirourgiki/stithos/auxitiki-plastiki-stithous",
    "meiosi-maston": "plastiki-xeirourgiki/stithos/meiotiki-meiosi-stithous",
    "mastopiksia": "plastiki-xeirourgiki/stithos/anorthosi-stithous",
    "therapeia-me-allantiki-toksini-typou-a-botox-dysport": "mi-epemvatikes-texnikes/prosopo/botox-dysport",
    "apokatastasi-mastou": "plastiki-xeirourgiki/stithos/apokatastasi-mastou-meta-apo-mastektomi",
    "therapeia-me-yalouroniko-oksy": "mi-epemvatikes-texnikes/prosopo/yalouroniko-oksy",
    "therapeia-me-aftologo-lipos": "plastiki-xeirourgiki/prosopo/autometamosxeusi-lipous",
    "afksitiki-cheilon": "mi-epemvatikes-texnikes/prosopo/yalouroniko-oksy",
    "chimiko-peeling": "mi-epemvatikes-texnikes/soma/panades-laser",
}

# ── Βίντεο (content/media-src) ───────────────────────────────────────────────
VIDEOS = [
    dict(id="karkinos-mastou", title="Καρκίνος του μαστού: πρόληψη και έγκαιρη διάγνωση",
         desc="Συνέντευξη στο BEST magazine. Πότε ξεκινά ο προληπτικός έλεγχος, ποια σημάδια δεν αγνοούμε, τι κάνουμε "
              "αν βρούμε μια αλλαγή στο στήθος και πόσο αισιόδοξα είναι σήμερα τα δεδομένα.",
         service="plastiki-xeirourgiki/stithos/apokatastasi-mastou-meta-apo-mastektomi", date="2026-10-31"),
    dict(id="asfaleia-giatrou", title="Ασφάλεια: ποιος είναι ο γιατρός σας;",
         desc="Πριν από κάθε αισθητική ή επεμβατική πράξη, ο ασθενής έχει δικαίωμα να ξέρει ποιος θα την κάνει, "
              "ποια είναι η ειδικότητά του και αν ο χώρος έχει άδεια. Πώς το ελέγχετε εύκολα.",
         service=None, link=("/plastikos-xeirourgos/", "Το βιογραφικό της γιατρού"), date="2026-09-11"),
    dict(id="vlefaroplastiki", title="Βλεφαροπλαστική: «το βλέμμα μου είναι κουρασμένο»",
         desc="«Το βλέμμα μου είναι πάρα πολύ κουρασμένο»: κάτι που η γιατρός ακούει πολύ συχνά. Εξηγεί πώς η "
              "βλεφαροπλαστική το διορθώνει χωρίς να αλλάζει τα χαρακτηριστικά του προσώπου.",
         service="plastiki-xeirourgiki/prosopo/vlefaroplastiki", date="2026-05-26"),
    dict(id="meiotiki-maston", title="Μειωτική μαστών: θέμα ποιότητας ζωής",
         desc="«Η μείωση του στήθους δεν είναι θέμα εμφάνισης, είναι θέμα ποιότητας ζωής». Η γιατρός εξηγεί τι "
              "αλλάζει μετά τη μειωτική πλαστική μαστών.",
         service="plastiki-xeirourgiki/stithos/meiotiki-meiosi-stithous", date="2026-05-26"),
    dict(id="iatreio", title="Το ιατρείο στο Νέο Ψυχικό",
         desc="Μια σύντομη ξενάγηση στο ιατρείο της πλαστικού χειρουργού Νεκταρίας Λαμπρινάκη, Δημ. Βασιλείου 11, Νέο Ψυχικό.",
         service=None, date="2026-05-26"),
]

# ── Βιογραφικό (από τη σελίδα «Πλαστικός Χειρουργός» του παλιού site) ────────
TRAINING = [
    ("1982 – 1989", "Πτυχίο Ιατρικής", "Ιατρική Σχολή Πανεπιστημίου Πατρών, βαθμός «Λίαν Καλώς»."),
    ("1989 – 1990", "Γενική χειρουργική", "Κλινική Γενικής Χειρουργικής, Νοσοκομείο Μεταξά, Πειραιάς."),
    ("1990 – 1992", "Υπηρεσία υπαίθρου", "Αγροτικό Ιατρείο Καρδαμύλης."),
    ("1992 – 1993", "Γενική χειρουργική", "Κλινική Γενικής Χειρουργικής, Γενικό Νοσοκομείο Νοσημάτων Θώρακος «Σωτηρία»."),
    ("1993 – 1994", "Πλαστική χειρουργική", "Ναυτικό Νοσοκομείο Αθηνών."),
    ("1994 – 1995", "Πλαστική χειρουργική", "Κλινική Πλαστικής και Επανορθωτικής Χειρουργικής, Νοσοκομείο Ατυχημάτων ΚΑΤ."),
    ("1995 – 1997", "Πλαστική χειρουργική", "Τμήμα Πλαστικής και Επανορθωτικής Χειρουργικής, UNIVERSITÉ LIBRE DE BRUXELLES (ULB)."),
    ("1998 – 2000", "Πλαστική χειρουργική", "Τμήμα Πλαστικής και Επανορθωτικής Χειρουργικής, 6ο Ογκολογικό Νοσοκομείο ΙΚΑ «Γ. Γεννηματάς»."),
    ("2000", "Τίτλος ειδικότητας", "Ειδικότητα στην Πλαστική Χειρουργική."),
]
MEMBERSHIPS = [
    ("1989", "Ιατρικός Σύλλογος Αθηνών"),
    ("1995", "Ιατρικός Σύλλογος Βρυξελλών"),
    ("1998", "Ελληνική Εταιρεία Πλαστικής και Επανορθωτικής Χειρουργικής"),
    ("2003", "International Confederation for Plastic, Reconstructive and Aesthetic Surgery (IPRAS)"),
    ("2003", "European Board of Plastic, Reconstructive and Aesthetic Surgery (EBOPRAS)"),
    ("2003", "Ελληνική Μαστολογική Εταιρεία"),
    ("2003", "Ελληνική Εταιρεία Μελανώματος"),
]
LANGUAGES = [("Ελληνικά", "μητρική"), ("Γαλλικά", "επίπεδο DALF"), ("Αγγλικά", "επίπεδο Proficiency")]

TESTIMONIALS = [
    ("Δέσποινα Κ.", "Λιποαναρρόφηση",
     "Η κυρία Λαμπρινάκη από το πρώτο ραντεβού ήταν πολύ φιλική και προσιτή. Συζητήσαμε για το πρόβλημά μου "
     "διεξοδικά και με ενημέρωσε για ΟΛΑ. Την εμπιστεύτηκα και τώρα απολαμβάνω τα τέλεια αποτελέσματα της λιποαναρρόφησης!"),
    ("Ελένη Ζ.", "Ρινοπλαστική",
     "10 ημέρες μετά την ρινοπλαστική και είμαι πολύ καλά. Όλα έγιναν όπως έπρεπε. Συστήνω την κυρία Λαμπρινάκη ανεπιφύλακτα."),
]

# ── Περιοχές γύρω από το ιατρείο (τοπικές σελίδες) ───────────────────────────
# slug, ονομαστική, αιτιατική με άρθρο, lat, lng, δήμος
AREAS_RAW = [
    ("neo-psychiko", "Νέο Ψυχικό", "το Νέο Ψυχικό", 38.0040, 23.7810, "Δήμος Φιλοθέης – Ψυχικού"),
    ("psychiko", "Ψυχικό", "το Ψυχικό", 38.0130, 23.7720, "Δήμος Φιλοθέης – Ψυχικού"),
    ("filothei", "Φιλοθέη", "τη Φιλοθέη", 38.0220, 23.7830, "Δήμος Φιλοθέης – Ψυχικού"),
    ("chalandri", "Χαλάνδρι", "το Χαλάνδρι", 38.0210, 23.8000, "Δήμος Χαλανδρίου"),
    ("cholargos", "Χολαργός", "τον Χολαργό", 38.0010, 23.7970, "Δήμος Παπάγου – Χολαργού"),
    ("papagou", "Παπάγου", "του Παπάγου", 37.9880, 23.7930, "Δήμος Παπάγου – Χολαργού"),
    ("ampelokipoi", "Αμπελόκηποι", "τους Αμπελόκηπους", 37.9870, 23.7580, "Δήμος Αθηναίων"),
    ("agia-paraskevi", "Αγία Παρασκευή", "την Αγία Παρασκευή", 38.0120, 23.8200, "Δήμος Αγίας Παρασκευής"),
    ("galatsi", "Γαλάτσι", "το Γαλάτσι", 38.0170, 23.7530, "Δήμος Γαλατσίου"),
    ("kypseli", "Κυψέλη", "την Κυψέλη", 38.0000, 23.7430, "Δήμος Αθηναίων"),
    ("gkyzi", "Γκύζη", "του Γκύζη", 37.9920, 23.7480, "Δήμος Αθηναίων"),
    ("kolonaki", "Κολωνάκι", "το Κολωνάκι", 37.9790, 23.7430, "Δήμος Αθηναίων"),
    ("ilisia", "Ιλίσια", "τα Ιλίσια", 37.9775, 23.7560, "Δήμος Αθηναίων"),
    ("zografou", "Ζωγράφου", "του Ζωγράφου", 37.9770, 23.7700, "Δήμος Ζωγράφου"),
    ("nea-ionia", "Νέα Ιωνία", "τη Νέα Ιωνία", 38.0370, 23.7580, "Δήμος Νέας Ιωνίας"),
    ("marousi", "Μαρούσι", "το Μαρούσι", 38.0500, 23.8080, "Δήμος Αμαρουσίου"),
    ("vrilissia", "Βριλήσσια", "τα Βριλήσσια", 38.0340, 23.8300, "Δήμος Βριλησσίων"),
    ("kifisia", "Κηφισιά", "την Κηφισιά", 38.0740, 23.8110, "Δήμος Κηφισιάς"),
]
COMPASS = ["βόρεια", "βορειοανατολικά", "ανατολικά", "νοτιοανατολικά", "νότια", "νοτιοδυτικά", "δυτικά", "βορειοδυτικά"]


def _km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def _bearing(frm, to):
    la1, lo1, la2, lo2 = map(math.radians, (*frm, *to))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return COMPASS[round(((math.degrees(math.atan2(y, x)) + 360) % 360) / 45) % 8]


def _areas():
    clinic = (SITE["lat"], SITE["lng"])
    out = []
    for slug, name, acc, lat, lng, mun in AREAS_RAW:
        d = _km((lat, lng), clinic)
        out.append(dict(slug=slug, path=f"plastikos-xeirourgos-{slug}", name=name, acc=acc, lat=lat, lng=lng,
                        municipality=mun, km=d, home=slug == "neo-psychiko",
                        direction=_bearing(clinic, (lat, lng)),
                        km_text="λιγότερο από 1 χλμ" if d < 1 else f"περίπου {round(d * 2) / 2:g} χλμ".replace(".", ",")))
    for a in out:
        a["near"] = sorted((b for b in out if b is not a),
                           key=lambda b: _km((a["lat"], a["lng"]), (b["lat"], b["lng"])))[:5]
    return sorted(out, key=lambda a: a["km"])


AREAS = _areas()


def se(acc):
    """«το Χαλάνδρι» → «στο Χαλάνδρι», «του Παπάγου» → «στου Παπάγου»."""
    return "σ" + acc
