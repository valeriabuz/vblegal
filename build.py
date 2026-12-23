#!/usr/bin/env python3
"""Builds the Buzaker Law Firm website into the _site/ folder.

    pip install markdown jinja2
    python3 build.py

Pages live in src/pages/ (HTML with a small header block), blog posts in
src/posts/ (Markdown). Shared header and footer are in src/templates/base.html.
"""
import datetime as dt
import os
import html
import re
import shutil
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "_site"

SITE = {
    "url": "https://www.vblegal.ca",
    "description": "Buzaker Law Firm Professional Corporation — business law, real estate, wills & estates, family agreements, notary public and Canadian legal opinions for Israeli courts. Toronto & GTA, by appointment. English, Hebrew, Russian and Persian.",
    "year": dt.date.today().year,
    "services": [
        {"slug": "business-law", "name": "Business Law"},
        {"slug": "real-estate-law", "name": "Real Estate Law"},
        {"slug": "wills-estates", "name": "Wills & Estates"},
        {"slug": "family-law", "name": "Family Law"},
        {"slug": "legal-opinions-for-israel", "name": "Legal Opinions for Israel"},
        {"slug": "paralegal-services", "name": "Paralegal Services"},
        {"slug": "notary-public", "name": "Notary Public"},
    ],
}

# Old page addresses -> new pages (GitHub Pages has no server redirects,
# so each old address gets a small page that forwards the visitor).
REDIRECTS = {
    "/fa-qs/": "/faqs/",
    "/faq/": "/faqs/",
    "/about-us/": "/about/",
    "/valeriabuzaker/": "/about/",
    "/matthewfoghi/": "/matthew-foghi-profile/",
    "/nataliagoldberg/": "/eduard-gukov-profile/",
    "/practices/": "/#practice-areas",
    "/services-7/": "/#practice-areas",
    "/wills-and-estate-law/": "/wills-estates/",
    "/small-claims-law/": "/paralegal-services/",
    "/landlord-and-tenant-disputes/": "/paralegal-services/",
    "/highway-traffic-violations/": "/paralegal-services/",
    "/immigration-law/": "/",
    "/terms-and-conditions/": "/terms-of-use/",
    "/ourassociations/": "/about/",
    "/podcast/": "/blog/",

    # Old service pages
    "/agreements/": "/business-law/",
    "/applicable-licensing/": "/business-law/",
    "/business-structures/": "/business-law/",
    "/buying-and-selling-shares/": "/business-law/",
    "/corporation/": "/business-law/",
    "/due-diligence/": "/business-law/",
    "/mergers-and-acquisitions/": "/business-law/",
    "/partnership/": "/business-law/",
    "/pros-and-cons-of-buying-selling-assets/": "/business-law/",
    "/pros-and-cons-of-buying-selling-shares/": "/business-law/",
    "/sole-proprietorship/": "/business-law/",
    "/service-page/business-law/": "/business-law/",
    "/borrower/": "/real-estate-law/",
    "/commercial-real-estate-home/": "/real-estate-law/",
    "/financial-institution/": "/real-estate-law/",
    "/lease-cre/": "/real-estate-law/",
    "/lender/": "/real-estate-law/",
    "/mortgage/": "/real-estate-law/",
    "/private-lending/": "/real-estate-law/",
    "/purchase-cre/": "/real-estate-law/",
    "/refinance/": "/real-estate-law/",
    "/residential-real-estate/": "/real-estate-law/",
    "/residiential-real-estate-page/": "/real-estate-law/",
    "/secondary-lenders/": "/real-estate-law/",
    "/selling/": "/real-estate-law/",
    "/selling-a-property/": "/real-estate-law/",
    "/selling-cre/": "/real-estate-law/",
    "/general-8/": "/paralegal-services/",
    "/service-page/notary-services/": "/notary-public/",
    "/service-page/wills-estate/": "/wills-estates/",
    "/book-online/": "/contact/",
    "/service-page/initial-consultation/": "/contact/",
    # Immigration pages have no equivalent, so they go to the home page
    "/canadian-citizenship/": "/",
    "/intra-company-transfers/": "/",
    "/service-page/immigration-law/": "/",
    "/spousal-common-law-partner/": "/",
    "/work-permit-in-canada/": "/",
    "/immigration-law-faq/": "/",
    # Old FAQ pages
    "/business-law-faq/": "/faqs/",
    "/landlord-and-tenant-faq/": "/faqs/",
    "/real-estate-faq/": "/faqs/",
    "/small-claims-faq/": "/faqs/",
    "/wills-and-estate-faq/": "/faqs/",
    # Old team pages
    "/elinor-weig/": "/our-team/",
    "/lyubashefkin/": "/our-team/",
    "/olhabykova/": "/our-team/",
    "/yevgenitsinguaz/": "/our-team/",
    # Old blog categories, and posts that were renamed or not carried over
    "/news/": "/blog/",
    "/blog/categories/immigration-law/": "/blog/",
    "/blog/categories/landlord-tenant-disputes/": "/blog/categories/paralegal-services/",
    "/blog/categories/real-estate-law/": "/blog/categories/real-estate/",
    "/blog/categories/small-claims-disputes/": "/blog/categories/paralegal-services/",
    "/post/clauses-for-commercial-lease-agreement/": "/post/avoid-pitfalls-on-your-commercial-lease-agreement-with-these-clauses/",
    "/post/dying-without-a-will/": "/post/die-without-a-will-ontario/",
    "/post/garden-suites-are-coming-to-toronto-backyards-near-you-1/": "/post/garden-suites-are-coming-to-toronto-backyards-near-you/",
    "/post/living-in-harmony-a-condo-guide/": "/post/new-to-the-condo-way-of-life-watch-out-for-these-common-rules/",
    "/post/significant-control-a-business-blog/": "/post/importance-of-minute-book/",
    "/post/does-a-small-business-need-a-website/": "/blog/categories/business-law/",
    "/post/new-marketing-strategies-for-your-insurance-company-have-arrived/": "/blog/categories/business-law/",
    "/post/tarion-strike/": "/blog/categories/real-estate/",
    "/post/toronto-s-new-vacant-home-tax-a-game-changer-in-solving-the-housing-crisis/": "/blog/categories/real-estate/",
    "/post/can-non-canadian-residents-buy-residential-property/": "/blog/categories/real-estate/",
    "/post/canada-continues-to-top-global-passport-rankings/": "/blog/",
    "/post/finding-your-place-in-the-canadian-job-market/": "/blog/",
    "/post/navigating-canadian-immigration/": "/blog/",
    "/post/new-year-new-horizons-discover-your-next-chapter-in-canada-with-buzaker-law-firm/": "/blog/",
    "/post/sponsorship-of-loved-ones/": "/blog/",
    "/post/the-international-experience-in-canada-iec/": "/blog/",
    "/post/work-permit-lmia/": "/blog/",
    "/post/your-guide-to-canadian-citizenship/": "/blog/",
}

# Blog categories, in the order shown on the blog page.
CATEGORIES = [
    "Legal Opinions for Israel", "Business Law", "Real Estate", "Wills & Estates",
    "Family Law", "Paralegal Services", "Notary Public",
]


def slugify(s):
    s = s.lower().replace("&", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def split_front_matter(text):
    """Reads a simple `key: value` block between --- lines."""
    meta = {}
    if text.startswith("---"):
        _, head, body = text.split("---", 2)
        for line in head.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        return meta, body.lstrip("\n")
    return meta, text


def rel_root(url):
    depth = url.strip("/").count("/") + 1 if url.strip("/") else 0
    return "../" * depth


def write(url, html_text):
    path = OUT / url.strip("/") / "index.html" if url != "/404.html" else OUT / "404.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html_text, encoding="utf-8")


def load_posts():
    posts = []
    for f in sorted((SRC / "posts").glob("*.md")):
        meta, body = split_front_matter(f.read_text(encoding="utf-8"))
        slug = f.stem
        meta["slug"] = slug
        meta["url"] = f"/post/{slug}/"
        meta["date_obj"] = dt.date.fromisoformat(meta["date"])
        meta["date_label"] = meta["date_obj"].strftime("%b %-d, %Y")
        meta["category_slug"] = slugify(meta.get("category", ""))
        meta["html"] = markdown.markdown(body, extensions=["tables", "sane_lists"])
        words = len(re.sub(r"<[^>]+>", " ", meta["html"]).split())
        meta["read_time"] = max(1, round(words / 220))
        posts.append(meta)
    posts.sort(key=lambda p: (-p["date_obj"].toordinal(), int(p.get("order", 99))))
    return posts


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT / "static")
    for extra in ["CNAME", "robots.txt"]:
        if (ROOT / extra).exists():
            shutil.copy(ROOT / extra, OUT / extra)
    (OUT / ".nojekyll").write_text("")

    env = Environment(loader=FileSystemLoader([str(SRC / "templates"), str(SRC / "pages")]),
                      autoescape=False, trim_blocks=True, lstrip_blocks=True)
    base = env.get_template("base.html")
    posts = load_posts()
    cats = [{"name": c, "slug": slugify(c), "count": sum(1 for p in posts if p.get("category") == c)}
            for c in CATEGORIES]
    urls = []

    def render(url, ctx, content):
        ctx = dict(ctx)
        ctx.update(site=SITE, url=url, root=os.environ.get("BASE_PATH", "/") if url == "/404.html" else rel_root(url))
        body = env.from_string(content).render(**ctx, posts=posts, categories=cats)
        write(url, base.render(**ctx, content=body))
        if url != "/404.html":
            urls.append(url)

    # Pages
    for f in sorted((SRC / "pages").glob("*.html")):
        if f.name.startswith("_"):
            continue
        meta, body = split_front_matter(f.read_text(encoding="utf-8"))
        url = meta.get("url") or ("/" if f.stem == "index" else f"/{f.stem}/")
        render(url, meta, body)

    # Blog list + category pages
    blog_tpl = (SRC / "templates" / "blog_list.html").read_text(encoding="utf-8")
    render("/blog/", {"title": "Blog", "section": "blog", "heading": "Legal Insights",
                      "list": posts, "current": None,
                      "description": "Articles on Ontario business, real estate, estates and family law, and Canadian legal opinions for Israeli courts."}, blog_tpl)
    for c in cats:
        if not c["count"]:
            continue
        render(f"/blog/categories/{c['slug']}/",
               {"title": f"{c['name']} — Blog", "section": "blog", "heading": c["name"],
                "list": [p for p in posts if p.get("category") == c["name"]], "current": c["slug"]},
               blog_tpl)

    # Posts
    post_tpl = (SRC / "templates" / "post.html").read_text(encoding="utf-8")
    for i, p in enumerate(posts):
        related = [q for q in posts if q.get("category") == p.get("category") and q is not p][:3]
        render(p["url"], {"title": p["title"], "section": "blog", "post": p, "related": related,
                          "description": p.get("excerpt", ""), "image": (SITE["url"] + "/" + p["image"]) if p.get("image") else None}, post_tpl)

    # Redirects from addresses used on the old vblegal.ca site and in the Wix draft
    for old, new in REDIRECTS.items():
        target = rel_root(old) + new.lstrip("/")
        write(old, f'<!DOCTYPE html><meta charset="utf-8"><title>Redirecting…</title>'
                   f'<link rel="canonical" href="{SITE["url"]}{new}">'
                   f'<meta http-equiv="refresh" content="0; url={target}">'
                   f'<p><a href="{target}">This page has moved.</a></p>')

    # Sitemap
    today = dt.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{html.escape(SITE['url'] + u)}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    print(f"Built {len(urls)} pages and {len(posts)} posts into {OUT}/")


if __name__ == "__main__":
    main()
