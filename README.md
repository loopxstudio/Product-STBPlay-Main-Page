# STBPlay website (stbplay.loopxstudio.ca)

Static site for GitHub Pages. No scripts, no trackers, no external fonts.

Folders
- index.html           Home page (platform tiles)
- terms.html           Terms of use (shared)
- platforms/<id>/      One folder per platform: index.html (+ privacy.html, licenses.html when that version has them)
- assets/              Style and images
- site-data/platforms.json   Store links, status, prices (edit this, then rebuild)
- content/             Source text for the legal pages
- tools/build_site.py  Rebuilds all pages from platforms.json:  python3 tools/build_site.py
- CNAME, .nojekyll     Needed for the custom domain

Files that are NOT in this zip and stay as they are on the repo for now: privacy.html, support.html, data-safety.html.

Do not put source code, keystores, signing keys or logs in this repository.
