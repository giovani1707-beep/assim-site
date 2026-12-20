"""Regulamento de distribuição (PDF table: ARTIGO | ASSUNTO | DESCRIÇÃO, then Anexo I) -> blocks."""
import re
import pymupdf
import doctext as D


def lines_of(pdf):
    """[(page, y, [(x0, x1, word)])] without the running header and page numbers."""
    out = []
    doc = pymupdf.open(pdf)
    for pn, page in enumerate(doc):
        rows = {}
        for w in page.get_text("words"):
            x0, y0, x1, y1, t = w[:5]
            key = round((y0 + y1) / 2 / 3)
            rows.setdefault(key, []).append((x0, x1, t))
        for key in sorted(rows):
            ws = sorted(rows[key])
            txt = " ".join(w[2] for w in ws)
            if txt == "REGULAMENTO DE DISTRIBUIÇÃO - ASSIM" or re.fullmatch(r"\d{1,2}", txt):
                continue
            out.append((pn, key * 3, ws))
    return out


def as_text(ws, base):
    """Words of one line as a text line with indentation (1 space ~ 4pt)."""
    s, end = "", None
    for x0, x1, t in ws:
        if end is None:
            s = " " * max(0, int((x0 - base) / 4)) + t
        else:
            s += " " + t
        end = x1
    return s


def parse(pdf):
    L = lines_of(pdf)
    intro, rows, anexo = [], [], []
    mode = "intro"
    last_y = None
    for pn, y, ws in L:
        txt = " ".join(w[2] for w in ws)
        if mode == "intro":
            if txt.startswith("ARTIGO ASSUNTO DESCRIÇÃO"):
                mode = "table"
                last_y = None
                continue
            if last_y is not None and y - last_y > 18:
                intro.append("")
            intro.append(txt)
            last_y = y
            continue
        if mode == "table":
            if txt == "Anexo I":
                mode = "anexo"
                last_y = None
                anexo.append(txt)
                continue
            art = [w for w in ws if w[0] < 60]
            sub = [w for w in ws if 60 <= w[0] < 195]
            desc = [w for w in ws if w[0] >= 195]
            if art and re.fullmatch(r"\d+º?", art[0][2]):
                rows.append({"n": " ".join(w[2] for w in art), "assunto": [], "desc": []})
                last_y = None
            if sub:
                rows[-1]["assunto"].append(" ".join(w[2] for w in sub))
            if desc:
                if last_y is not None and y - last_y > 16 + (300 if pn else 0) and False:
                    rows[-1]["desc"].append("")
                rows[-1]["desc"].append(as_text(desc, 200))
            last_y = y
            continue
        # anexo
        if last_y is not None and y - last_y > 22:
            anexo.append("")
        anexo.append(as_text(ws, 85))
        last_y = y
    return intro, rows, anexo
