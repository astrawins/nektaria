# -*- coding: utf-8 -*-
"""Ετοιμάζει τα πολυμέσα του site από τα πρωτότυπα (macOS: sips, cwebp, ffmpeg).

    python3 tools/media.py

content/img-src/*      → src/assets/img/<όνομα>.webp   (έως 1600px)
content/media-src/*.jpeg → src/assets/img/dr-N-{480,900,1400}.webp + .jpg (πορτρέτα)
content/media-src/*.mov|.mp4 → src/assets/video/<όνομα>.mp4 (720×1280 H.264) + poster
Γράφει content/images.json με τις διαστάσεις, ώστε το build να μη χρειάζεται εργαλεία εικόνας.
Ό,τι υπάρχει ήδη δεν ξαναφτιάχνεται.
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_IMG = os.path.join(ROOT, "content", "img-src")
SRC_MEDIA = os.path.join(ROOT, "content", "media-src")
OUT_IMG = os.path.join(ROOT, "src", "assets", "img")
OUT_VID = os.path.join(ROOT, "src", "assets", "video")
MAX = 1600


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def size(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                         capture_output=True, text=True).stdout
    w = h = 0
    for line in out.splitlines():
        if "pixelWidth" in line:
            w = int(line.split(":")[1])
        if "pixelHeight" in line:
            h = int(line.split(":")[1])
    return w, h


def webp(src, dest, width, q=80):
    if not os.path.exists(dest):
        run("cwebp", "-quiet", "-q", str(q), "-resize", str(width), "0", src, "-o", dest)


def main():
    os.makedirs(OUT_IMG, exist_ok=True)
    os.makedirs(OUT_VID, exist_ok=True)
    manifest = {}

    for name in sorted(os.listdir(SRC_IMG)):
        if name.startswith("."):
            continue
        src = os.path.join(SRC_IMG, name)
        w, h = size(src)
        if not w:
            print("  παράλειψη", name)
            continue
        tw = min(w, MAX)
        th = round(h * tw / w)
        out = os.path.splitext(name)[0] + ".webp"
        try:
            webp(src, os.path.join(OUT_IMG, out), tw)
        except subprocess.CalledProcessError:
            print("  αποτυχία", name)
            continue
        manifest[name] = dict(file=out, w=tw, h=th)

    # πορτρέτα της γιατρού
    for i in range(1, 7):
        src = os.path.join(SRC_MEDIA, f"lamprinaki-{i}.jpeg")
        if not os.path.exists(src):
            continue
        w, h = size(src)
        sizes = []
        for tw in (480, 900, 1400):
            webp(src, os.path.join(OUT_IMG, f"dr-{i}-{tw}.webp"), tw, q=82)
            sizes.append(tw)
        jpg = os.path.join(OUT_IMG, f"dr-{i}.jpg")
        if not os.path.exists(jpg):
            run("sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", "-Z", "1600", src, "--out", jpg)
        manifest[f"dr-{i}"] = dict(file=f"dr-{i}", w=w, h=h, sizes=sizes, jpg=f"dr-{i}.jpg",
                                   jpg_size=list(size(jpg)))

    # βίντεο: κρατάμε όσα υπάρχουν ήδη στο manifest (τα πρωτότυπα .mov δεν είναι στο repo)
    old = os.path.join(ROOT, "content", "images.json")
    videos = json.load(open(old, encoding="utf-8")).get("_videos", {}) if os.path.exists(old) else {}
    for name in sorted(os.listdir(SRC_MEDIA)):
        if not name.endswith((".mov", ".mp4")):
            continue
        base = os.path.splitext(name)[0].replace("video-", "")
        src = os.path.join(SRC_MEDIA, name)
        mp4 = os.path.join(OUT_VID, base + ".mp4")
        poster = os.path.join(OUT_IMG, f"video-{base}.jpg")
        if not os.path.exists(mp4):
            run("ffmpeg", "-y", "-i", src, "-vf", "scale=720:-2", "-c:v", "libx264", "-preset", "slow",
                "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mp4)
        # το εξώφυλλο της μειωτικής είναι πορτρέτο (lamprinaki-6), όχι καρέ: φτιάχνεται με το χέρι και δεν αντικαθίσταται
        if not os.path.exists(poster):
            run("ffmpeg", "-y", "-ss", "5", "-i", src, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "4", poster)
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                             capture_output=True, text=True).stdout.strip()
        videos[base] = dict(file=base + ".mp4", poster=f"video-{base}.jpg", w=720, h=1280,
                            seconds=round(float(dur)), bytes=os.path.getsize(mp4))

    # βουβό απόσπασμα του ιατρείου για το φόντο της ενότητας «Το ιατρείο»
    loop = os.path.join(OUT_VID, "iatreio-loop.mp4")
    src = os.path.join(SRC_MEDIA, "video-iatreio.mov")
    if os.path.exists(src) and not os.path.exists(loop):
        run("ffmpeg", "-y", "-i", src, "-t", "16", "-an", "-vf", "scale=540:-2", "-c:v", "libx264",
            "-preset", "slow", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", loop)

    manifest["_videos"] = videos
    json.dump(manifest, open(os.path.join(ROOT, "content", "images.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(len(manifest) - 1, "εικόνες,", len(videos), "βίντεο")
    for k, v in videos.items():
        print(" ", k, v["seconds"], "s", round(v["bytes"] / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
