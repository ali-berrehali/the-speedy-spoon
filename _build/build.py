#!/usr/bin/env python3
"""Static site generator for The Speedy Spoon.

No dependencies beyond the Python 3 standard library. GitHub Pages ignores this
folder (Jekyll skips names starting with "_"), so the site deploys exactly as the
generated .html files committed at the repo root.

    python3 _build/build.py

To add a recipe: add an entry to _build/recipes-data.json (newest first) and an
image in assets/ (+ run the image step below), then rebuild.
"""
import html
import json
import os
import re
from urllib.parse import quote
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "_build")
SITE = "https://ali-berrehali.github.io/the-speedy-spoon/"  # canonical base (custom domain comes later)
PINTEREST = "https://www.pinterest.com/the_speedy_spoon/"
SITE_NAME = "The Speedy Spoon"
TAGLINE = "Quick &amp; healthy dinners for busy home cooks"
YEAR = date.today().year

RECIPES = json.load(open(os.path.join(B, "recipes-data.json"), encoding="utf-8"))
META = json.load(open(os.path.join(B, "page-meta.json"), encoding="utf-8"))

CATEGORIES = [
    ("15-Minute Dinners", "15-minute-dinners",
     "For nights when nobody has time. Real dinners on the table in about fifteen minutes, start to finish."),
    ("Crockpot Meals", "crockpot-meals",
     "Set it in the morning, dinner is ready. Hands-off slow cooker comfort food for busy days."),
    ("High-Protein Dinners", "high-protein-dinners",
     "Filling meals that keep you full. Protein-packed plates that still taste like a treat."),
    ("Soup Recipes", "soup-recipes",
     "Cozy bowls for cold nights. Creamy, hearty one-pot soups that come together fast."),
    ("Breakfast Ideas", "breakfast-ideas",
     "Sweet starts worth waking up for. Easy bakes and make-ahead breakfasts."),
    ("Easy Dinner Recipes", "easy-dinner-recipes",
     "Simple, family-friendly dinners made with ingredients from any grocery store."),
]
CAT_BY_NAME = {c[0]: c for c in CATEGORIES}

IMG_SIZES = {}  # original image -> (w, h)
for r in RECIPES:
    with open(os.path.join(ROOT, r["image"]), "rb") as fh:
        data = fh.read()
    # read JPEG SOF0/SOF2 dimensions without PIL
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = int.from_bytes(data[i + 5:i + 7], "big")
            w = int.from_bytes(data[i + 7:i + 9], "big")
            IMG_SIZES[r["image"]] = (w, h)
            break
        seg = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg

# ---------------------------------------------------------------- icons
def icon(name, cls=""):
    paths = {
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3 19c.6-3.2 3-5 6-5s5.4 1.8 6 5"/><path d="M16 4.6a3.2 3.2 0 0 1 0 6.3M18 14.3c1.6.7 2.7 2.3 3 4.7"/>',
        "flame": '<path d="M12 3c1 3.5 5 5.5 5 10a5 5 0 0 1-10 0c0-2.4 1.2-3.7 2.2-4.8.3 1.6 1 2.5 1.8 2.8C11 8.5 11 5.5 12 3Z"/>',
        "print": '<path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
        "down": '<path d="M12 4v15M5 13l7 7 7-7"/>',
        "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.3 1.1 2.2h5c.1-.9.5-1.7 1.1-2.2A6 6 0 0 0 12 3Z"/>',
        "knife": '<path d="M4 20 15 9l2 2-9 9H4Z"/><path d="M15 9l4-4a2.1 2.1 0 0 1 3 3l-4 4"/>',
        "pot": '<path d="M4 10h16v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5v-5Z"/><path d="M2 10h20M9 6c0-1 .5-2 1.5-2M14 6c0-1 .5-2 1.5-2"/>',
    }
    if name == "pinterest":
        return ('<svg class="%s" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.5 1.8-2.5.9 0 1.3.7 1.3 1.4 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.9 1.6 1.9 1.9 0 3.3-2 3.3-4.9 0-2.6-1.9-4.4-4.5-4.4-3.1 0-4.9 2.3-4.9 4.7 0 .9.4 1.9.8 2.5.1.1.1.2.1.3l-.3 1.2c0 .2-.2.3-.4.2-1.4-.6-2.2-2.6-2.2-4.2 0-3.4 2.5-6.6 7.2-6.6 3.8 0 6.7 2.7 6.7 6.3 0 3.7-2.4 6.8-5.6 6.8-1.1 0-2.2-.6-2.5-1.3l-.7 2.6c-.2 1-.9 2.2-1.4 2.9A10 10 0 1 0 12 2Z"/></svg>' % cls)
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>' % (cls, paths[name]))


def esc(s):
    """Escape text that is not already HTML (titles in recipes.json contain raw '&')."""
    return html.escape(html.unescape(s), quote=True)


def attr(s):
    return html.escape(html.unescape(s), quote=True)


def img_base(r):
    return os.path.splitext(os.path.basename(r["image"]))[0]


def picture(r, p, sizes, cls="", eager=False, alt=None, pin=False):
    b = img_base(r)
    alt = attr(alt if alt is not None else r["card"]["title"])
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    pin_attr = ' data-pin-media="%s%s"' % (SITE, r["image"]) if pin else ""
    return ('<img src="{p}assets/img/{b}-960.webp" srcset="{p}assets/img/{b}-480.webp 480w, {p}assets/img/{b}-960.webp 960w" '
            'sizes="{sizes}" width="960" height="1200" alt="{alt}" {load}{cls}{pin}>').format(
        p=p, b=b, sizes=sizes, alt=alt, load=load, cls=(' class="%s"' % cls if cls else ""), pin=pin_attr)


# ---------------------------------------------------------------- ad slots
AD_NOTES = {
    "leaderboard": ("ad-leaderboard", "HEADER LEADERBOARD (below the navigation) — responsive unit, ~728x90 desktop / 320x100 mobile"),
    "inarticle": ("ad-inarticle", "IN-ARTICLE (after the recipe intro) — in-article / responsive display unit"),
    "sidebar": ("ad-sidebar", "SIDEBAR (desktop only, sticky) — 300x600 or 300x250 display unit"),
    "prefooter": ("ad-prefooter", "BEFORE FOOTER — responsive display unit"),
}


def ad(kind, extra=""):
    cls, note = AD_NOTES[kind]
    return ('\n<!-- ===== AdSense slot: %s =====\n'
            '     Paste your AdSense <ins class="adsbygoogle"> ad unit code inside the div below\n'
            '     (and the adsbygoogle.js loader once in <head>). No ad code is loaded yet. -->\n'
            '<div class="ad %s%s" data-ad-slot="%s" role="complementary" aria-label="Advertisement"><span>Advertisement</span></div>\n'
            % (note, cls, (" " + extra if extra else ""), kind))


# ---------------------------------------------------------------- layout chrome
def head(title, desc, path, p, image=None, og_type="website", image_alt=None, extra=""):
    canon = SITE + path
    img = SITE + (image or "assets/pot-roast.jpg")
    w, h = IMG_SIZES.get(image or "assets/pot-roast.jpg", (1080, 1920))
    alt = image_alt or SITE_NAME
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#FFF8F0">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="{w}">
<meta property="og:image:height" content="{h}">
<meta property="og:image:alt" content="{attr(alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">
<meta name="twitter:image:alt" content="{attr(alt)}">
<link rel="preload" href="{p}assets/fonts/fraunces-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}styles.css">
<link rel="icon" href="{p}assets/img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="{p}assets/img/apple-touch-icon.png">
<!-- AdSense: when approved, place the single adsbygoogle.js <script async> loader here. -->
{extra}</head>
"""


NAV = [("Home", "", "home"), ("Recipes", "recipes/", "recipes"), ("Categories", "recipes/#categories", "categories"),
       ("About", "about.html", "about"), ("Contact", "contact.html", "contact")]


def header(p, active=""):
    home = p or "./"
    items = []
    for label, href, key in NAV:
        url = (href and p + href) or home
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{url}"{cur}>{label}</a></li>')
    search_cur = ' aria-current="page"' if active == "search" else ""
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" id="top">
<div class="wrap header-inner">
<a class="brand" href="{home}" aria-label="The Speedy Spoon home"><img src="{p}assets/img/logo-96.webp" width="52" height="52" alt="The Speedy Spoon logo"><span><span class="brand-name">The <em>Speedy</em> Spoon</span><span class="brand-tag">{TAGLINE}</span></span></a>
<nav class="main-nav" id="main-nav" aria-label="Main"><ul>{''.join(items)}</ul></nav>
<a class="icon-btn" href="{p}search.html" aria-label="Search recipes"{search_cur}>{icon("search")}</a>
<button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="Menu">{icon("menu", "i-menu")}{icon("close", "i-close")}</button>
</div>
</header>
<div class="wrap">{ad("leaderboard")}</div>
"""


def footer(p, scripts=""):
    home = p or "./"
    cats = "".join(f'<li><a href="{p}categories/{slug}.html">{name}</a></li>' for name, slug, _ in CATEGORIES)
    return f"""<div class="wrap">{ad("prefooter")}</div>
<footer class="site-footer">
<div class="wrap footer-top">
<div>
<a class="footer-brand" href="{home}"><img src="{p}assets/img/logo-96.webp" width="52" height="52" alt="" loading="lazy">The Speedy Spoon</a>
<p>{TAGLINE}. Tested recipes, plain language, grocery-store ingredients.</p>
<a class="social" href="{PINTEREST}" rel="noopener">{icon("pinterest")}Follow on Pinterest</a>
</div>
<div><h2>Recipes</h2><ul>{cats}</ul></div>
<div><h2>Explore</h2><ul><li><a href="{home}">Home</a></li><li><a href="{p}recipes/">All recipes</a></li><li><a href="{p}search.html">Search recipes</a></li></ul></div>
<div><h2>The Speedy Spoon</h2><ul><li><a href="{p}about.html">About</a></li><li><a href="{p}contact.html">Contact</a></li><li><a href="{p}privacy-policy.html">Privacy Policy</a></li><li><a href="{PINTEREST}" rel="noopener">Pinterest — @the_speedy_spoon</a></li></ul></div>
</div>
<div class="wrap footer-bottom"><span>&copy; {YEAR} The Speedy Spoon. All rights reserved.</span><a href="#top">Back to top &uarr;</a></div>
</footer>
<script>
(function(){{var b=document.querySelector('.menu-btn');if(!b)return;b.addEventListener('click',function(){{var o=document.documentElement.classList.toggle('nav-open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Menu');}});document.addEventListener('keydown',function(e){{if(e.key==='Escape'&&document.documentElement.classList.contains('nav-open')){{b.click();b.focus();}}}});}})();
{scripts}</script>
</body>
</html>
"""


def crumbs(p, trail):
    items = []
    for label, href in trail:
        if href is None:
            items.append(f'<li aria-current="page">{label}</li>')
        else:
            items.append(f'<li><a href="{href}">{label}</a></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'


def breadcrumb_ld(trail):
    """trail: [(name, absolute_url)] — extra structured data (separate from the Recipe schema)."""
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": html.unescape(n), "item": u}
                                for i, (n, u) in enumerate(trail)]}
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(data, ensure_ascii=False)


# ---------------------------------------------------------------- components
def card(r, p, heading="h3"):
    c = r["card"]
    url = f'{p}recipes/{r["slug"]}.html'
    return f"""<li><article class="card">
<a class="card-img" href="{url}" tabindex="-1" aria-hidden="true">{picture(r, p, "(min-width: 900px) 360px, (min-width: 600px) 45vw, 50vw", alt="")}</a>
<div class="card-body"><span class="card-cat">{r["category"]}</span>
<{heading}><a href="{url}">{esc(c["title"])}</a></{heading}>
<p>{esc(c["desc"])}</p>
<div class="card-meta"><span>{icon("clock")}{c["total"]}</span><span>{icon("users")}{c["serves"]}</span><span>{icon("flame")}{c["cal"]}</span></div>
</div></article></li>"""


def card_grid(rs, p, heading="h3"):
    return '<ul class="card-grid">' + "".join(card(r, p, heading) for r in rs) + "</ul>"


def cat_tiles(p):
    out = []
    for name, slug, _ in CATEGORIES:
        r = next((x for x in RECIPES if x["category"] == name), RECIPES[0])
        out.append(f'<li><a class="cat-tile" href="{p}categories/{slug}.html">{picture(r, p, "150px", alt="")}<span>{name}</span></a></li>')
    return '<ul class="cat-grid">' + "".join(out) + "</ul>"


def cat_chips(p, current=None):
    out = []
    for name, slug, _ in CATEGORIES:
        cur = ' aria-current="page"' if name == current else ""
        out.append(f'<li><a class="chip" href="{p}categories/{slug}.html"{cur}>{name}</a></li>')
    return '<ul class="chip-row">' + "".join(out) + "</ul>"


def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


# ---------------------------------------------------------------- pages
def build_home():
    p = ""
    f = RECIPES[0]
    c = f["card"]
    cat = CAT_BY_NAME[f["category"]]
    title = "The Speedy Spoon | Quick &amp; Healthy Dinner Recipes"
    desc = "Quick &amp; healthy dinner recipes for busy home cooks — 15-minute dinners, crockpot meals, high-protein dinners and more."
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE,
               "potentialAction": {"@type": "SearchAction", "target": SITE + "search.html?q={search_term_string}",
                                   "query-input": "required name=search_term_string"}}
    extra = '<script type="application/ld+json">%s</script>\n' % json.dumps(site_ld)
    out = head(title, desc, "", p, image=f["image"], image_alt=c["title"], extra=extra) + header(p, "home")
    out += f"""<main id="main" class="wrap">
<section class="home-intro"><h1>{TAGLINE}</h1></section>
<section class="hero" aria-labelledby="featured-title">
<a class="hero-media" href="recipes/{f["slug"]}.html" tabindex="-1" aria-hidden="true">{picture(f, p, "(min-width: 820px) 590px, 100vw", eager=True, alt="")}</a>
<div class="hero-body">
<span class="eyebrow">Featured recipe &middot; <a href="categories/{cat[1]}.html">{cat[0]}</a></span>
<h2 id="featured-title"><a href="recipes/{f["slug"]}.html">{esc(c["title"])}</a></h2>
<p>{esc(c["desc"])}</p>
<ul class="quick-facts"><li>{icon("clock")}<b>{c["total"]}</b></li><li>{icon("users")}{c["serves"]}</li><li>{icon("flame")}{c["cal"]}</li></ul>
<div class="btn-row"><a class="btn" href="recipes/{f["slug"]}.html">Get the recipe</a><a class="btn btn-ghost" href="recipes/">Browse all recipes</a></div>
</div>
</section>

<section class="section" aria-labelledby="browse">
<div class="section-head"><div><h2 id="browse">Browse by craving</h2><p>Pick a mood — dinner is decided.</p></div></div>
{cat_tiles(p)}
</section>

<section class="section" aria-labelledby="latest">
<div class="section-head"><div><h2 id="latest">Latest recipes</h2><p>New recipes every day — save your favorites and come back hungry.</p></div><a class="more-link" href="recipes/">View all &rarr;</a></div>
{card_grid(RECIPES[:6], p)}
</section>

<section class="section about-blurb" aria-labelledby="why">
<img src="assets/img/logo-192.webp" width="180" height="180" alt="The Speedy Spoon logo" loading="lazy">
<div><h2 id="why">Why The Speedy Spoon?</h2>
<p>Every recipe is tested in a real home kitchen, written in plain language, and built around ingredients you can find at any grocery store. No 25-ingredient projects, no fancy equipment — just quick dinners, cozy soups, high-protein plates and the occasional sweet breakfast.</p>
<div class="btn-row"><a class="btn btn-ghost" href="about.html">More about us</a></div></div>
</section>

<section class="section pin-band" aria-labelledby="pin">
<h2 id="pin">Save dinner for later</h2>
<p>Follow The Speedy Spoon on Pinterest for new quick &amp; healthy recipes every day.</p>
<a class="btn" href="{PINTEREST}" rel="noopener">{icon("pinterest")}Follow us on Pinterest</a>
</section>
</main>
"""
    out += footer(p)
    write("index.html", out)


SCALER_JS = r"""
(function(){
  var spans = document.querySelectorAll('.ingredients li label span');
  function parseQty(t){
    var m = t.match(/^(\d+)\s+(\d+)\/(\d+)\s*(.*)$/);
    if(m) return {v: parseInt(m[1]) + parseInt(m[2])/parseInt(m[3]), rest: m[4]};
    m = t.match(/^(\d+)\/(\d+)\s*(.*)$/);
    if(m) return {v: parseInt(m[1])/parseInt(m[2]), rest: m[3]};
    m = t.match(/^(\d+(?:\.\d+)?)\s*(.*)$/);
    if(m) return {v: parseFloat(m[1]), rest: m[2]};
    return null;
  }
  function fmt(v){
    var whole = Math.floor(v + 1e-9), frac = v - whole;
    var dens = [2,3,4,8], best = null, bestErr = 1;
    for(var i=0;i<dens.length;i++){
      var num = Math.round(frac*dens[i]);
      if(num===0) continue;
      var err = Math.abs(frac - num/dens[i]);
      if(err < bestErr){ bestErr = err; best = [num, dens[i]]; }
    }
    if(!best || bestErr > 0.02){
      var r = Math.round(v*100)/100;
      return String(r);
    }
    if(best[0] === best[1]){ whole += 1; best = null; }
    if(!best) return String(whole);
    var g = best[0], d = best[1];
    for(var k=2;k<=g;k++){ while(g%k===0 && d%k===0){ g/=k; d/=k; } }
    return (whole ? whole + ' ' : '') + g + '/' + d;
  }
  function scaleLine(orig, mult){
    if(mult === 1) return orig;
    var range = orig.match(/^(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(.*)$/);
    if(range) return fmt(parseFloat(range[1])*mult) + '-' + fmt(parseFloat(range[2])*mult) + ' ' + range[3];
    var q = parseQty(orig);
    if(!q) return orig;
    return fmt(q.v*mult) + (q.rest ? ' ' + q.rest : '');
  }
  spans.forEach(function(sp){ sp.dataset.orig = sp.textContent; });
  document.querySelectorAll('.scaler button').forEach(function(btn){
    btn.addEventListener('click', function(){
      var mult = parseFloat(btn.dataset.mult);
      document.querySelectorAll('.scaler button').forEach(function(b){
        b.classList.toggle('is-active', b === btn);
        b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
      });
      spans.forEach(function(sp){ sp.textContent = scaleLine(sp.dataset.orig, mult); });
    });
  });
})();
"""


def build_recipe(i, r):
    p = "../"
    c = r["card"]
    n = len(RECIPES)
    prev_r, next_r = RECIPES[(i - 1) % n], RECIPES[(i + 1) % n]
    related = [RECIPES[(i + k) % n] for k in range(1, 4)]
    cat = CAT_BY_NAME[r["category"]]
    facts = dict((k, v) for v, k in r["facts"])
    path = f'recipes/{r["slug"]}.html'
    canon = SITE + path
    trail = [("Home", SITE), ("Recipes", SITE + "recipes/"), (cat[0], SITE + f"categories/{cat[1]}.html"), (html.unescape(r["h1"]), canon)]
    out = head(r["title_tag"], r["meta_description"], path, p, image=r["image"], og_type="article", image_alt=r["h1"],
               extra=breadcrumb_ld(trail))
    out += header(p, "recipes")
    pin_url = "https://www.pinterest.com/pin/create/button/?url=%s&amp;media=%s&amp;description=%s" % (
        quote(canon, safe=""), quote(SITE + r["image"], safe=""), quote(html.unescape(r["h1"]), safe=""))
    fact_html = "".join(f'<li class="fact"><span class="fact-k">{k}</span><span class="fact-v">{v}</span></li>' for v, k in r["facts"])
    ings = "".join(f'<li><label><input type="checkbox"><span>{x}</span></label></li>' for x in r["ingredients"])
    steps = "".join(f"<li>{x}</li>" for x in r["steps"])
    nutrition = "".join(f'<li><b>{facts[k]}</b></li>' for k in ("Calories", "Protein") if k in facts)
    times = ""
    for k, ic in (("Prep", "knife"), ("Cook", "pot"), ("Total", "clock"), ("Serves", "users")):
        if k in facts:
            times += f'<li>{icon(ic)}<span>{k}<b>{facts[k]}</b></span></li>'
    side_list = "".join(
        f'<li><a href="{x["slug"]}.html"><img src="../assets/img/{img_base(x)}-480.webp" width="64" height="80" alt="" loading="lazy"><span>{esc(x["card"]["title"])}</span></a></li>'
        for x in RECIPES if x is not r)
    out += f"""<main id="main" class="wrap layout">
<article class="post">
{crumbs(p, [("Home", "../"), ("Recipes", "./"), (cat[0], f"../categories/{cat[1]}.html"), (esc(c["title"]), None)])}
<header class="post-head">
<a class="pill" href="../categories/{cat[1]}.html">{r["category"]}</a>
<h1>{r["h1"]}</h1>
<p class="lede">{r["lede"]}</p>
</header>
<div class="btn-row post-actions no-print">
<a class="btn" href="#recipe">{icon("down")}Jump to Recipe</a>
<button class="btn btn-ghost js-print" type="button">{icon("print")}Print Recipe</button>
<a class="btn btn-pin" href="{pin_url}" rel="noopener">{icon("pinterest")}Save</a>
</div>
<figure class="post-hero">{picture(r, p, "(min-width: 1040px) 780px, 100vw", eager=True, alt=r["h1"], pin=True)}</figure>
<ul class="fact-grid" aria-label="Recipe facts">{fact_html}</ul>
{ad("inarticle")}
<section class="recipe-card" id="recipe" aria-labelledby="rc-title">
<div class="rc-head">
<img src="../assets/img/{img_base(r)}-480.webp" width="170" height="170" alt="" loading="lazy">
<div>
<span class="pill">{r["category"]}</span>
<h2 id="rc-title">{r["h1"]}</h2>
<p>{r["lede"]}</p>
<div class="btn-row no-print"><button class="btn btn-sm js-print" type="button">{icon("print")}Print</button><a class="btn btn-sm btn-pin" href="{pin_url}" rel="noopener">{icon("pinterest")}Pin</a></div>
</div>
</div>
<ul class="rc-times">{times}</ul>
<div class="rc-section"><h3>Ingredients</h3><div class="scaler no-print" role="group" aria-label="Scale recipe quantities"><span class="scaler-label">Scale it:</span><button type="button" data-mult="1" class="is-active" aria-pressed="true">1x</button><button type="button" data-mult="2" aria-pressed="false">2x</button><button type="button" data-mult="3" aria-pressed="false">3x</button></div><ul class="ingredients">{ings}</ul></div>
<div class="rc-section"><h3>Instructions</h3><ol class="steps">{steps}</ol></div>
<div class="rc-section"><h3>Notes</h3><div class="tip">{icon("bulb")}<p>{r["tip_html"]}</p></div></div>
<div class="rc-section"><h3>Nutrition</h3><ul class="nutrition">{nutrition}</ul></div>
<div class="rc-foot"><span>Recipe from <a href="{SITE}">The Speedy Spoon</a></span><span class="no-print">Made it? <a href="{PINTEREST}" rel="noopener">Share it on Pinterest</a></span></div>
</section>

<section class="section related" aria-labelledby="related">
<div class="section-head"><h2 id="related">You may also like</h2><a class="more-link" href="./">All recipes &rarr;</a></div>
{card_grid(related, p)}
</section>
<nav class="pager" aria-label="More recipes">
<a class="prev" href="{prev_r["slug"]}.html" rel="prev"><small>&larr; Previous recipe</small>{esc(prev_r["card"]["title"])}</a>
<a class="next" href="{next_r["slug"]}.html" rel="next"><small>Next recipe &rarr;</small>{esc(next_r["card"]["title"])}</a>
</nav>
</article>
<aside class="sidebar" aria-label="Sidebar">
<div class="side-card"><img src="../assets/img/logo-192.webp" width="96" height="96" alt="" loading="lazy"><h2>Hi, welcome!</h2><p>{TAGLINE}. Tested in a real home kitchen, written in plain language.</p><a class="btn btn-sm btn-ghost" href="../about.html">About us</a></div>
<div class="side-card"><h2>More recipes</h2><ul class="side-list">{side_list}</ul></div>
<div class="sticky-ad">{ad("sidebar")}</div>
</aside>
</main>
<script type="application/ld+json">{r["jsonld"]}</script>
"""
    out += footer(p, "document.querySelectorAll('.js-print').forEach(function(b){b.addEventListener('click',function(){window.print();});});\n" + SCALER_JS)
    write(path, out)


def build_category(name, slug, blurb):
    p = "../"
    rs = [r for r in RECIPES if r["category"] == name]
    others = [r for r in RECIPES if r["category"] != name][:3]
    path = f"categories/{slug}.html"
    title = META.get(f"categories/{slug}", {}).get("title", f"{name} | {SITE_NAME}")
    desc = attr(f"{name} from The Speedy Spoon: {blurb}")
    lead = rs[0] if rs else RECIPES[0]
    out = head(title, desc, path, p, image=lead["image"], image_alt=lead["h1"],
               extra=breadcrumb_ld([("Home", SITE), ("Recipes", SITE + "recipes/"), (name, SITE + path)]))
    out += header(p, "categories")
    count = f'{len(rs)} recipe{"s" if len(rs) != 1 else ""}'
    out += f"""<main id="main" class="wrap">
<header class="page-head">
{crumbs(p, [("Home", "../"), ("Recipes", "../recipes/"), (name, None)])}
<h1>{name}</h1>
<p>{blurb}</p>
<span class="count">{count}</span>
{cat_chips(p, name)}
</header>
<section class="section" style="margin-top:32px" aria-label="{name} recipes">
{card_grid(rs, p, "h2")}
</section>
<section class="section" aria-labelledby="more">
<div class="section-head"><h2 id="more">More quick dinners</h2><a class="more-link" href="../recipes/">All recipes &rarr;</a></div>
{card_grid(others, p)}
</section>
</main>
"""
    out += footer(p)
    write(path, out)


def build_recipes_index():
    p = "../"
    m = META["recipes/index"]
    out = head(m["title"], m["description"], "recipes/", p, image=RECIPES[0]["image"], image_alt=RECIPES[0]["h1"])
    out += header(p, "recipes")
    out += f"""<main id="main" class="wrap">
<header class="page-head">
{crumbs(p, [("Home", "../"), ("Recipes", None)])}
<h1>All recipes</h1>
<p>Every recipe on The Speedy Spoon, newest first. Quick dinners, cozy soups, high-protein plates and sweet breakfasts.</p>
<span class="count">{len(RECIPES)} recipes</span>
</header>
<section class="section" style="margin-top:32px" aria-label="All recipes">
{card_grid(RECIPES, p, "h2")}
</section>
<section class="section" id="categories" aria-labelledby="cats">
<div class="section-head"><div><h2 id="cats">Browse by category</h2><p>Pick a mood — dinner is decided.</p></div></div>
{cat_tiles(p)}
</section>
</main>
"""
    out += footer(p)
    write("recipes/index.html", out)


def build_text_page(slug, active):
    p = ""
    m = META[slug]
    body = open(os.path.join(B, "content", slug + ".html"), encoding="utf-8").read()
    out = head(m["title"], m["description"], slug + ".html", p) + header(p, active)
    out += f"""<main id="main" class="wrap narrow">
<div class="page-head" style="padding-bottom:0">{crumbs(p, [("Home", "./"), (re.search(r"<h1>(.*?)</h1>", body).group(1), None)])}</div>
<article class="prose">
{body}</article>
</main>
"""
    out += footer(p)
    write(slug + ".html", out)


def build_search():
    p = ""
    m = META["search"]
    data = [{"t": html.unescape(r["card"]["title"]), "d": html.unescape(r["card"]["desc"]), "c": r["category"],
             "u": f'recipes/{r["slug"]}.html', "i": f'assets/img/{img_base(r)}-480.webp',
             "tt": r["card"]["total"], "s": r["card"]["serves"], "k": r["card"]["cal"]} for r in RECIPES]
    icons = {"clock": icon("clock"), "users": icon("users"), "flame": icon("flame")}
    js = """var R=%s,I=%s;
var q=document.getElementById('q'),box=document.getElementById('results'),st=document.getElementById('status');
function e(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');}
function render(){var v=norm(q.value.trim()),w=v.split(/\\s+/).filter(Boolean);
var list=R.filter(function(r){var h=norm(r.t+' '+r.d+' '+r.c);return w.every(function(x){return h.indexOf(x)>-1;});});
box.innerHTML=list.map(function(r){return '<li><article class="card"><a class="card-img" href="'+r.u+'" tabindex="-1" aria-hidden="true"><img src="'+r.i+'" width="480" height="600" alt="" loading="lazy" decoding="async"></a><div class="card-body"><span class="card-cat">'+e(r.c)+'</span><h2><a href="'+r.u+'">'+e(r.t)+'</a></h2><p>'+e(r.d)+'</p><div class="card-meta"><span>'+I.clock+e(r.tt)+'</span><span>'+I.users+e(r.s)+'</span><span>'+I.flame+e(r.k)+'</span></div></div></article></li>';}).join('');
st.textContent=w.length?(list.length?list.length+' recipe'+(list.length===1?'':'s')+' found for \\u201c'+q.value.trim()+'\\u201d':'No recipes match \\u201c'+q.value.trim()+'\\u201d yet \\u2014 try another word, like chicken or soup.'):'Showing all '+R.length+' recipes';
var u=new URL(location.href);if(w.length)u.searchParams.set('q',q.value.trim());else u.searchParams.delete('q');history.replaceState(null,'',u);}
var p=new URLSearchParams(location.search).get('q');if(p)q.value=p;
q.addEventListener('input',render);document.getElementById('sf').addEventListener('submit',function(ev){ev.preventDefault();render();});render();
""" % (json.dumps(data, ensure_ascii=False), json.dumps(icons))
    out = head(m["title"], m["description"], "search.html", p) + header(p, "search")
    out += f"""<main id="main" class="wrap">
<header class="page-head">
{crumbs(p, [("Home", "./"), ("Search", None)])}
<h1>Search recipes</h1>
<p>Type an ingredient or a dish — try "chicken", "soup" or "15-minute".</p>
<form class="search-form" id="sf" role="search" action="search.html">
<label class="sr-only" for="q">Search recipes</label>
{icon("search")}<input id="q" name="q" type="search" placeholder="Search recipes…" autocomplete="off" autofocus>
</form>
</header>
<p class="search-status" id="status" role="status" aria-live="polite"></p>
<ul class="card-grid" id="results"></ul>
<noscript><p class="empty">Search needs JavaScript. <a href="recipes/">Browse all recipes</a> instead.</p></noscript>
</main>
"""
    out += footer(p, js)
    write("search.html", out)


def build_404():
    # GitHub Pages serves this for any missing path, at any depth, so links are root-absolute.
    p = "/the-speedy-spoon/"
    out = head("Page not found | The Speedy Spoon", "That page could not be found.", "404.html", p,
               extra='<meta name="robots" content="noindex">\n') + header(p)
    out += f"""<main id="main" class="wrap narrow">
<article class="prose" style="text-align:center;margin-top:40px">
<h1>Oops — that page got eaten.</h1>
<p>We couldn't find the page you were looking for. Try a search, or start from our latest recipes.</p>
<div class="btn-row" style="justify-content:center"><a class="btn" href="{p}recipes/">See all recipes</a><a class="btn btn-ghost" href="{p}search.html">Search</a></div>
</article>
</main>
"""
    out += footer(p)
    write("404.html", out)


def build_css():
    src = open(os.path.join(B, "styles.src.css"), encoding="utf-8").read()
    css = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    css = re.sub(r":\s+", ":", css)
    css = css.replace(";}", "}").strip()
    # restore spaces that matter inside media queries ("and(" is invalid)
    css = css.replace("and(", "and (")
    write("styles.css", css + "\n")


def build_meta_files():
    urls = ["", "recipes/", "search.html", "about.html", "contact.html", "privacy-policy.html"]
    urls += [f"categories/{s}.html" for _, s, _ in CATEGORIES]
    urls += [f'recipes/{r["slug"]}.html' for r in RECIPES]
    today = date.today().isoformat()
    body = "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    rj = [{"title": html.unescape(r["card"]["title"]), "desc": html.unescape(r["card"]["desc"]), "cat": r["category"],
           "url": f'recipes/{r["slug"]}.html', "img": r["image"], "total": r["card"]["total"],
           "serves": r["card"]["serves"], "cal": r["card"]["cal"]} for r in RECIPES]
    write("recipes.json", json.dumps(rj))


if __name__ == "__main__":
    build_css()
    build_home()
    for i, r in enumerate(RECIPES):
        build_recipe(i, r)
    for c in CATEGORIES:
        build_category(*c)
    build_recipes_index()
    build_text_page("about", "about")
    build_text_page("contact", "contact")
    build_text_page("privacy-policy", "")
    build_search()
    build_404()
    build_meta_files()
    print("built", len(RECIPES), "recipes")
