#!/usr/bin/env python3
"""Builds index.html from src/template.html and the devlog posts in devlog/*.md.

Add a post: put its notes in devlog/<version>.md (images in img/devlog/<version>/),
then run:  python3 tools/build.py
The newest version (by number) becomes the "latest" post and sets the version shown on the site.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def md_blocks(md):
    """Turns a small, safe subset of Markdown into a list of HTML blocks."""
    out, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{tag}>")
            items, kind = [], None

    for raw in md.splitlines():
        line = raw.rstrip()
        img = re.fullmatch(r"!\[([^\]]*)\]\(([^)\s]+)\)", line.strip())
        if not line.strip():
            flush()
        elif img:
            flush()
            alt, src = html.escape(img.group(1)), html.escape(img.group(2))
            out.append(f'<figure><img src="{src}" alt="{alt}" loading="lazy"><figcaption>{alt}</figcaption></figure>')
        elif line.startswith("#"):
            flush()
            level = len(line) - len(line.lstrip("#"))
            out.append(("h1", level, line.lstrip("#").strip()))
        elif re.match(r"^\s*[-*] ", line):
            if para:
                flush()
            if kind == "ol":
                flush()
            kind = "ul"
            items.append(re.sub(r"^\s*[-*] ", "", line))
        elif re.match(r"^\s*\d+\. ", line):
            if para:
                flush()
            if kind == "ul":
                flush()
            kind = "ol"
            items.append(re.sub(r"^\s*\d+\. ", "", line))
        elif items and raw.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return out


def vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def render_post(version, md, open_all):
    blocks = md_blocks(md)
    title = version
    if blocks and isinstance(blocks[0], tuple) and blocks[0][1] == 1:
        title = blocks.pop(0)[2]
    title = re.sub(r"^v?\d+(\.\d+)+\s*(Early Access\s*:)?\s*", "", title).strip(" :") or title
    html_blocks = []
    for b in blocks:
        if isinstance(b, tuple):
            html_blocks.append(f"<h3>{inline(b[2])}</h3>")
        else:
            html_blocks.append(b)
    # Intro: everything before the first section heading.
    cut = next((i for i, b in enumerate(html_blocks) if b.startswith("<h3>")), len(html_blocks))
    intro, rest = html_blocks[:cut], html_blocks[cut:]
    pid = "v" + version.replace(".", "-")
    body = "".join(intro)
    if rest:
        body += f'<details{" open" if open_all else ""}><summary>Read the full notes</summary>{"".join(rest)}</details>'
    return pid, title, (
        f'<article class="post" id="{pid}"><span class="ver">v{html.escape(version)}</span>'
        f"<h2>{inline(title)}</h2>{body}</article>"
    )


def main():
    ddir = os.path.join(ROOT, "devlog")
    versions = sorted((f[:-3] for f in os.listdir(ddir) if f.endswith(".md")), key=vkey, reverse=True)
    posts = []
    for v in versions:
        with open(os.path.join(ddir, v + ".md"), encoding="utf-8") as fh:
            posts.append((v, *render_post(v, fh.read(), False)))
    latest_v, latest_id, latest_title, _ = posts[0]

    with open(os.path.join(ddir, latest_v + ".md"), encoding="utf-8") as fh:
        md = fh.read()
    first_img = re.search(r"!\[([^\]]*)\]\(([^)\s]+)\)", md)
    first_para = next((b for b in md_blocks(md) if isinstance(b, str) and b.startswith("<p>")), "")
    img_html = (
        f'<img src="{html.escape(first_img.group(2))}" alt="{html.escape(first_img.group(1))}" loading="lazy">'
        if first_img else ""
    )
    teaser = (
        f'{img_html}<div><span class="tag">Latest update · v{html.escape(latest_v)}</span>'
        f'<h2 style="margin-top:12px">{inline(latest_title)}</h2>{first_para}'
        f'<div class="btns"><a class="btn" href="#{latest_id}">Read the update</a>'
        f'<a class="btn alt" href="#devlog">All updates</a></div></div>'
    )

    with open(os.path.join(ROOT, "src", "template.html"), encoding="utf-8") as fh:
        page = fh.read()
    page = page.replace("__DEVLOG_POSTS__", "\n".join(p[3] for p in posts))
    page = page.replace("__LATEST_TEASER__", teaser)
    page = page.replace("__VERSION__", html.escape(latest_v))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"Built index.html with {len(posts)} devlog posts; latest is v{latest_v}.")


if __name__ == "__main__":
    main()
