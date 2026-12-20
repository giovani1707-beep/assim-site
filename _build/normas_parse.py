"""Turn the PDF-pasted 'Normas Gerais de Cadastro' text into structured blocks."""
import json, os, re

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

SECTIONS = ["OBRAS", "FONOGRAMAS", "NORMAS GERAIS - OBRAS e FONOGRAMAS",
            "PRINCÍPIOS GERAIS PARA LIBERAÇÃO DE CRÉDITO RETIDO DE OBRA OU FONOGRAMA", "Disposições Gerais"]


def load_text(name, start, stop):
    b = json.load(open(f"{SRC}/{name}.json", encoding="utf-8"))
    i = next(k for k, x in enumerate(b) if start in x[1])
    out = []
    for t, x in b[i + 1:]:
        if stop and x.startswith(stop):
            break
        out.append(x)
    return out


def normas():
    paras = load_text("normasgeraisdecadastro", "Normas Gerais de Cadastro", "ASSIM - Associação")
    text = " ".join(paras)
    text = re.sub(r"\s+", " ", text).replace("​", "").strip()
    text = text.replace(" . ●", " ●")
    # markers
    marks = []
    for s in SECTIONS:
        for m in re.finditer(re.escape(s) + r"(?=\s)", text):
            if s == "OBRAS" and text[max(0, m.start() - 3):m.start()].strip().endswith("-"):
                continue
            if s == "OBRAS" and m.start() > 5 and text[m.start() - 2:m.start()].strip() == "":
                pass
            marks.append((m.start(), "sec", s, m.end()))
    for m in re.finditer(r"● ([A-ZÁÉÍÓÚÂÊÔÃÕÇ/ ()\-]+?)(?= \d{1,2}\.)", text):
        marks.append((m.start(), "sub", m.group(1).strip(), m.end()))
    for m in re.finditer(r"(?<![\d,])(\d{1,2})\.\s?(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])", text):
        marks.append((m.start(), "item", m.group(1), m.end()))
    for m in re.finditer(r"(?<=\s)([a-e])\.\s(?=\S)", text):
        marks.append((m.start(), "sub_item", m.group(1), m.end()))
    for m in re.finditer(r"Tratamentos em Exceção:", text):
        marks.append((m.start(), "exc", "", m.end()))
    for m in re.finditer(r"(?<= )ORIGINAL COM PARCERIA(?= 17\.)", text):
        marks.append((m.start(), "sub", "ORIGINAL COM PARCERIA", m.end()))
    for m in re.finditer(r"● (?=[A-ZÁÉÍÓÚ][a-záéíóúãõç ])", text):
        marks.append((m.start(), "bullet", "", m.end()))
    for m in re.finditer(r"(?<=\s)(V - |a\)|b\))", text):
        pass
    marks.sort()
    # drop markers nested inside a section title / sub title span
    clean, last_end = [], -1
    for mk in marks:
        if mk[0] < last_end:
            continue
        clean.append(mk)
        if mk[1] in ("sec", "sub"):
            last_end = mk[3]
    blocks = []
    for k, (pos, kind, label, end) in enumerate(clean):
        nxt = clean[k + 1][0] if k + 1 < len(clean) else len(text)
        body = text[end:nxt].strip()
        blocks.append([kind, label, body])
    return blocks


def render(blocks):
    """HTML for the normas page; returns (html, toc)."""
    import html as H
    out, toc, sec_n = [], [], 0
    state = {"ol": False, "sub": False, "ul": False}

    def close(level="all"):
        if state["sub"]:
            out.append("</ol></li>"); state["sub"] = False
        elif state["ol"]:
            out.append("</li>")
        if state["ol"]:
            out.append("</ol>"); state["ol"] = False
        if state["ul"]:
            out.append("</ul></div>"); state["ul"] = False

    pending_li = False
    for kind, label, body in blocks:
        b = H.escape(body)
        if kind == "sec":
            close()
            if pending_li: pending_li = False
            if sec_n: out.append("</section>")
            sec_n += 1
            sid = ["obras", "fonogramas", "gerais", "retidos", "disposicoes"][min(sec_n - 1, 4)]
            title = {"OBRAS": "Obras", "FONOGRAMAS": "Fonogramas", "NORMAS GERAIS - OBRAS e FONOGRAMAS": "Normas gerais: obras e fonogramas",
                     "PRINCÍPIOS GERAIS PARA LIBERAÇÃO DE CRÉDITO RETIDO DE OBRA OU FONOGRAMA": "Liberação de crédito retido",
                     "Disposições Gerais": "Disposições gerais"}.get(label, label)
            toc.append((sid, title))
            out.append(f'<section class="norma" id="{sid}"><h2 class="h2">{title}</h2>')
            if b:
                b = b.replace(" V - ", "<br><br>V - ").replace(" a) ", "<br>a) ").replace(" b) ", "<br>b) ")
                out.append(f'<p class="body">{b}</p>')
        elif kind == "sub":
            close()
            out.append(f'<h3 class="norma__sub">{H.escape(label.capitalize())}</h3>')
        elif kind == "item":
            if state["sub"]:
                out.append("</ol></li>"); state["sub"] = False
            elif state["ol"]:
                out.append("</li>")
            if state["ul"]:
                out.append("</ul></div>"); state["ul"] = False
            if not state["ol"]:
                out.append(f'<ol class="norma__list" start="{label}">'); state["ol"] = True
            out.append(f'<li value="{label}">{b}')
        elif kind == "sub_item":
            if not state["sub"]:
                out.append('<ol class="norma__sublist" type="a">'); state["sub"] = True
            out.append(f"<li>{b}</li>")
        elif kind == "exc":
            if state["sub"]:
                out.append("</ol></li>"); state["sub"] = False
            elif state["ol"]:
                out.append("</li>")
            if state["ol"]:
                out.append("</ol>"); state["ol"] = False
            out.append('<div class="norma__exc"><span class="as-chip as-chip--tag" style="color:var(--blue-900)">Tratamentos em exceção</span><ul>'); state["ul"] = True
        elif kind == "bullet":
            if not state["ul"]:
                if state["sub"]:
                    out.append("</ol></li>"); state["sub"] = False
                elif state["ol"]:
                    out.append("</li>")
                if state["ol"]:
                    out.append("</ol>"); state["ol"] = False
                out.append('<div class="norma__exc"><ul>'); state["ul"] = True
            out.append(f"<li>{b}</li>")
    if state["sub"]:
        out.append("</ol></li>")
    elif state["ol"]:
        out.append("</li>")
    if state["ol"]:
        out.append("</ol>")
    if state["ul"]:
        out.append("</ul></div>")
    out.append("</section>")
    return "".join(out), toc


if __name__ == "__main__":
    for b in normas():
        print(b[0], "|", b[1], "|", b[2][:90])
