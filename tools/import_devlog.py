#!/usr/bin/env python3
"""Copies LOCOCHO's devlog notes into the site.

Usage: python3 tools/import_devlog.py <path to LOCOCHO's devlog folder>

Every folder there with a changelog.md (like devlog/0.4.0/changelog.md) becomes
devlog/<version>.md on the site, and its pictures become web-sized .webp files in
img/devlog/<version>/. Needs Pillow (pip install pillow).
"""
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def convert(src, dst, width=1100):
    im = Image.open(src)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, "WEBP", quality=80, method=6)


def main(src_dir):
    count = 0
    for version in sorted(os.listdir(src_dir)):
        folder = os.path.join(src_dir, version)
        notes = os.path.join(folder, "changelog.md")
        if not re.fullmatch(r"\d+(\.\d+)+", version) or not os.path.isfile(notes):
            continue
        with open(notes, encoding="utf-8") as fh:
            md = fh.read()
        out_img = os.path.join(ROOT, "img", "devlog", version)
        os.makedirs(out_img, exist_ok=True)
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith(IMAGE_EXT):
                continue
            webp = os.path.splitext(name)[0] + ".webp"
            convert(os.path.join(folder, name), os.path.join(out_img, webp))
            md = md.replace(f"]({name})", f"](img/devlog/{version}/{webp})")
        with open(os.path.join(ROOT, "devlog", version + ".md"), "w", encoding="utf-8") as fh:
            fh.write(md)
        count += 1
    print(f"Imported {count} devlog posts from {src_dir}.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
