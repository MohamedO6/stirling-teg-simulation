#!/usr/bin/env python
"""Styling pass for the ATE submission package (formatting ONLY).

Applies the author's standing document standard to manuscript_ate.docx and
cover_letter.docx, in place:

  * Times New Roman everywhere — every run (body, headings, title page,
    tables, captions, footers/page numbers, references), every style, the
    document defaults and the theme fonts; fontTable pruned to TNR.
  * All text black (000000). The ONLY exception: DOI links, which are
    converted to real clickable hyperlinks coloured 0563C1 (standard
    hyperlink blue) and underlined. All other URLs stay black plain text.
  * Unified margins: 2.54 cm on all sides in every section; line spacing
    1.5 (Normal style) in both documents.
  * Polish: centred title-page block; heading hierarchy H1 14 / H2 13 /
    H3 12 pt bold black TNR; tables keep "Table Grid" with bold header
    rows repeated across pages (tblHeader).

No wording, number or scientific content is touched: the visible text of
each document is byte-identical before and after (verified separately by
verify_styling.py).

Usage: python restyle_ate.py [docx ...]   (defaults to the two package files)
"""
import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from lxml import etree

HERE = Path(__file__).resolve().parent
TNR = "Times New Roman"
BLACK = "000000"
DOI_BLUE = "0563C1"
DOI_RE = re.compile(r"https://doi\.org/[^\s()]+")
RT_HYPERLINK = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
)

# CT_RPr child sequence (ECMA-376) — used to insert rFonts/color legally.
RPR_ORDER = [
    "w:rStyle", "w:rFonts", "w:b", "w:bCs", "w:i", "w:iCs", "w:caps",
    "w:smallCaps", "w:strike", "w:dstrike", "w:outline", "w:shadow",
    "w:emboss", "w:imprint", "w:noProof", "w:snapToGrid", "w:vanish",
    "w:webHidden", "w:color", "w:spacing", "w:w", "w:kern", "w:position",
    "w:sz", "w:szCs", "w:highlight", "w:u", "w:effect", "w:bdr", "w:shd",
    "w:fitText", "w:vertAlign", "w:rtl", "w:cs", "w:em", "w:lang",
    "w:eastAsianLayout", "w:specVanish", "w:oMath",
]


def _insert_rpr_child(rpr, el):
    idx = RPR_ORDER.index(el.tag) if el.tag in RPR_ORDER else len(RPR_ORDER)
    for child in rpr:
        cidx = RPR_ORDER.index(child.tag) if child.tag in RPR_ORDER else len(RPR_ORDER)
        if cidx > idx:
            child.addprevious(el)
            return
    rpr.append(el)


def _ensure_rpr_of_run(r):
    rpr = r.find(qn("w:rPr"))
    if rpr is None:
        rpr = etree.SubElement(r, qn("w:rPr"))
        r.remove(rpr)
        r.insert(0, rpr)
    return rpr


def set_rpr_font_color(rpr, color):
    """Force rFonts = Times New Roman (all slots) and an explicit colour."""
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = etree.Element(qn("w:rFonts"))
        _insert_rpr_child(rpr, rf)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(attr), TNR)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(attr)) is not None:
            del rf.attrib[qn(attr)]
    c = rpr.find(qn("w:color"))
    if c is None:
        c = etree.Element(qn("w:color"))
        _insert_rpr_child(rpr, c)
    c.set(qn("w:val"), color)
    for attr in ("w:themeColor", "w:themeShade", "w:themeTint"):
        if c.get(qn(attr)) is not None:
            del c.attrib[qn(attr)]


def set_run(run_el, color):
    set_rpr_font_color(_ensure_rpr_of_run(run_el), color)


def _run_text(r):
    return "".join(t.text or "" for t in r.findall(qn("w:t")))


def _make_run(text, rpr_template, color, underline=False):
    r = etree.Element(qn("w:r"))
    if rpr_template is not None:
        r.append(copy.deepcopy(rpr_template))
    rpr = _ensure_rpr_of_run(r)
    set_rpr_font_color(rpr, color)
    if underline:
        u = rpr.find(qn("w:u"))
        if u is None:
            u = etree.Element(qn("w:u"))
            _insert_rpr_child(rpr, u)
        u.set(qn("w:val"), "single")
    t = etree.SubElement(r, qn("w:t"))
    if text != text.strip():
        t.set(qn("xml:space"), "preserve")
    t.text = text
    return r


def convert_doi_runs(part):
    """Wrap every DOI URL found in a plain run in a real w:hyperlink.

    Returns the number of DOI hyperlinks created. Runs containing anything
    other than rPr + w:t children (fields, drawings, breaks) are skipped.
    """
    body = part._element
    made = 0
    for r in list(body.iter(qn("w:r"))):
        if r.getparent() is None or r.getparent().tag == qn("w:hyperlink"):
            continue
        children = [ch.tag for ch in r]
        if any(tag not in (qn("w:rPr"), qn("w:t")) for tag in children):
            continue
        text = _run_text(r)
        matches = list(DOI_RE.finditer(text))
        if not matches:
            continue
        rpr_template = r.find(qn("w:rPr"))
        parent = r.getparent()
        insert_at = parent.index(r)
        segments = []
        pos = 0
        for m in matches:
            if m.start() > pos:
                segments.append(("text", text[pos:m.start()]))
            segments.append(("doi", m.group(0)))
            pos = m.end()
        if pos < len(text):
            segments.append(("text", text[pos:]))
        new_nodes = []
        for kind, seg in segments:
            if kind == "text":
                new_nodes.append(_make_run(seg, rpr_template, BLACK))
            else:
                rid = part.relate_to(seg, RT_HYPERLINK, is_external=True)
                hl = etree.Element(qn("w:hyperlink"))
                hl.set(qn("r:id"), rid)
                hl.append(_make_run(seg, rpr_template, DOI_BLUE, underline=True))
                new_nodes.append(hl)
                made += 1
        for node in reversed(new_nodes):
            parent.insert(insert_at, node)
        parent.remove(r)
    return made


def style_all_runs(part):
    """TNR + black on every run; DOI-blue inside hyperlinks."""
    root = part._element
    n_black = n_doi = 0
    for r in root.iter(qn("w:r")):
        node = r.getparent()
        in_hl = False
        while node is not None:
            if node.tag == qn("w:hyperlink"):
                in_hl = True
                break
            node = node.getparent()
        if in_hl:
            set_run(r, DOI_BLUE)
            n_doi += 1
        else:
            set_run(r, BLACK)
            n_black += 1
    return n_black, n_doi


def _style_rpr(style_el):
    rpr = style_el.find(qn("w:rPr"))
    if rpr is None:
        rpr = etree.Element(qn("w:rPr"))
        # rPr belongs after name/basedOn/next/link/... but before any
        # tblPr/trPr/tcPr/tblStylePr children.
        anchor = None
        for tag in ("w:tblPr", "w:trPr", "w:tcPr", "w:tblStylePr"):
            anchor = style_el.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(rpr)
        else:
            style_el.append(rpr)
    return rpr


def _set_style_size(style_el, half_points):
    rpr = _style_rpr(style_el)
    sz = rpr.find(qn("w:sz"))
    if sz is None:
        sz = etree.Element(qn("w:sz"))
        _insert_rpr_child(rpr, sz)
    sz.set(qn("w:val"), str(half_points))


def style_styles(doc):
    """Normalise styles.xml: docDefaults + every style TNR; black except
    the Hyperlink character style (0563C1). Heading sizes H1 14/H2 13/H3 12."""
    styles_el = doc.styles.element
    # docDefaults
    defaults = styles_el.find(qn("w:docDefaults"))
    if defaults is not None:
        rpr_default = defaults.find(qn("w:rPrDefault"))
        if rpr_default is not None:
            rpr = rpr_default.find(qn("w:rPr"))
            if rpr is None:
                rpr = etree.SubElement(rpr_default, qn("w:rPr"))
            set_rpr_font_color(rpr, BLACK)
    # ensure a Hyperlink character style exists
    hyperlink_el = None
    for st in styles_el.findall(qn("w:style")):
        if st.get(qn("w:styleId")) == "Hyperlink":
            hyperlink_el = st
    if hyperlink_el is None:
        hyperlink_el = etree.SubElement(styles_el, qn("w:style"))
        hyperlink_el.set(qn("w:type"), "character")
        hyperlink_el.set(qn("w:styleId"), "Hyperlink")
        name = etree.SubElement(hyperlink_el, qn("w:name"))
        name.set(qn("w:val"), "Hyperlink")
        uip = etree.SubElement(hyperlink_el, qn("w:uiPriority"))
        uip.set(qn("w:val"), "99")
        etree.SubElement(hyperlink_el, qn("w:unhideWhenUsed"))
    sizes = {"Heading1": 28, "Heading2": 26, "Heading3": 24, "Title": 36}
    for st in styles_el.findall(qn("w:style")):
        sid = st.get(qn("w:styleId"))
        color = DOI_BLUE if sid == "Hyperlink" else BLACK
        set_rpr_font_color(_style_rpr(st), color)
        if sid in sizes:
            _set_style_size(st, sizes[sid])
        if sid == "Hyperlink":
            rpr = _style_rpr(st)
            u = rpr.find(qn("w:u"))
            if u is None:
                u = etree.Element(qn("w:u"))
                _insert_rpr_child(rpr, u)
            u.set(qn("w:val"), "single")


def style_theme(doc):
    """Point the theme's major/minor Latin fonts at Times New Roman and
    prune fontTable.xml to the single TNR entry."""
    A = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for part in doc.part.package.iter_parts():
        pn = str(part.partname)
        if pn.endswith("theme/theme1.xml"):
            root = etree.fromstring(part.blob)
            for tag in ("a:majorFont", "a:minorFont"):
                for latin in root.iter(f"{{{A}}}{tag.split(':')[1]}"):
                    lat = latin.find(f"{{{A}}}latin")
                    if lat is not None:
                        lat.set("typeface", TNR)
            part._blob = etree.tostring(
                root, xml_declaration=True, encoding="UTF-8", standalone=True
            )
        elif pn.endswith("fontTable.xml"):
            root = etree.fromstring(part.blob)
            tnr_entry = None
            for f in root.findall(qn("w:font")):
                if f.get(qn("w:name")) == TNR:
                    tnr_entry = copy.deepcopy(f)
            for f in list(root.findall(qn("w:font"))):
                root.remove(f)
            if tnr_entry is None:
                tnr_entry = etree.Element(qn("w:font"))
                tnr_entry.set(qn("w:name"), TNR)
                fam = etree.SubElement(tnr_entry, qn("w:family"))
                fam.set(qn("w:val"), "roman")
                pitch = etree.SubElement(tnr_entry, qn("w:pitch"))
                pitch.set(qn("w:val"), "variable")
            root.append(tnr_entry)
            part._blob = etree.tostring(
                root, xml_declaration=True, encoding="UTF-8", standalone=True
            )


def polish_structure(doc, is_manuscript):
    # unified margins + page-number footer already present; enforce margins
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)
    # consistent 1.5 line spacing via the Normal style
    doc.styles["Normal"].paragraph_format.line_spacing = 1.5
    # tables: Table Grid + bold, repeating header rows
    for table in doc.tables:
        try:
            table.style = doc.styles["Table Grid"]
        except Exception:
            pass
        if table.rows:
            tr = table.rows[0]._tr
            trPr = tr.find(qn("w:trPr"))
            if trPr is None:
                trPr = etree.Element(qn("w:trPr"))
                tr.insert(0, trPr)
            if trPr.find(qn("w:tblHeader")) is None:
                etree.SubElement(trPr, qn("w:tblHeader"))
            for cell in table.rows[0].cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
    if is_manuscript:
        # centre the whole title-page block (destination line, title,
        # authors, affiliations, corresponding-author line)
        paras = doc.paragraphs
        end = None
        for i, p in enumerate(paras):
            if "Corresponding author" in p.text:
                end = i
                break
        if end is not None:
            for p in paras[: end + 1]:
                if p.text.strip():
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def process(path):
    doc = Document(str(path))
    is_manuscript = path.name == "manuscript_ate.docx"
    n_doi = convert_doi_runs(doc.part)
    counts = style_all_runs(doc.part)
    # headers / footers of every section
    seen_parts = set()
    for section in doc.sections:
        for hf in (section.header, section.footer):
            part = hf.part
            if part.partname in seen_parts:
                continue
            seen_parts.add(part.partname)
            b, d = style_all_runs(part)
            counts = (counts[0] + b, counts[1] + d)
    style_styles(doc)
    style_theme(doc)
    polish_structure(doc, is_manuscript)
    doc.save(str(path))
    print(f"{path.name}: DOI hyperlinks created={n_doi}, "
          f"runs set black={counts[0]}, runs in DOI links={counts[1]}")


if __name__ == "__main__":
    targets = [Path(p) for p in sys.argv[1:]] or [
        HERE / "manuscript_ate.docx",
        HERE / "cover_letter.docx",
    ]
    for t in targets:
        process(t)
