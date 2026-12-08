# -*- coding: utf-8 -*-
"""Build the CivicLens Integrated Skill Project report from the university template.

Usage:
    python report/build_report.py --out report/Civic_Lens_Project_Report.docx
    python report/build_report.py --pagemap report/pagemap.json --out ...
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

TEMP_LIB = Path(r"C:\Users\DELL\AppData\Local\Temp\opencode\docxlib")
if TEMP_LIB.exists():
    sys.path.insert(0, str(TEMP_LIB))

from docx import Document  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / "Final_Integrated_Project_Report_format.docx"
TITLE = "CivicLens: A Predictive Urban Intelligence Platform for Indore"

sys.path.insert(0, str(BASE))
from content_a import ABSTRACT, BLOCKS_A  # noqa: E402
from content_b import BLOCKS_B  # noqa: E402
from content_c import BLOCKS_C  # noqa: E402

BLOCKS = BLOCKS_A + BLOCKS_B + BLOCKS_C

NAVY = "14507E"
LIGHT = "EAF1F8"
BORDER = "B9C7D6"


# ---------------------------------------------------------------- low level


def set_run(run, size=12, bold=False, italic=False, color=None, font="Times New Roman"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font)


def shade(cell, hex_fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def set_cell_margins(table, top=30, bottom=30, left=75, right=75):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for key, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{key}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tbl_pr.append(mar)


def set_table_borders(table, color=BORDER, size=4):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    tbl_pr.append(borders)


def set_fixed_layout(table, widths_in):
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(int(sum(widths_in) * 1440)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)


def cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    tr_pr.append(node)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    tr_pr.append(node)


def add_outline(paragraph, level):
    p_pr = paragraph._p.get_or_add_pPr()
    outline = OxmlElement("w:outlineLvl")
    outline.set(qn("w:val"), str(level))
    p_pr.append(outline)


def add_field(paragraph, instruction, size=9):
    run = paragraph.add_run()
    set_run(run, size=size, color="44546A")
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)


# ---------------------------------------------------------------- builders


def body_paragraph(doc, text, size=12, space_after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.line_spacing = 1.08
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.widow_control = True
    run = p.add_run(text)
    set_run(run, size=size)
    return p


def chapter_heading(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.page_break_before = True
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(6)
    pf.space_after = Pt(12)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run(run, size=14, bold=True)
    add_outline(p, 0)


def section_heading(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run(run, size=12, bold=True)
    add_outline(p, 1)


def bullet_list(doc, items, numbered=False):
    for index, item in enumerate(items, start=1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.32)
        pf.first_line_indent = Inches(-0.2)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.12
        pf.widow_control = True
        marker = f"{index}." if numbered else "\u2022"
        run = p.add_run(f"{marker}\t{item}")
        set_run(run, size=12)


def formula(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    run = p.add_run(text)
    set_run(run, size=11.5, italic=True)


def table_block(doc, caption, headers, rows, widths, font_size=9):
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    run = cap.add_run(caption)
    set_run(run, size=9, bold=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_fixed_layout(table, widths)
    set_table_borders(table)
    set_cell_margins(table)

    for col, width in enumerate(widths):
        for row in table.rows:
            row.cells[col].width = Inches(width)

    header_row = table.rows[0]
    repeat_header(header_row)
    cant_split(header_row)
    for col, text in enumerate(headers):
        cell = header_row.cells[col]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade(cell, NAVY)
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.line_spacing = 1.0
        run = para.add_run(text)
        set_run(run, size=font_size, bold=True, color="FFFFFF")

    for index, values in enumerate(rows):
        row = table.rows[index + 1]
        cant_split(row)
        for col, text in enumerate(values):
            cell = row.cells[col]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if index % 2 == 1:
                shade(cell, LIGHT)
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.0
            run = para.add_run(str(text))
            set_run(run, size=font_size)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0
    spacer_run = spacer.add_run("")
    set_run(spacer_run, size=4)


def picture_border(shape, color="C3CFDC", width_pt=0.75):
    """Thin hairline so light-background screenshots read as images, not page."""
    sp_pr = shape._inline.graphic.graphicData.pic.spPr
    line = OxmlElement("a:ln")
    line.set("w", str(int(width_pt * 12700)))
    fill = OxmlElement("a:solidFill")
    srgb = OxmlElement("a:srgbClr")
    srgb.set("val", color)
    fill.append(srgb)
    line.append(fill)
    sp_pr.append(line)


def figure(doc, relative, width_in, caption):
    path = BASE / relative
    if not path.exists():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(6)
    pf.space_after = Pt(2)
    pf.keep_with_next = True
    run = p.add_run()
    picture_border(run.add_picture(str(path), width=Inches(width_in)))

    cap = doc.add_paragraph()
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(10)
    cap.paragraph_format.line_spacing = 1.0
    cap_run = cap.add_run(caption)
    set_run(cap_run, size=9, italic=True, color="3B4A5A")


def code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_fixed_layout(table, [6.3])
    set_table_borders(table, color="C9D3DE", size=4)
    set_cell_margins(table, top=80, bottom=80, left=120, right=120)
    cell = table.rows[0].cells[0]
    cell.width = Inches(6.3)
    shade(cell, "F4F6F8")
    cant_split(table.rows[0])
    para = cell.paragraphs[0]
    para.paragraph_format.space_after = Pt(0)
    para.paragraph_format.line_spacing = 1.0
    run = para.add_run(text)
    set_run(run, size=8.5, font="Consolas")

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    spacer.paragraph_format.line_spacing = 1.0


def reference_list(doc, items):
    for index, text in enumerate(items, start=1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.35)
        pf.first_line_indent = Inches(-0.35)
        pf.space_after = Pt(2)
        pf.line_spacing = 1.0
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(f"[{index}]\t{text}")
        set_run(run, size=9.5)


# ---------------------------------------------------------------- document


def replace_title(doc):
    target = None
    for p in doc.paragraphs:
        if "NAME OF THE REPORT" in p.text:
            target = p
            break
    if target is None:
        raise RuntimeError("Title placeholder not found")
    runs = [r for r in target.runs if r.text.strip()]
    if not runs:
        raise RuntimeError("Title placeholder has no runs")
    runs[0].text = TITLE
    for run in runs[1:]:
        run._element.getparent().remove(run._element)
    # Keep the title visually distinct while preserving the template font.
    runs[0].font.size = Pt(15)
    runs[0].font.bold = True


def remove_from_abstract(doc):
    start = None
    for index, p in enumerate(doc.paragraphs):
        if p.text.strip() == "ABSTRACT":
            start = index
            break
    if start is None:
        raise RuntimeError("ABSTRACT paragraph not found")
    for p in doc.paragraphs[start:]:
        p._element.getparent().remove(p._element)
    return start


def start_new_section(doc):
    body = doc.element.body
    sect_pr = body.find(qn("w:sectPr"))
    if sect_pr is None:
        raise RuntimeError("No body section properties found")
    # The template repeats the university header at the top of the Abstract page
    # (paragraphs 81-82). The new section must begin there so that the header
    # travels with the abstract and front matter stays at four pages.
    candidates = [
        index
        for index, p in enumerate(doc.paragraphs)
        if index >= 70 and p.text.strip().startswith("SYMBIOSIS UNIVERSITY")
    ]
    if not candidates:
        raise RuntimeError("Could not locate the abstract page header")
    anchor = doc.paragraphs[min(candidates) - 1]
    p_pr = anchor._p.get_or_add_pPr()
    p_pr.append(copy.deepcopy(sect_pr))


def configure_footer(doc):
    section = doc.sections[-1]
    section.footer.is_linked_to_previous = False
    footer = section.footer
    para = footer.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(4)
    run = para.add_run("Page ")
    set_run(run, size=9, color="44546A")
    add_field(para, "PAGE", size=9)
    run = para.add_run(" of ")
    set_run(run, size=9, color="44546A")
    # SECTIONPAGES counts only the numbered body section, so the front matter
    # is excluded from "Page X of Y".
    add_field(para, "SECTIONPAGES", size=9)

    sect_pr = section._sectPr
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    sect_pr.append(pg_num)


def toc_entries():
    entries = []
    for block in BLOCKS:
        kind = block[0]
        if kind == "chapter":
            title = block[1]
            if title.startswith("CHAPTER "):
                title = "Chapter " + title[len("CHAPTER "):]
            entries.append(("chapter", title))
        elif kind == "h2":
            entries.append(("section", block[1]))
    return entries


def add_toc(doc, pagemap):
    heading = doc.add_paragraph()
    heading.paragraph_format.page_break_before = True
    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.paragraph_format.space_after = Pt(10)
    run = heading.add_run("TABLE OF CONTENTS")
    set_run(run, size=14, bold=True)

    for kind, text in toc_entries():
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(4 if kind == "chapter" else 0)
        pf.space_after = Pt(0)
        pf.line_spacing = 0.98
        pf.tab_stops.add_tab_stop(
            Inches(6.45), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        run = p.add_run(text)
        set_run(run, size=9.5 if kind == "section" else 10, bold=(kind == "chapter"))

        key = text
        if kind == "chapter" and text.startswith("Chapter "):
            key = "CHAPTER " + text[len("Chapter "):]
        page = pagemap.get(key, "")
        run = p.add_run("\t" + str(page))
        set_run(run, size=9.5 if kind == "section" else 10, bold=(kind == "chapter"))


def add_abstract(doc):
    heading = doc.add_paragraph()
    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(12)
    heading.paragraph_format.keep_with_next = True
    run = heading.add_run("ABSTRACT")
    set_run(run, size=12, bold=True)
    add_outline(heading, 0)

    body_paragraph(doc, ABSTRACT, size=12, space_after=10)


def build(out_path: Path, pagemap: dict[str, int]):
    doc = Document(TEMPLATE)
    replace_title(doc)
    remove_from_abstract(doc)
    start_new_section(doc)
    configure_footer(doc)

    add_abstract(doc)
    add_toc(doc, pagemap)

    for block in BLOCKS:
        kind = block[0]
        if kind == "chapter":
            chapter_heading(doc, block[1])
        elif kind == "h2":
            section_heading(doc, block[1])
        elif kind == "p":
            body_paragraph(doc, block[1])
        elif kind == "bullets":
            bullet_list(doc, block[1])
        elif kind == "numbers":
            bullet_list(doc, block[1], numbered=True)
        elif kind == "table":
            _, caption, headers, rows, widths = block[:5]
            font_size = block[5] if len(block) > 5 else 9
            table_block(doc, caption, headers, rows, widths, font_size)
        elif kind == "fig":
            _, relative, width, caption = block
            figure(doc, relative, width, caption)
        elif kind == "formula":
            formula(doc, block[1])
        elif kind == "code":
            code_block(doc, block[1])
        elif kind == "refs":
            reference_list(doc, block[1])
        else:
            raise ValueError(f"Unknown block type: {kind}")

    props = doc.core_properties
    props.title = "CivicLens: A Predictive Urban Intelligence Platform for Indore"
    props.subject = "Integrated Skill Project Report"
    props.author = "Student, School of Computer Science and Information Technology"
    props.comments = "Indore-only predictive urban intelligence platform. Models trained on simulated labels; not validated on real Indore outcomes."
    props.keywords = "CivicLens; Indore; urban intelligence; waterlogging; FastAPI; React; GIS"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"wrote {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(BASE / "Civic_Lens_Project_Report.docx"))
    parser.add_argument("--pagemap", default=None)
    args = parser.parse_args()

    pagemap = {}
    if args.pagemap and Path(args.pagemap).exists():
        pagemap = json.loads(Path(args.pagemap).read_text(encoding="utf-8"))

    build(Path(args.out), pagemap)


if __name__ == "__main__":
    main()
