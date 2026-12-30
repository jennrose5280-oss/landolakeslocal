#!/usr/bin/env python3
"""Rebuild site indexes from Published/data/posts.json.

Generates:
  - Published/news/index.html   (all articles, newest first, grouped filters)
  - the "Latest" block on Published/index.html (between LATEST markers)
  - Published/sitemap.xml        (every index.html page under Published/)

Run from the repo root:  python3 scripts/build_site_indexes.py
No dependencies beyond the Python standard library.
"""
import html
import json
import os
import subprocess
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "Published")
SITE = "https://landolakeslocal.com"
BROKER = "Jennifer Rose, Realtor&reg; &middot; Real Broker, LLC &middot; Licensed in FL &amp; CO"
# Folder names whose public URL is lowercase (Netlify serves these at the lowercase path; site links use it).
URL_ALIASES = {"Schools": "schools", "Connerton": "connerton"}
# Pages that should not be in the sitemap.
SITEMAP_EXCLUDE = set()

e = html.escape


def load():
    with open(os.path.join(PUB, "data", "posts.json"), encoding="utf-8") as f:
        data = json.load(f)
    posts = sorted(data["posts"], key=lambda p: (p["date"], p["url"]), reverse=True)
    for p in posts:
        if p["section"] not in data["sections"]:
            sys.exit(f"Unknown section {p['section']!r} for {p['url']}")
        date.fromisoformat(p["date"])
    return data["sections"], posts


def nice_date(iso):
    d = date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def card(p, sections):
    s = sections[p["section"]]
    return (
        f'<a class="post-card" href="{e(p["url"])}" data-section="{e(p["section"])}">'
        f'<span class="post-kicker">{e(s["label"])} &middot; {e(nice_date(p["date"]))}</span>'
        f'<span class="post-title">{e(p["title"])}</span>'
        f'<span class="post-sum">{e(p["summary"])}</span></a>'
    )


def build_news(sections, posts):
    used = [k for k in sections if any(p["section"] == k for p in posts)]
    filters = ['<button type="button" class="chip on" data-f="all">All</button>'] + [
        f'<button type="button" class="chip" data-f="{e(k)}">{e(sections[k]["label"])}</button>' for k in used
    ]
    items = "\n      ".join(f"<li>{card(p, sections)}</li>" for p in posts)
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Land O' Lakes Local News & Guides",
        "url": f"{SITE}/news/",
        "description": "Local news, development updates, events and guides for Land O' Lakes, Lutz, Odessa and Pasco County, FL.",
        "isPartOf": {"@type": "WebSite", "name": "Land O' Lakes Local", "url": f"{SITE}/"},
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE + p["url"], "name": p["title"]}
                for i, p in enumerate(posts)
            ],
        },
    }
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>News &amp; Guides | Land O' Lakes Local</title>
<meta name="description" content="Local news for Land O' Lakes, FL: weekly Pasco County development updates, things to do, new businesses, neighborhood guides and seasonal guides, from your Land O' Lakes neighbor.">
<link rel="canonical" href="{SITE}/news/">
<meta property="og:type" content="website">
<meta property="og:title" content="News &amp; Guides | Land O' Lakes Local">
<meta property="og:description" content="What's happening and what's being built around Land O' Lakes, in plain English.">
<meta property="og:url" content="{SITE}/news/">
<meta property="og:site_name" content="Land O' Lakes Local">
<meta property="og:image" content="{SITE}/photos/field-sunset.jpg">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400;1,700&family=DM+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
<style>
  :root {{ --navy:#23354e; --pink:#f2b6c1; --teal:#3fa7a0; --teal-dark:#2a7a75; --black:#111; --off-black:#1e1e1e; --white:#fff; --paper:#f7f8fa; --gray-200:#e4e4e4; --gray-600:#555; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:'DM Sans',sans-serif; background:var(--paper); color:var(--black); line-height:1.6; }}
  nav {{ background:var(--black); padding:0 clamp(16px,5vw,72px); display:flex; align-items:center; justify-content:space-between; height:60px; position:sticky; top:0; z-index:10; }}
  .nav-logo {{ font-family:'Playfair Display',serif; font-size:17px; font-weight:600; color:var(--white); text-decoration:none; }}
  .nav-logo span {{ color:var(--pink); }}
  .nav-links {{ display:flex; gap:26px; align-items:center; list-style:none; }}
  .nav-links a {{ font-size:13px; font-weight:500; color:rgba(255,255,255,.55); text-decoration:none; }}
  .nav-links a:hover, .nav-links a.active {{ color:var(--white); }}
  .nav-cta {{ background:var(--pink)!important; color:var(--black)!important; padding:7px 16px; border-radius:99px; font-size:12px!important; font-weight:700!important; white-space:nowrap; }}
  .wrap {{ max-width:900px; margin:0 auto; padding:0 clamp(16px,5vw,40px); }}
  .hero {{ background:var(--navy); color:var(--white); padding:clamp(40px,6vw,64px) 0 clamp(30px,5vw,44px); border-bottom:6px solid var(--teal); }}
  .eyebrow {{ font-size:12px; font-weight:700; letter-spacing:.2em; text-transform:uppercase; color:var(--pink); }}
  .hero h1 {{ font-family:'Playfair Display',serif; font-size:clamp(32px,6vw,52px); line-height:1.1; margin-top:8px; }}
  .hero p {{ margin-top:12px; color:rgba(255,255,255,.85); font-size:17px; max-width:620px; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:8px; margin:26px 0 18px; }}
  .chip {{ font:inherit; font-size:13px; font-weight:600; border:1px solid var(--gray-200); background:var(--white); color:var(--black); border-radius:99px; padding:6px 14px; cursor:pointer; }}
  .chip.on {{ background:var(--black); color:var(--white); border-color:var(--black); }}
  .posts {{ list-style:none; display:grid; gap:12px; padding-bottom:20px; }}
  .post-card {{ display:block; background:var(--white); border:1px solid var(--gray-200); border-left:6px solid var(--pink); border-radius:12px; padding:16px 18px; text-decoration:none; color:inherit; }}
  .post-card:hover {{ border-left-color:var(--teal); }}
  .post-kicker {{ display:block; font-size:12px; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--teal-dark); }}
  .post-title {{ display:block; font-family:'Playfair Display',serif; font-size:21px; font-weight:700; line-height:1.25; margin-top:4px; }}
  .post-sum {{ display:block; font-size:14px; color:var(--gray-600); margin-top:4px; }}
  .note {{ margin:18px 0 8px; font-size:13px; color:var(--gray-600); background:var(--white); border-radius:12px; padding:14px 16px; border:1px dashed #c9ced6; }}
  .contact {{ margin:14px 0 40px; font-size:14px; }}
  .contact .broker-line {{ font-size:13px; color:var(--gray-600); margin-top:4px; }}
  footer {{ background:var(--off-black); padding:36px clamp(16px,5vw,72px); }}
  .footer-inner {{ max-width:1040px; margin:0 auto; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px; }}
  .footer-brand {{ font-family:'Playfair Display',serif; font-size:17px; color:var(--white); }}
  .footer-brand span {{ color:var(--pink); }}
  .footer-links {{ display:flex; gap:22px; list-style:none; flex-wrap:wrap; }}
  .footer-links a {{ font-size:12px; color:rgba(255,255,255,.45); text-decoration:none; }}
  .footer-links a:hover {{ color:var(--white); }}
  @media (max-width:760px) {{ .nav-links li:not(:first-child):not(:last-child) {{ display:none; }} .nav-links {{ gap:14px; }} .nav-logo {{ font-size:15px; }} }}
</style>
</head>
<body>
<nav>
  <a href="/" class="nav-logo">Land O' <span>Lakes</span> Local</a>
  <ul class="nav-links">
    <li><a href="/news/" class="active">News</a></li>
    <li><a href="/pasco-growth/">Pasco Growth</a></li>
    <li><a href="/directory/">Directory</a></li>
    <li><a href="/guides/">Guides</a></li>
    <li><a href="https://jennrosehomes.com" target="_blank" rel="noopener" class="nav-cta">Jennifer Rose, Realtor</a></li>
  </ul>
</nav>
<header class="hero">
  <div class="wrap">
    <div class="eyebrow">Land O' Lakes Local</div>
    <h1>News &amp; Guides</h1>
    <p>What's happening and what's being built around Land O' Lakes, Lutz and Odessa, in plain English. New posts every week from your Land O' Lakes neighbor.</p>
  </div>
</header>
<main class="wrap">
  <div class="chips" role="group" aria-label="Filter by topic">
    {"".join(filters)}
  </div>
  <ul class="posts" id="posts">
      {items}
  </ul>
  <p class="note">Posts are based on public records, organizer announcements and local news, linked in each article. Details change, so check the source before you rely on anything. This is not official county information.</p>
  <div class="contact">
    <p>Have a tip or an event we should know about? <a href="mailto:jenn@jennrosehomes.com?subject=Land%20O%27%20Lakes%20Local%20tip">Email me</a>.</p>
    <p class="broker-line">{BROKER}</p>
  </div>
</main>
<footer>
  <div class="footer-inner">
    <div class="footer-brand">Land O' <span>Lakes</span> Local</div>
    <ul class="footer-links">
      <li><a href="/">Home</a></li>
      <li><a href="/news/">News</a></li>
      <li><a href="/pasco-growth/">Pasco Growth</a></li>
      <li><a href="/directory/">Business Directory</a></li>
      <li><a href="/guides/">Guides</a></li>
      <li><a href="/schools/">Schools</a></li>
    </ul>
  </div>
  <div style="margin-top:22px;text-align:center;font-size:.72rem;color:rgba(255,255,255,.42);line-height:1.5;">{BROKER}</div>
</footer>
<script>
(function () {{
  var chips = document.querySelectorAll('.chip'), cards = document.querySelectorAll('#posts li');
  function apply(f) {{
    chips.forEach(function (c) {{ c.classList.toggle('on', c.getAttribute('data-f') === f); }});
    cards.forEach(function (li) {{ li.hidden = f !== 'all' && li.firstChild.getAttribute('data-section') !== f; }});
  }}
  chips.forEach(function (c) {{ c.addEventListener('click', function () {{ apply(c.getAttribute('data-f')); }}); }});
  var h = location.hash.slice(1);
  if (h && document.querySelector('.chip[data-f="' + h + '"]')) apply(h);
}})();
</script>
</body>
</html>
"""
    os.makedirs(os.path.join(PUB, "news"), exist_ok=True)
    with open(os.path.join(PUB, "news", "index.html"), "w", encoding="utf-8") as f:
        f.write(page)


def build_home_latest(sections, posts):
    path = os.path.join(PUB, "index.html")
    with open(path, encoding="utf-8") as f:
        s = f.read()
    start, end = "<!-- LATEST:START -->", "<!-- LATEST:END -->"
    if start not in s or end not in s:
        sys.exit("Homepage is missing the LATEST markers")
    block = "\n".join(card(p, sections) for p in posts[:3])
    s = s[: s.index(start) + len(start)] + "\n" + block + "\n" + s[s.index(end):]
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def lastmod(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        out = ""
    return out or date.today().isoformat()


def build_sitemap():
    urls = []
    for dirpath, _, files in os.walk(PUB):
        if "index.html" not in files or "/netlify" in dirpath.replace(os.sep, "/"):
            continue
        rel = os.path.relpath(dirpath, PUB).replace(os.sep, "/")
        parts = [] if rel == "." else [URL_ALIASES.get(x, x) for x in rel.split("/")]
        url = "/" + ("/".join(parts) + "/" if parts else "")
        if url in SITEMAP_EXCLUDE:
            continue
        urls.append((url, lastmod(os.path.join(dirpath, "index.html"))))
    urls.sort(key=lambda u: (u[0] != "/", u[0]))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in urls:
        lines.append(f"  <url><loc>{SITE}{u}</loc><lastmod>{lm}</lastmod></url>")
    lines.append("</urlset>")
    with open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return len(urls)


if __name__ == "__main__":
    sections, posts = load()
    build_news(sections, posts)
    build_home_latest(sections, posts)
    n = build_sitemap()
    print(f"news: {len(posts)} posts; homepage latest: {min(3, len(posts))}; sitemap: {n} urls")
