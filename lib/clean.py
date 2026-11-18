# -*- coding: utf-8 -*-
"""Καθαρισμός του HTML του παλιού site (WordPress + Enfold) σε απλό, σημασιολογικό HTML.

Κρατάει μόνο επικεφαλίδες, παραγράφους, λίστες, πίνακες, συνδέσμους και εικόνες. Πετάει τα
κουμπιά «Κλείστε ραντεβού», τις φόρμες, τα wrappers και κάθε class/style. Το κείμενο μένει αυτούσιο.
"""
import html
import re
from html.parser import HTMLParser

BLOCK = {"p", "h2", "h3", "h4", "ul", "ol", "li", "blockquote", "table", "thead", "tbody", "tr", "td", "th"}
INLINE = {"a", "strong", "b", "em", "i", "u", "sup", "sub"}
VOID = {"img", "br", "hr", "input", "meta", "link", "source"}
SKIP_CLASS = ("av_promobox", "avia-button-wrap", "avia-buttonrow-wrap", "avia-button", "avia_ajax_form",
              "avia-slideshow", "avia-testimonial", "av-tab-section-tab-title-container", "avia-google-map",
              "special-heading-border", "hr-inner")
SKIP_TAG = {"script", "style", "form", "iframe", "noscript", "svg", "button", "select", "textarea", "label"}
CAPTION_CLASS = "av-image-caption-overlay"
SKIP_IMAGES = ("bio-image", "Logo-fin", "email-bck")


def img_name(src):
    if "/wp-content/uploads/" not in src:
        return None
    p = src.split("/wp-content/uploads/")[1]
    p = re.sub(r"-\d+x\d+(?=\.\w+$)", "", p)
    return p.replace("/", "-")


class Cleaner(HTMLParser):
    def __init__(self, link):
        super().__init__(convert_charrefs=True)
        self.link = link          # συνάρτηση: href → νέο href ή None (αφαίρεση συνδέσμου)
        self.out = []
        self.stack = []           # (tag, emitted, skip, caption)
        self.skip = 0
        self.cap = 0
        self.cap_text = []
        self.pending_cap = ""
        self.open_blocks = []     # ανοιχτά block tags που έχουν γραφτεί
        self.implicit_p = False
        self.images = []

    # ── βοηθητικά ──
    def _close_p(self):
        if self.open_blocks and self.open_blocks[-1] == "p":
            self.out.append("</p>")
            self.open_blocks.pop()
        self.implicit_p = False

    def _in_text_block(self):
        return any(b in ("p", "h2", "h3", "h4", "li", "td", "th", "blockquote") for b in self.open_blocks)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        void = tag in VOID
        if self.skip:
            if not void:
                self.stack.append((tag, False, True, False))
                self.skip += 1
            return
        if tag in SKIP_TAG or any(c in cls for c in SKIP_CLASS):
            if not void:
                self.stack.append((tag, False, True, False))
                self.skip += 1
            return
        if CAPTION_CLASS in cls or self.cap:
            if not void:
                self.stack.append((tag, False, False, True))
                self.cap += 1
            return
        if tag == "img":
            name = img_name(a.get("src") or "")
            cap, self.pending_cap = self.pending_cap, ""
            if name and not any(s in name for s in SKIP_IMAGES):
                self._close_p()
                alt = html.escape((a.get("alt") or a.get("title") or "").strip(), quote=True)
                self.out.append(f'<figure data-img="{name}" data-alt="{alt}" data-cap="{html.escape(cap, quote=True)}"></figure>')
                self.images.append(name)
            return
        if tag == "br":
            if self._in_text_block():
                self.out.append("<br>")
            return
        if void:
            return
        if tag == "h1":
            tag = "h2"
        if tag in ("h5", "h6"):
            tag = "h4"
        if tag in BLOCK:
            if tag in ("p", "h2", "h3", "h4", "ul", "ol", "table", "blockquote"):
                self._close_p()
            self.out.append(f"<{tag}>")
            self.open_blocks.append(tag)
            self.stack.append((tag, True, False, False))
            return
        if tag in INLINE:
            if not self._in_text_block():
                self.out.append("<p>")
                self.open_blocks.append("p")
                self.implicit_p = True
            if tag == "a":
                href = self.link(a.get("href") or "")
                if href is None:
                    self.stack.append((tag, False, False, False))
                    return
                ext = ' rel="noopener"' if href.startswith("http") else ""
                self.out.append(f'<a href="{html.escape(href, quote=True)}"{ext}>')
            else:
                tag_out = {"b": "strong", "i": "em"}.get(tag, tag)
                self.out.append(f"<{tag_out}>")
            self.stack.append((tag, True, False, False))
            return
        # div, section, span κ.λπ.: διαφανή
        if tag in ("div", "section", "article", "main"):
            self._close_p()
        self.stack.append((tag, False, False, False))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "h1":
            tag = "h2"
        if tag in ("h5", "h6"):
            tag = "h4"
        # βρες το αντίστοιχο άνοιγμα
        idx = None
        for i in range(len(self.stack) - 1, -1, -1):
            t = self.stack[i][0]
            if t == tag or (tag == "h2" and t == "h1"):
                idx = i
                break
        if idx is None:
            return
        while len(self.stack) > idx:
            t, emitted, skip, cap = self.stack.pop()
            if skip:
                self.skip -= 1
                continue
            if cap:
                self.cap -= 1
                if not self.cap:
                    self.pending_cap = " ".join("".join(self.cap_text).split())
                    self.cap_text = []
                continue
            if not emitted:
                if t in ("div", "section", "article", "main"):
                    self._close_p()
                continue
            if t in BLOCK:
                # κλείσε ό,τι block έμεινε ανοιχτό μέσα του
                while self.open_blocks and self.open_blocks[-1] != t:
                    self.out.append(f"</{self.open_blocks.pop()}>")
                if self.open_blocks:
                    self.open_blocks.pop()
                    self.out.append(f"</{t}>")
            else:
                self.out.append(f"</{ {'b': 'strong', 'i': 'em'}.get(t, t) }>")

    def handle_data(self, data):
        if self.skip:
            return
        if self.cap:
            self.cap_text.append(data)
            return
        if not data.strip():
            if self._in_text_block():
                self.out.append(" ")
            return
        if not self._in_text_block():
            self._close_p()
            self.out.append("<p>")
            self.open_blocks.append("p")
            self.implicit_p = True
        self.out.append(html.escape(data, quote=False))

    def result(self):
        while self.open_blocks:
            self.out.append(f"</{self.open_blocks.pop()}>")
        return "".join(self.out)


DROP = re.compile(r"^(Κλείστε Τώρα Ραντεβού|Πλαστικός Χειρουργός Νεκταρία Λαμπρινάκη$|Γράφει η πλαστικός|ΠΛΗΡΕΣ ΒΙΟΓΡΑΦΙΚΟ|"
                  r"ΕΠΙΚΟΙΝΩΝΙΑ ΕΔΩ|Η πλαστικός χειρουργός Νεκταρία Λαμπρινάκη αποφοίτησε|Περισσότερα…?$)", re.I)


def text_of(markup):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def clean(raw, link):
    c = Cleaner(link)
    c.feed(raw)
    out = c.result()
    out = re.sub(r"<(strong|em|u|a[^>]*)>\s*</(strong|em|u|a)>", "", out)
    # άδεια ή διαφημιστικά blocks
    def keep(m):
        inner = text_of(m.group(2))
        if not inner or DROP.search(inner):
            return ""
        return m.group(0)
    for _ in range(2):
        out = re.sub(r"<(p|h2|h3|h4|li|blockquote)>(.*?)</\1>", keep, out, flags=re.S)
    out = re.sub(r"<(ul|ol)>\s*</\1>", "", out)
    # επικεφαλίδες: χωρίς έντονα/συνδέσμους μέσα, χωρίς κενά
    out = re.sub(r"<(h[234])>(.*?)</\1>", lambda m: f"<{m.group(1)}>{html.escape(text_of(m.group(2)), quote=False)}</{m.group(1)}>", out, flags=re.S)
    out = re.sub(r"<p>\s*(<br>\s*)+", "<p>", out)
    out = re.sub(r"(\s*<br>)+\s*</p>", "</p>", out)
    out = re.sub(r"[ \t]+", " ", out)
    # «Περιστατικό Ν» κάτω από τις φωτογραφίες πριν/μετά είναι υπο-ενότητα
    out = re.sub(r"<h2>(Περιστατικό[^<]*)</h2>", r"<h3>\1</h3>", out)
    return out.strip(), c.images


def sections(body):
    """Χωρίζει το καθαρό HTML σε (εισαγωγή, [(τίτλος h2, html)])."""
    parts = re.split(r"<h2>(.*?)</h2>", body, flags=re.S)
    intro = parts[0].strip()
    secs = [(text_of(parts[i]), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]
    return intro, secs


def faq_from(secs):
    """Ερωτήσεις/απαντήσεις από την ενότητα «Συχνές Ερωτήσεις» (h3 + παράγραφοι)."""
    out = []
    for title, body in secs:
        if "συχνές ερωτήσεις" not in title.lower():
            continue
        parts = re.split(r"<h3>(.*?)</h3>", body, flags=re.S)
        for i in range(1, len(parts) - 1, 2):
            q, a = text_of(parts[i]), parts[i + 1].strip()
            a = re.sub(r"<figure[^>]*></figure>", "", a)
            if q and text_of(a):
                out.append((q, a))
    return out
