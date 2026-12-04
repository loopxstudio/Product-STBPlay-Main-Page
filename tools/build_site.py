#!/usr/bin/env python3
"""Builds the STBPlay website from site-data/platforms.json. Run from anywhere:
    python3 tools/build_site.py
Pages are plain static HTML: no scripts, no external fonts, no trackers."""
import json, html, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "site-data/platforms.json").read_text(encoding="utf-8"))
S = D["site"]
P = D["platforms"]
E = html.escape
warnings = []

STATUS = {"live": "Available", "soon": "Coming soon", "planned": "In planning", "future": "Future plan"}

FEATURES = [
    ("Your sources, your way", "Works with Stalker portals, Xtream Codes-compatible accounts and M3U/M3U8 playlist URLs that you provide."),
    ("Live TV, movies and series", "Browse by category with logos and posters, a preview window, search, favorites and resume."),
    ("Smooth playback", "Automatic, low-power or high-quality modes, automatic reconnect, and wide audio format support."),
    ("Private by design", "No STBPlay account, no ads and no analytics. Your profiles and history stay on your device."),
    ("Made for the remote", "Clear, calm navigation that is easy to follow from the couch."),
    ("Simple setup", "A guided setup adds your first source in three steps, and a free demo playlist lets you try the app."),
]

DISCLAIMER = ("STBPlay does not include channels, movies, TV subscriptions or a preloaded playlist. "
              "Use only sources that you are authorized to access. STBPlay is not affiliated with any content provider.")
TRADEMARKS = ("Amazon, Fire TV, Fire Stick, Android, Google Play, Apple, App Store, Roku and Samsung are trademarks of their "
              "respective owners and are used only to describe compatibility. STBPlay is not affiliated with or endorsed by them.")


def page(path, title, body, desc="", depth=None):
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc or S['name'] + ' by ' + S['publisher'])}">
<link rel="icon" href="/assets/img/favicon.png"><link rel="stylesheet" href="/assets/site.css"></head>
<body>{nav()}{body}{footer()}</body></html>
""", encoding="utf-8")


def nav():
    return f"""<header class="nav"><div class="wrap"><a class="brand" href="/"><img src="/assets/img/stbplay-icon.png" alt="" width="28" height="28"><span>STB<b>Play</b></span></a>
<nav aria-label="Main"><a href="/#platforms">Platforms</a><a href="/terms.html">Terms</a><a href="/support.html">Support</a></nav></div></header>"""


def footer():
    plats = "".join(f'<a href="/platforms/{p["id"]}/">{E(p["short"])}</a>' for p in P)
    cu = S.get("company_url", "https://loopxstudio.ca/")
    logo = next((f for f in ("loopx-logo.svg", "loopx-logo.png") if (ROOT / "assets/img" / f).exists()), None)
    if logo:
        mark = f'<a href="{cu}" class="logo-plate"><img src="/assets/img/{logo}" alt="LoopX Studio" height="30"></a>'
    else:
        mark = f'<a class="logo-text" href="{cu}" style="display:inline-block;margin:0">{E(S["publisher"])}</a>'
    return f"""<footer><div class="wrap">
<div>{mark}<p style="margin:10px 0 0">Software for the big screen.<br><a href="{cu}" style="display:inline">{E(cu.replace("https://","").rstrip("/"))}</a><br><a href="mailto:{S['email']}" style="display:inline">{E(S['email'])}</a><br><a href="{S['website']}" style="display:inline">{E(S['website'].replace('https://','').rstrip('/'))}</a></p></div>
<div><h4>STBPlay</h4>{plats}</div>
<div><h4>Legal and help</h4><a href="/privacy.html">Privacy policy</a><a href="/terms.html">Terms of use</a><a href="/support.html">Support</a><a href="/data-safety.html">Data safety</a></div>
<div class="fine">{E(DISCLAIMER)}<br>{E(TRADEMARKS)}<br>&copy; {S['year']} {E(S['publisher'])}. All rights reserved.</div>
</div></footer>"""


def install_btn(p, small=False):
    cls = "btn small" if small else "btn"
    if p["status"] == "live":
        url = p["install_url"]
        if not url:
            warnings.append(f"{p['id']}: install_url is empty, Install button links to the platform page")
            url = f"/platforms/{p['id']}/"
        return f'<a class="{cls}" href="{E(url)}" rel="noopener">Install</a>'
    return ""


def legal_links(p, cls="link"):
    out = []
    if p.get("privacy_url"):
        out.append(f'<a class="{cls}" href="{E(p["privacy_url"])}">Privacy</a>')
    out.append(f'<a class="{cls}" href="/terms.html">Terms</a>')
    if p.get("licenses_url"):
        out.append(f'<a class="{cls}" href="{E(p["licenses_url"])}">Licenses</a>')
    return "".join(out)


# ---------- home ----------
tiles = ""
for p in P:
    acts = (install_btn(p, True) + legal_links(p)) if p["status"] == "live" else f'<a class="link" href="/platforms/{p["id"]}/">Learn more</a>'
    tiles += f"""<article class="tile"><span class="pill {p['status']}">{STATUS[p['status']]}</span>
<h3><a href="/platforms/{p['id']}/">{E(p['name'])}</a></h3><p>{E(p['tagline'])}</p>
<div class="acts">{acts}</div></article>"""

cols = "".join(f'<div class="col"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in FEATURES)

home = f"""<main>
<div class="hero"><div class="wrap">
<p class="eyebrow">STBPlay</p>
<h1>Your TV, your way.</h1>
<p class="lede">One calm, simple player for the live channels, movies and series from the sources you already use.</p>
<div class="cta"><a class="btn" href="#platforms">Choose your platform</a><a class="btn ghost" href="#features">Learn more</a></div>
<figure class="shot"><img src="/assets/img/shot-home.jpg" width="1400" height="788" alt="The STBPlay home screen with a menu on the left and a welcome panel">
<figcaption>STBPlay on Fire TV, shown with demo content.</figcaption></figure>
</div></div>

<section id="features"><div class="wrap center"><h2>Everything in one place.</h2>
<p class="sub">Bring your own playlists and provider accounts. STBPlay brings them together in one clear, remote-friendly player.</p>
<div class="cols" style="text-align:left">{cols}</div>
<div class="gallery"><img src="/assets/img/shot-live.jpg" width="1400" height="788" alt="Live TV with a channel list and preview window" loading="lazy">
<img src="/assets/img/shot-movies.jpg" width="1400" height="788" alt="Movies browsing with posters" loading="lazy">
<img src="/assets/img/shot-player.jpg" width="1400" height="788" alt="The STBPlay video player" loading="lazy"></div>
</div></section>

<section id="platforms" style="background:var(--bg2)"><div class="wrap"><div class="center"><h2>Find STBPlay for your device.</h2>
<p class="sub">Choose a platform to see details, the store page, pricing and the privacy and legal pages for that version.</p></div>
<div class="tiles">{tiles}</div></div></section>

<section><div class="wrap center"><h2>Free for 30 days.</h2>
<p class="sub">Try STBPlay free for 30 days. After the trial, playback needs an STBPlay Pass through your device's store. Options and prices differ by platform, so you will find them on each platform page.</p>
<p class="note" style="margin:0 auto">{E(DISCLAIMER)}</p></div></section>
</main>"""
page("index.html", "STBPlay: Your TV, your way", home, "STBPlay is a calm, simple media player for the sources you provide. Available for Fire TV and Android, with more platforms coming.")

# ---------- platform pages ----------
for p in P:
    st = p["status"]
    feats = "".join(f"<li><strong>{E(a)}.</strong> {E(b)}</li>" for a, b in FEATURES)
    if st == "live":
        hero_btn = install_btn(p)
    else:
        hero_btn = ""
    if p["pricing_mode"] == "table":
        pr = p.get("prices", {})
        def cell(k):
            return E(pr.get(k)) if pr.get(k) else "Shown in the store"
        pricing = f"""<table class="price"><tr><th>Option</th><th>Price</th></tr>
<tr><td>Free trial, 30 days</td><td>Free</td></tr>
<tr><td>Monthly subscription</td><td>{cell('monthly')}</td></tr>
<tr><td>Yearly subscription</td><td>{cell('yearly')}</td></tr>
<tr><td>Lifetime pass (one time)</td><td>{cell('lifetime')}</td></tr></table>
<p class="note" style="margin-top:12px">{E(p['price_note'])}</p>"""
        if not any(pr.values()):
            warnings.append(f"{p['id']}: no prices in platforms.json, page says 'Shown in the store'")
    elif p["pricing_mode"] == "store":
        pricing = f'<p>{E(p["price_note"])}</p>'
    else:
        pricing = "<p>Pricing will be published when this version is released.</p>"
    purchase = f"<p>{E(p['purchase'])}</p>" if p["purchase"] else ""
    cta_extra = f'<a class="btn ghost" href="#pricing">Pricing</a>' if st == "live" else ""
    status_line = f'<span class="pill {st}">{STATUS[st]}</span>'
    version = f"<p class=\"note\">Current version on this page: {E(p['version'])}.</p>" if p.get("version") else ""
    legal = '<div class="legal">' + (f'<a href="{E(p["privacy_url"])}">Privacy policy</a>' if p.get("privacy_url") else "") + \
            '<a href="/terms.html">Terms of use</a>' + (f'<a href="{E(p["licenses_url"])}">Open-source licenses</a>' if p.get("licenses_url") else "") + \
            '<a href="/support.html">Support</a></div>'
    if not p.get("privacy_url"):
        legal += '<p class="note" style="margin-top:12px">The privacy policy for this version will be published when it is released.</p>'
    body = f"""<main><div class="p-hero"><div class="wrap">
<p class="crumbs"><a href="/">STBPlay</a> &nbsp;/&nbsp; <a href="/#platforms">Platforms</a> &nbsp;/&nbsp; {E(p['name'])}</p>
{status_line}
<h1>STBPlay for {E(p['name'])}</h1>
<p class="lede">{E(p['blurb'])}</p>
<div class="cta">{hero_btn}{cta_extra}</div></div></div>

<section><div class="wrap two"><div><h2>About this version</h2>
<p>{E(p['tagline'])}</p><p><strong>Works on.</strong> {E(p['devices'])}</p>{version}</div>
<div><h2>Highlights</h2><ul class="clean">{feats}</ul></div></div></section>

<section id="pricing" style="background:var(--bg2)"><div class="wrap"><h2>Pricing and purchase</h2>
<p class="sub">{E('Free for 30 days, then an optional pass through ' + p['store'] + '.') if st == 'live' else 'Details will be published at release.'}</p>
{pricing}{purchase}</div></section>

<section><div class="wrap"><h2>Privacy and legal</h2>
<p class="sub">Documents for this version of STBPlay.</p>{legal}
<p class="note" style="margin-top:28px">{E(DISCLAIMER)}</p></div></section></main>"""
    page(f"platforms/{p['id']}/index.html", f"STBPlay for {p['name']}", body, p["blurb"])

# ---------- legal pages ----------
def doc(path, title, meta, inner, desc=""):
    page(path, title, f'<main class="doc"><div class="wrap"><div class="paper"><h1>{E(title.split(" | ")[0])}</h1><p class="meta">{meta}</p>{inner}</div></div></main>', desc)

pp = (ROOT / "content/privacy-fire-os.txt").read_text(encoding="utf-8")
first, _, rest = pp.partition("\n")
page("platforms/fire-os/privacy.html", "STBPlay Privacy Policy (Fire TV)",
     f"""<main class="doc"><div class="wrap"><div class="paper"><h1>Privacy policy</h1>
<p class="meta">STBPlay for Fire TV and Fire Stick. <a href="/platforms/fire-os/">Back to the Fire TV page</a></p>
<pre class="policy">{E(rest.strip())}</pre></div></div></main>""", "Privacy policy for STBPlay on Fire TV and Fire Stick.")

lic = (ROOT / "content/licenses-fire-os.txt").read_text(encoding="utf-8")
page("platforms/fire-os/licenses.html", "STBPlay Open-source licenses (Fire TV)",
     f"""<main class="doc"><div class="wrap"><div class="paper"><h1>Open-source licenses</h1>
<p class="meta">STBPlay for Fire TV and Fire Stick. <a href="/platforms/fire-os/">Back to the Fire TV page</a></p>
<pre class="policy">{E(lic.strip())}</pre></div></div></main>""", "Open-source licenses used by STBPlay on Fire TV.")

TERMS = [
    ("1. About STBPlay", "STBPlay is a media player published by LoopX Studio. It plays playlists and provider accounts that you supply. It does not provide channels, movies, TV subscriptions or an STBPlay account."),
    ("2. Your sources and content", "You are responsible for the sources you add. You confirm that you have the right to use them and to watch their content. Do not use STBPlay to access content you are not authorized to access or in a way that breaks the law or the terms of your provider. LoopX Studio does not supply, host, review or control provider content and is not responsible for it."),
    ("3. Free trial and STBPlay Pass", "STBPlay includes a 30-day free trial. After the trial, playback needs an STBPlay Pass bought through the store for your device. Pass options and prices differ by platform and are shown by that store. Payment, renewals, cancellation and refunds are handled by the store under its own terms. A subscription renews until you cancel it in your store account. A lifetime pass means for the life of the app on that platform. LoopX Studio never receives your payment details."),
    ("4. License", "LoopX Studio grants you a personal, non-exclusive, non-transferable license to install and use STBPlay on your own devices. You may not copy, sell, rent or redistribute the app, or reverse engineer it except where the law allows. Open-source components are provided under their own licenses, listed on the licenses page of each platform."),
    ("5. Availability and changes", "STBPlay may change, and features may differ between platforms. Playback depends on your provider, network and device. LoopX Studio may update the app, the passes or these terms; the date below shows the latest version."),
    ("6. No warranty and limits of liability", "STBPlay is provided as is, without warranties of any kind, to the extent permitted by law. To the extent permitted by law, LoopX Studio is not liable for indirect or consequential loss, for provider content or availability, or for loss of data stored on your device."),
    ("7. Privacy", "How STBPlay handles information is described in the privacy policy for your platform, linked from each platform page."),
    ("8. Governing law", "These terms are governed by the laws of the Province of Ontario and the federal laws of Canada that apply there, without affecting any consumer rights you have under the law of your own country."),
    ("9. Contact", f"Questions about these terms: {S['email']}."),
]
inner = "".join(f"<h2>{E(a)}</h2><p>{E(b)}</p>" for a, b in TERMS)
doc("terms.html", "Terms of use | STBPlay", f"STBPlay by {E(S['publisher'])}. Last updated {S['updated']}.", inner, "Terms of use for STBPlay.")

# ---------- check links ----------
import re
bad = []
for f in ROOT.rglob("*.html"):
    for m in re.finditer(r'(?:href|src)="(/[^"#]*)', f.read_text(encoding="utf-8")):
        t = m.group(1)
        if t.startswith("//"): continue
        # files that live on the repo already (not generated here)
        if t in ("/privacy.html", "/support.html", "/data-safety.html", "/"): continue
        target = ROOT / t.lstrip("/")
        if target.is_dir(): target = target / "index.html"
        if not target.exists():
            bad.append((str(f.relative_to(ROOT)), t))
print("pages:", len(list(ROOT.rglob("*.html"))))
for w in warnings: print("NOTE:", w)
for b in bad: print("BROKEN LINK:", b)
raise SystemExit(1 if bad else 0)
