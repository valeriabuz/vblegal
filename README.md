# vblegal.ca — Buzaker Law Firm website

The website of Buzaker Law Firm Professional Corporation, moved from Wix to GitHub.
Every time a change is saved to the `main` branch, GitHub rebuilds the site and publishes it with GitHub Pages. This usually takes about a minute.

## Where things are

| What | Where |
|---|---|
| Pages (Home, About, services, FAQs, Contact…) | `src/pages/*.html` |
| Blog posts | `src/posts/*.md` (one Markdown file per post) |
| Header, menu and footer (shared by every page) | `src/templates/base.html` |
| The "Let's talk about your matter" box | `src/templates/_cta.html` |
| Colours, fonts, layout | `static/css/style.css` |
| Photos and logo | `static/img/` (blog photos in `static/img/blog/`) |
| Redirects from old addresses | `REDIRECTS` near the top of `build.py` |

## Common edits (all can be done on github.com)

**Change text on a page:** open the file in `src/pages/`, click the pencil icon, edit the text between the tags, and click *Commit changes*.

**Add a blog post:** in `src/posts/`, click *Add file → Create new file* and name it like `my-new-post.md`. The file name becomes the address (`/post/my-new-post/`). Start the file with:

```
---
title: "Your post title"
date: 2026-12-01
category: Real Estate
image: static/img/blog/your-photo.jpg
image_alt: "Short description of the photo"
excerpt: "One or two sentences shown on the blog page."
---
First paragraph of the post…

## A heading

- A bullet point
```

Categories: Legal Opinions for Israel, Business Law, Real Estate, Wills & Estates, Family Law, Paralegal Services, Notary Public.
Upload the photo to `static/img/blog/` first (*Add file → Upload files*).

## Contact form

The form works straight away by opening the visitor's email app with their message to info@vblegal.ca.
To get submissions sent to you directly instead, create a free form at [formspree.io](https://formspree.io) and replace `YOUR_FORM_ID` in `src/pages/contact.html` with the form's ID.

## Using the vblegal.ca domain

1. In the repository, go to **Settings → Pages** and type `www.vblegal.ca` under *Custom domain*, then tick *Enforce HTTPS* once it's available.
2. At the domain registrar, point the domain to GitHub: a `CNAME` record for `www` → `valeriabuz.github.io`, and `A` records for `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`.

## Building on your own computer (optional)

```
pip install markdown jinja2
python3 build.py
```

The finished site appears in `_site/`.
