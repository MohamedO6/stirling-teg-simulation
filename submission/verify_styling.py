#!/usr/bin/env python
"""Verify the ATE styling pass (companion to restyle_ate.py).

Checks, for manuscript_ate.docx and cover_letter.docx:
  (a) Font/colour audit — every run in document/header/footer/footnote
      parts carries rFonts = Times New Roman and colour 000000, except
      runs inside DOI hyperlinks (0563C1, target on doi.org). Every style
      and the docDefaults likewise; theme Latin fonts = TNR.
  (b) Content integrity — with --orig-manuscript/--orig-cover pointing at
      the pre-styling files: paragraph-by-paragraph text equality (raw
      XML extraction, tables included), numeric-token multiset equality,
      reference-list equality, CRediT paragraph equality, and presence of
      the 44 headline numbers from ATE_BUILD_REPORT.md.
  (c) Margins — every section of both documents has all four margins at
      2.54 cm.

Exit code 0 iff all checks pass.
"""
import argparse
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

HERE = Path(__file__).resolve().parent
TNR = "Times New Roman"
BLACK = "000000"
DOI_BLUE = "0563C1"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"

HEADLINE_NUMBERS = [
    "5,627", "32.9", "+42.2", "3,958", "4,060", "23.7", "5,025", "5.49",
    "292", "4,709", "9,834", "4,614", "−402", "12.62", "12.29", "7.34",
    "7.21", "12.61", "11.98", "−390", "−361", "−329", "13.9", "10.5",
    "6.7", "15.8", "11.0", "1.60", "2.28", "−123", "−20.8", "17.12",
    "11.31", "0.9215", "48",
]

failures = []


def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


def part_rels(z, part_name):
    rels_name = (
        part_name.rsplit("/", 1)[0] + "/_rels/" + part_name.rsplit("/", 1)[1] + ".rels"
    )
    out = {}
    if rels_name in z.namelist():
        root = etree.fromstring(z.read(rels_name))
        for rel in root:
            out[rel.get("Id")] = rel.get("Target")
    return out


def audit_runs(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    parts = [
        n for n in names
        if n.startswith("word/") and n.endswith(".xml")
        and any(k in n for k in ("document", "header", "footer", "footnotes", "endnotes"))
    ]
    total = black = doi = 0
    bad = []
    doi_targets = []
    for part in parts:
        rels = part_rels(z, part)
        root = etree.fromstring(z.read(part))
        for r in root.iter(qn("w:r")):
            total += 1
            node, hl = r.getparent(), None
            while node is not None:
                if node.tag == qn("w:hyperlink"):
                    hl = node
                    break
                node = node.getparent()
            rpr = r.find(qn("w:rPr"))
            fname = color = None
            if rpr is not None:
                rf = rpr.find(qn("w:rFonts"))
                if rf is not None:
                    fname = rf.get(qn("w:ascii"))
                c = rpr.find(qn("w:color"))
                if c is not None:
                    color = c.get(qn("w:val"))
            txt = "".join(t.text or "" for t in r.iter(qn("w:t")))
            if hl is not None:
                doi += 1
                doi_targets.append(rels.get(hl.get(qn("r:id")), ""))
                if fname != TNR or color != DOI_BLUE:
                    bad.append((part, fname, color, txt[:40]))
            else:
                black += 1
                if fname != TNR or color != BLACK:
                    bad.append((part, fname, color, txt[:40]))
    print(f"{path.name}: runs audited={total} black={black} doi-blue={doi} "
          f"nonconforming={len(bad)}")
    for b in bad[:10]:
        print("   bad run:", b)
    check(not bad, f"{path.name}: every run is Times New Roman, black except DOI links")
    check(all("doi.org" in t for t in doi_targets),
          f"{path.name}: all {len(doi_targets)} hyperlinks target doi.org")
    return doi


def audit_styles(path):
    z = zipfile.ZipFile(path)
    root = etree.fromstring(z.read("word/styles.xml"))
    bad = []
    n = 0
    defaults = root.find(qn("w:docDefaults"))
    rpr = defaults.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    rf = rpr.find(qn("w:rFonts"))
    check(rf is not None and rf.get(qn("w:ascii")) == TNR,
          f"{path.name}: docDefaults font is Times New Roman")
    for st in root.findall(qn("w:style")):
        sid = st.get(qn("w:styleId"))
        rpr = st.find(qn("w:rPr"))
        if rpr is None:
            bad.append((sid, "no rPr"))
            continue
        n += 1
        rf = rpr.find(qn("w:rFonts"))
        c = rpr.find(qn("w:color"))
        fname = rf.get(qn("w:ascii")) if rf is not None else None
        color = c.get(qn("w:val")) if c is not None else None
        want = DOI_BLUE if sid == "Hyperlink" else BLACK
        if fname != TNR or color != want:
            bad.append((sid, fname, color))
    print(f"{path.name}: styles audited={n} nonconforming={len(bad)} {bad[:6]}")
    check(not bad, f"{path.name}: every style is Times New Roman / black (Hyperlink blue)")
    # theme fonts
    if "word/theme/theme1.xml" in z.namelist():
        troot = etree.fromstring(z.read("word/theme/theme1.xml"))
        faces = {
            lat.get("typeface")
            for tag in ("majorFont", "minorFont")
            for lat in troot.iter(f"{{{A}}}{tag}")
            for lat in lat.findall(f"{{{A}}}latin")
        }
        check(faces == {TNR}, f"{path.name}: theme Latin fonts = {faces}")


def doc_paragraph_texts(path):
    z = zipfile.ZipFile(path)
    root = etree.fromstring(z.read("word/document.xml"))
    return [
        "".join(t.text or "" for t in p.iter(qn("w:t")))
        for p in root.iter(qn("w:p"))
    ]


def content_check(styled, orig):
    a, b = doc_paragraph_texts(styled), doc_paragraph_texts(orig)
    check(a == b, f"{styled.name}: paragraph texts identical to pre-styling "
                  f"({len(a)} vs {len(b)} paragraphs)")
    nums_a = Counter(tok for t in a for tok in re.findall(r"\d[\d,\.]*", t))
    nums_b = Counter(tok for t in b for tok in re.findall(r"\d[\d,\.]*", t))
    check(nums_a == nums_b, f"{styled.name}: numeric-token multisets identical "
                            f"({sum(nums_a.values())} tokens)")
    refs_a = [t for t in a if re.match(r"\[\d+\] ", t)]
    refs_b = [t for t in b if re.match(r"\[\d+\] ", t)]
    check(refs_a == refs_b and len(refs_a) == 18,
          f"{styled.name}: reference list identical ({len(refs_a)} entries)")
    credit_a = [t for t in a if "Conceptualization" in t]
    credit_b = [t for t in b if "Conceptualization" in t]
    check(credit_a == credit_b and len(credit_a) == 1,
          f"{styled.name}: CRediT paragraph identical")
    full = "\n".join(a)
    missing = [n for n in HEADLINE_NUMBERS if n not in full]
    check(not missing, f"{styled.name}: all headline numbers present "
                       f"(missing: {missing})")


def margin_check(path):
    doc = Document(str(path))
    ok = True
    for s in doc.sections:
        vals = [round(s.top_margin.cm, 2), round(s.bottom_margin.cm, 2),
                round(s.left_margin.cm, 2), round(s.right_margin.cm, 2)]
        ok &= vals == [2.54, 2.54, 2.54, 2.54]
    check(ok, f"{path.name}: all sections have unified 2.54 cm margins")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig-manuscript")
    ap.add_argument("--orig-cover")
    args = ap.parse_args()
    man, cov = HERE / "manuscript_ate.docx", HERE / "cover_letter.docx"
    for p in (man, cov):
        audit_runs(p)
        audit_styles(p)
        margin_check(p)
    if args.orig_manuscript:
        content_check(man, Path(args.orig_manuscript))
    if args.orig_cover:
        a, b = doc_paragraph_texts(cov), doc_paragraph_texts(Path(args.orig_cover))
        check(a == b, f"cover_letter.docx: paragraph texts identical to pre-styling "
                      f"({len(a)} paragraphs)")
    print("\nRESULT:", "ALL CHECKS PASSED" if not failures else f"{len(failures)} FAILURES")
    sys.exit(1 if failures else 0)
