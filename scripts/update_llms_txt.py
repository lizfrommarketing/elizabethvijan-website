#!/usr/bin/env python3
"""Refresh the blog post lists in llms.txt from blog/index.html and blog/*.html.

Usage (from anywhere):
    python3 scripts/update_llms_txt.py           # rewrite llms.txt if needed
    python3 scripts/update_llms_txt.py --check   # exit 1 if llms.txt is out of date

Rules:
- The blog index (blog/index.html) lists every published post as a post card,
  newest first. That order is used for new entries.
- llms.txt has two blog sections: "Blog posts: Scottsdale" and
  "Blog posts: Phoenix, Arizona and general real estate".
- Posts already listed keep their current title, section and relative order.
- New posts are added at the top of the matching section (newest first). A new
  post goes in the Scottsdale section when its card label or file name mentions
  Scottsdale; otherwise it goes in the Phoenix/Arizona section.
- Entries whose blog/*.html file no longer exists are removed.
- Posts marked noindex are skipped.
Running it twice changes nothing the second time (idempotent).
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://elizabethvijan.com"
SCOTTSDALE = "## Blog posts: Scottsdale"
GENERAL = "## Blog posts: Phoenix, Arizona and general real estate"
ENTRY_RE = re.compile(r"^- \[(.*)\]\(" + re.escape(SITE) + r"/blog/([^)\s]+?)\)\s*$")


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def post_title(fname):
    src = read(os.path.join("blog", fname))
    title = html.unescape(re.search(r"<title>(.*?)</title>", src, re.S).group(1)).strip()
    suffix = " | Elizabeth Vijan"
    if title.endswith(suffix):
        title = title[: -len(suffix)].strip()
    return title


def is_noindex(fname):
    src = read(os.path.join("blog", fname))
    m = re.search(r'<meta[^>]*name="robots"[^>]*content="([^"]*)"', src)
    return bool(m and "noindex" in m.group(1).lower())


def card_info():
    """Return [(file, label)] in blog index order, label = eyebrow + meta text."""
    idx = read("blog/index.html")
    out = []
    for block in re.split(r'class="card post-card">', idx)[1:]:
        m = re.search(r'<h3><a href="([^"]+\.html)"', block)
        if not m or m.group(1) in [f for f, _ in out]:
            continue
        label = " ".join(re.findall(r'<(?:span class="eyebrow"|div class="meta")>(.*?)</(?:span|div)>', block))
        out.append((m.group(1), html.unescape(label)))
    return out


def published_posts():
    cards = card_info()
    order = [f for f, _ in cards]
    files = {f for f in os.listdir(os.path.join(ROOT, "blog")) if f.endswith(".html") and f != "index.html"}
    missing = files - set(order)
    if missing:
        sys.exit("blog/index.html is missing post cards for: " + ", ".join(sorted(missing)))
    return [f for f in order if f in files and not is_noindex(f)], dict(cards)


def section_for(fname, label):
    return SCOTTSDALE if "scottsdale" in (label + " " + fname).lower() else GENERAL


def entry(fname, title=None):
    return "- [%s](%s/blog/%s)" % (title or post_title(fname), SITE, fname)


def split_section(lines, heading):
    try:
        start = lines.index(heading)
    except ValueError:
        sys.exit("llms.txt has no section " + heading)
    end = start + 1
    while end < len(lines) and not lines[end].startswith("## "):
        end += 1
    body = lines[start + 1:end]
    trailing = []
    while body and body[-1].strip() == "":
        trailing.insert(0, body.pop())
    return start, end, body, trailing


def rebuild(text):
    posts, labels = published_posts()
    live = set(posts)
    lines = text.split("\n")

    existing = {}   # file -> title
    section_of = {} # file -> heading
    parsed = {}
    for heading in (SCOTTSDALE, GENERAL):
        start, end, body, trailing = split_section(lines, heading)
        kept_lines, others = [], []
        for l in body:
            m = ENTRY_RE.match(l)
            if m:
                f = m.group(2)
                if f in live and f not in existing:
                    existing[f] = m.group(1)
                    section_of[f] = heading
                    kept_lines.append(f)
            elif l.strip():
                others.append(l)
        parsed[heading] = (others, kept_lines)

    new = {SCOTTSDALE: [], GENERAL: []}
    for f in posts:
        if f not in existing:
            new[section_for(f, labels.get(f, ""))].append(f)

    # rebuild from the bottom so earlier indexes stay valid
    for heading in (GENERAL, SCOTTSDALE):
        start, end, body, trailing = split_section(lines, heading)
        others, kept_lines = parsed[heading]
        new_body = others + [entry(f) for f in new[heading]] + [entry(f, existing[f]) for f in kept_lines]
        lines = lines[:start + 1] + new_body + trailing + lines[end:]
    return "\n".join(lines)


def main():
    check = "--check" in sys.argv[1:]
    path = os.path.join(ROOT, "llms.txt")
    old = read("llms.txt")
    new = rebuild(old)
    count = len(published_posts()[0])
    if new == old:
        print("llms.txt is up to date (%d blog posts)." % count)
        return 0
    if check:
        print("llms.txt is out of date.")
        return 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)
    print("llms.txt updated (%d blog posts)." % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
