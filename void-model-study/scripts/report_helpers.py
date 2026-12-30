"""Small helpers for the Word report (python-docx): text, tables, figures."""
import csv
import json

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from common import RESULTS, ROOT, models

S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
P = {k: json.loads((RESULTS / "properties" / f"{k}.json").read_text(encoding="utf-8")) for k in models()
     if (RESULTS / "properties" / f"{k}.json").exists()}
for p in P.values():
    p["ratio"] = p["tau_uni5"] / p["d5"]
with open(RESULTS / "by_model.csv", encoding="utf-8") as fh:
    M = {r["model"]: r for r in csv.DictReader(fh)}
C = S["cold"]
V = {k: v["growth_strain"] for k, v in C["values"].items()}
lab = {k: m["label"] for k, m in models().items()}


def rho(q, o="growth_strain", cold=True):
    return next(c for c in (C if cold else S)["correlations"] if c["property"] == q and c["outcome"] == o)


# ---- helpers ----------------------------------------------------------------
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin = sec.bottom_margin = Cm(2.2)
st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st["Normal"].font.size = Pt(11)
st["Normal"].paragraph_format.space_after = Pt(7)
st["Normal"].paragraph_format.line_spacing = 1.12
for name, size, before, after in (("Title", 22, 0, 4), ("Heading 1", 15, 16, 5), ("Heading 2", 12.5, 11, 3)):
    s = st[name]
    s.font.name = "Calibri"
    s.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        s.element.rPr.rFonts.attrib.pop(qn(a), None)
    s.font.size, s.font.bold, s.font.color.rgb = Pt(size), True, RGBColor(0x1F, 0x3A, 0x5F)
    s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
    s.paragraph_format.keep_with_next = True
b = st["Title"].element.pPr.find(qn("w:pBdr"))
if b is not None:
    st["Title"].element.pPr.remove(b)


def runs(p, text):
    """**bold** and plain text."""
    for i, part in enumerate(text.split("**")):
        if part:
            p.add_run(part).bold = bool(i % 2)
    return p


def para(text, style=None, **k):
    p = runs(doc.add_paragraph(style=style), text)
    if k.get("center"):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def bullets(items, style="List Bullet"):
    for t in items:
        p = para(t, style)
        p.paragraph_format.space_after = Pt(3)


def code(text):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        r = p.add_run(line)
        r.font.name, r.font.size = "Consolas", Pt(9.5)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.left_indent = Cm(0.6)
        shade(p._p.get_or_add_pPr(), "F1F3F5")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def shade(props, color):
    e = OxmlElement("w:shd")
    for a, v in (("val", "clear"), ("color", "auto"), ("fill", color)):
        e.set(qn(f"w:{a}"), v)
    props.append(e)


nfig = ntab = 0


def figure(name, text, width=16.2):
    """name: a figure of the study, or the path of any other picture."""
    global nfig
    nfig += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(3)
    pic = p.add_run().add_picture(str(name if hasattr(name, "suffix") else RESULTS / "figures" / f"{name}.png"), width=Cm(width))
    pic._inline.docPr.set("descr", text.replace("**", ""))
    c = runs(doc.add_paragraph(), f"**Figure {nfig}.** {text}")
    c.paragraph_format.space_after = Pt(11)
    for r in c.runs:
        r.font.size = Pt(9.5)


def table(text, head, rows, widths, size=9.5):
    global ntab
    ntab += 1
    c = runs(doc.add_paragraph(), f"**Table {ntab}.** {text}")
    c.paragraph_format.keep_with_next = True
    c.paragraph_format.space_after = Pt(4)
    for r in c.runs:
        r.font.size = Pt(9.5)
    t = doc.add_table(rows=1 + len(rows), cols=len(head))
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.CENTER, False
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for i, row in enumerate([head] + rows):
        tr = t.rows[i]._tr.get_or_add_trPr()
        e = OxmlElement("w:cantSplit"); tr.append(e)
        if i == 0:
            e = OxmlElement("w:tblHeader"); tr.append(e)
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            q = cell.paragraphs[0]
            q.paragraph_format.space_after = Pt(1)
            q.paragraph_format.space_before = Pt(1)
            q.paragraph_format.line_spacing = 1.0
            q.paragraph_format.keep_with_next = i < len(rows)
            q.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 or len(head) == 2 else WD_ALIGN_PARAGRAPH.CENTER
            r = q.add_run(str(v))
            r.font.size, r.bold = Pt(size), i == 0
            if i == 0:
                shade(cell._tc.get_or_add_tcPr(), "DCE6F1")
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def page_number():
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        e = OxmlElement("w:fldChar" if kind else "w:instrText")
        if kind:
            e.set(qn("w:fldCharType"), kind)
        else:
            e.text = txt
        r._r.append(e)
