"""Turn the text of a legal PDF (pdftotext -layout) into structured blocks, without changing words.

Blocks: ("chapter", "CAPÍTULO I", title) / ("sub", text) / ("p", text, level).
level 0 = article or paragraph, 1 = inciso (I., II.), 2 = alínea (a., b.) or bullet.
`words(text)` gives the word sequence used to check that nothing was lost.
"""
import html, re, subprocess

ROMAN = r"(?:X{0,3})(?:IX|IV|V?I{0,3})"
RE_ROMAN = re.compile(r"^\s*(" + ROMAN + r")\s*[\.\)–-]\s+\S")
RE_ALPHA = re.compile(r"^\s*[a-z]\s*[\.\)]\s+\S")
RE_BULLET = re.compile(r"^\s*[•▪●]\s*")
RE_START = re.compile(r"^\s*(Artigo|Art\.|§|Parágrafo|Inciso)\b")
RE_SUB = re.compile(r"^(Da|Das|Do|Dos|Deveres|Direitos)\s")


def layout_text(pdf):
    return subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout


def clean_lines(text, header_patterns):
    out = []
    for l in text.replace("\f", "\n").split("\n"):
        s = l.strip()
        if re.fullmatch(r"\d{1,3}", s):
            continue
        if any(re.search(p, s) for p in header_patterns):
            continue
        out.append(l.rstrip())
    return out


def join(a, b):
    if not a:
        return b
    if re.search(r"[A-Za-zÀ-ÿ]-$", a) and b[:1].islower():
        return a + b          # hyphenated word split over two lines: keep the hyphen (e-mail, representá-las)
    return a + " " + b


def indent(l):
    return len(l) - len(l.lstrip())


def blocks(lines):
    res, cur = [], None
    i, n = 0, len(lines)

    def flush():
        nonlocal cur
        if cur:
            res.append(cur)
        cur = None

    prev_blank = True
    while i < n:
        l = lines[i]
        s = l.strip()
        if not s:
            flush()
            prev_blank = True
            i += 1
            continue
        if re.match(r"^CAPÍTULO\s+[IVXL]+$", s):
            flush()
            title, j = [], i + 1
            while j < n and not lines[j].strip():
                j += 1
            while j < n and lines[j].strip() and not RE_START.match(lines[j]):
                title.append(lines[j].strip())
                j += 1
            res.append(("chapter", s, " ".join(title)))
            i = j
            prev_blank = True
            continue
        ends_prev = cur is None or re.search(r"[\.;:]$", cur[1])
        if (indent(l) >= 7 and RE_SUB.match(s) and not re.search(r"[,;]$", s) and (prev_blank or ends_prev)
                and len(s) < 90):
            flush()
            text, j = s, i + 1
            # heading continues on the next lines (centred, maybe after one blank line)
            while j < n:
                k = j
                if not lines[k].strip() and re.search(r"\b(da|de|do|e)$", text):
                    k += 1
                if k < n and lines[k].strip() and indent(lines[k]) >= 7 and not RE_START.match(lines[k]) \
                        and not RE_ROMAN.match(lines[k]) and not RE_ALPHA.match(lines[k]) and len(lines[k].strip()) < 90 \
                        and (re.search(r"\b(da|de|do|e)$", text) or lines[k].strip()[:1].isupper()) and not lines[k].strip().startswith("Artigo"):
                    if not lines[j].strip() or re.search(r"\b(da|de|do|e)$", text) or indent(lines[k]) >= 15:
                        text = text + " " + lines[k].strip()
                        j = k + 1
                        continue
                break
            res.append(("sub", text))
            i = j
            prev_blank = False
            continue
        new, level = False, None
        if RE_START.match(l):
            new, level = True, 0
        elif RE_ROMAN.match(l) and RE_ROMAN.match(l).group(1):
            new, level = True, 1
        elif RE_ALPHA.match(l):
            new, level = True, 2
        elif RE_BULLET.match(l):
            new, level = True, 2
        if new or cur is None:
            flush()
            cur = ("p", s, level if level is not None else 0)
        else:
            cur = (cur[0], join(cur[1], s), cur[2])
        prev_blank = False
        i += 1
    flush()
    return res


def words(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    return re.findall(r"[0-9A-Za-zÀ-ÿº°ª]+", text)


E = html.escape
LEAD = re.compile(r"^((?:Artigo|Art\.)\s*\.?\s*\d+\s*[º°]?\s*[:\.\-–]?|§\s*(?:\d+\s*[º°]?|único)\s*[:\.\-–]?|Parágrafo\s+(?:único|\d+\s*[º°]?)\s*[:\.\-–]?|Inciso\s+[IVXL]+\s*\)?)")


def to_html(bl, slugify):
    out, toc = [], []
    for b in bl:
        if b[0] == "chapter":
            sid = slugify(b[1])
            toc.append((sid, "Capítulo " + b[1].split(None, 1)[1].upper() + " · " + b[2].capitalize()))
            out.append(f'<h2 class="doc__h" id="{sid}">{E(b[1])}<span class="doc__hsub">{E(b[2])}</span></h2>')
        elif b[0] == "sub":
            out.append(f'<h3 class="doc__h3">{E(b[1])}</h3>')
        else:
            t = E(b[1])
            m = LEAD.match(b[1])
            if m and b[2] == 0:
                t = f"<b>{E(m.group(1))}</b>{E(b[1][m.end():])}"
            cls = f' class="doc__item doc__item--{b[2]}"' if b[2] else ""
            out.append(f"<p{cls}>{t}</p>")
    return "\n".join(out), toc
