"""Associados page, round 2 (2026-12-20): the grid comes from data/associados.tsv.

The list is the client's spreadsheet "Titulares - SITE ASSIM", reduced to the 16 people the client
sent photos for (authorized, or no status in the spreadsheet). Emails and authorization status are
NOT stored here: the repository is public.

data/associados.tsv columns: nome, arquivo_original (in originais/associados/), posicao (CSS
object-position for the card crop), spotify, instagram, site (full URLs; empty = no button).
To add or change a link, edit the .tsv and run:  python3 _build/associados_v2.py && python3 _build/i18n_build.py

Photos are resized so they still cover a 2x card (720x848) and are never upscaled, then saved as
progressive JPEG without metadata to assets/img/associados/<slug>.jpg. Photos of people no longer
listed are deleted from assets/img/associados/.
Filter chips are shown only for link types at least one card has. Idempotent.
"""
import csv, glob, html, os, re, sys, unicodedata
from PIL import Image, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE

E = html.escape
SRC = os.path.join(HERE, "originais", "associados")
OUT = os.path.join(SITE, "assets", "img", "associados")
COVER = (720, 848)

ICONS = {
    "spotify": ("Spotify", "var(--green-500)", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path transform="translate(2 2)" d="M10.4 0C4.9-.2.2 4.1 0 9.6c-.2 5.5 4.1 10.2 9.6 10.4 5.5.2 10.2-4.1 10.4-9.6C20.2 4.9 15.9.2 10.4 0Zm4.2 14.7a.6.6 0 0 1-.8.2 13.3 13.3 0 0 0-8.8-1.2.6.6 0 1 1-.3-1.2 14.5 14.5 0 0 1 9.7 1.4c.3.2.4.5.2.8Zm1.3-2.7a.8.8 0 0 1-1 .3 15.8 15.8 0 0 0-10.2-1.4.8.8 0 0 1-.3-1.5 17.3 17.3 0 0 1 11.2 1.6c.4.2.5.7.3 1Zm1.5-2.9a1 1 0 0 1-1.3.4 19.5 19.5 0 0 0-12.6-1.7 1 1 0 1 1-.4-1.9 21.4 21.4 0 0 1 13.9 2 1 1 0 0 1 .4 1.2Z"/></svg>'),
    "instagram": ("Instagram", "var(--white)", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7.2 3h9.6A4.2 4.2 0 0 1 21 7.2v9.6a4.2 4.2 0 0 1-4.2 4.2H7.2A4.2 4.2 0 0 1 3 16.8V7.2A4.2 4.2 0 0 1 7.2 3Zm0 1.5a2.7 2.7 0 0 0-2.7 2.7v9.6a2.7 2.7 0 0 0 2.7 2.7h9.6a2.7 2.7 0 0 0 2.7-2.7V7.2a2.7 2.7 0 0 0-2.7-2.7H7.2ZM12 7.5a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9Zm0 1.5a3 3 0 1 0 0 6 3 3 0 0 0 0-6Zm4.8-2.3a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2Z"/></svg>'),
    "site": ("Site oficial", "var(--white)", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 3h7v7h-2V6.4l-9.3 9.3-1.4-1.4L17.6 5H14V3ZM5 5h6v2H5v12h12v-6h2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z"/></svg>'),
}
CHIP_LABEL = {"spotify": "No Spotify", "instagram": "No Instagram", "site": "Site oficial"}


def slug(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def photo(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    f = max(COVER[0] / im.width, COVER[1] / im.height)
    if f < 1:
        im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)


def card(r):
    name, s = r["nome"], slug(r["nome"])
    tags = [k for k in ("spotify", "instagram", "site") if r.get(k, "").strip()]
    links = "".join(
        f'<a href="{E(r[k].strip())}" target="_blank" rel="noopener" style="background:{ICONS[k][1]}" '
        f'aria-label="{E(name)}: {ICONS[k][0]}">{ICONS[k][2]}{ICONS[k][0]}</a>' for k in tags)
    links_div = f'\n  <div class="as-artist__links">{links}</div>' if links else ""
    return (f'<article class="as-artist" data-item data-tags="{" ".join(tags)}" data-text="{E(name)}" data-reveal>\n'
            f'  <img class="as-artist__photo" src="assets/img/associados/{s}.jpg" alt="" loading="lazy" style="object-position:{r["posicao"]}">\n'
            f'  <div class="as-artist__text"><h3 class="as-artist__name" style="margin:0">{E(name)}</h3></div>{links_div}\n'
            f'</article>'), tags


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "data", "associados.tsv"), encoding="utf-8"), delimiter="\t"))
    os.makedirs(OUT, exist_ok=True)
    keep = set()
    for r in rows:
        dst = os.path.join(OUT, slug(r["nome"]) + ".jpg")
        photo(os.path.join(SRC, r["arquivo_original"]), dst)
        keep.add(os.path.basename(dst))
    for f in glob.glob(os.path.join(OUT, "*")):
        if os.path.basename(f) not in keep:
            os.remove(f)
            print("removed", os.path.basename(f))

    cards, used = [], set()
    for r in rows:
        c, t = card(r)
        cards.append(c)
        used.update(t)

    p = os.path.join(SITE, "associados.html")
    s = open(p, encoding="utf-8").read()
    a = s.index('<div class="artists">') + len('<div class="artists">')
    b = s.index('<div class="join', a)
    s = s[:a] + "".join(cards) + s[b:]
    s = re.sub(r'(<div class="join[^"]*" data-item data-tags=")[^"]*(")', rf'\1{" ".join(sorted(used))}\2', s, count=1)

    chips = '<button type="button" class="as-chip" data-filter="todos" aria-pressed="true">Todos</button>' + "".join(
        f'<button type="button" class="as-chip" data-filter="{k}" aria-pressed="false">{CHIP_LABEL[k]}</button>'
        for k in ("spotify", "instagram", "site") if k in used)
    s = re.sub(r'(<div class="chips" role="group" aria-label="Filtrar por onde ouvir">).*?(</div>)', rf'\g<1>{chips}\2', s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)
    print(len(rows), "associados | filtros:", sorted(used))


if __name__ == "__main__":
    main()
