"""Reusable python-docx helpers for the Qingchuan Mall course report."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BRAND = RGBColor(0x1F, 0x5C, 0x4A)
BRAND_DEEP = RGBColor(0x14, 0x3A, 0x30)
ACCENT = RGBColor(0xC5, 0x80, 0x50)
INK = RGBColor(0x26, 0x33, 0x2C)
MUTED = RGBColor(0x70, 0x7B, 0x74)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY_GRAY = RGBColor(0x3D, 0x4A, 0x42)

CONTENT_WIDTH_CM = 15.8


def set_run_font(run, ascii_font="Times New Roman", east_font="宋体", size=None, bold=None, color=None, italic=None):
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_style_fonts(style, ascii_font, east_font):
    style.font.name = ascii_font
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_font)


def add_paragraph_border(paragraph, color="C8D8D1", sz="6", space="3", edges=("bottom",)):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    for edge in edges:
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), sz)
        element.set(qn("w:space"), space)
        element.set(qn("w:color"), color)
        pbdr.append(element)


def shade_cell(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = tcpr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcpr.append(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)


def shade_paragraph(paragraph, fill):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def set_table_borders(table, color="D8D2C7", size="4", none=False):
    tblpr = table._tbl.tblPr
    borders = tblpr.find(qn("w:tblBorders"))
    if borders is not None:
        tblpr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        if none:
            element.set(qn("w:val"), "nil")
        else:
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), size)
            element.set(qn("w:space"), "0")
            element.set(qn("w:color"), color)
        borders.append(element)
    tblpr.append(borders)


def set_cell_margins(table, top=60, bottom=60, left=90, right=90):
    tblpr = table._tbl.tblPr
    margins = OxmlElement("w:tblCellMar")
    for name, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        element = OxmlElement(f"w:{name}")
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")
        margins.append(element)
    tblpr.append(margins)


def mark_header_row(row):
    trpr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    trpr.append(header)
    cant_split = OxmlElement("w:cantSplit")
    cant_split.set(qn("w:val"), "true")
    trpr.append(cant_split)


def set_repeat_table_header(row):
    mark_header_row(row)


def setup_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.7)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.4)
    section.footer_distance = Cm(1.4)
    section.different_first_page_header_footer = True

    styles = doc.styles
    normal = styles["Normal"]
    set_style_fonts(normal, "Times New Roman", "宋体")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x22, 0x2B, 0x26)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Pt(21)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    h1 = styles["Heading 1"]
    set_style_fonts(h1, "Arial", "黑体")
    h1.font.size = Pt(18)
    h1.font.bold = True
    h1.font.color.rgb = BRAND_DEEP
    h1.paragraph_format.space_before = Pt(4)
    h1.paragraph_format.space_after = Pt(14)
    h1.paragraph_format.line_spacing = 1.25
    h1.paragraph_format.first_line_indent = Pt(0)
    h1.paragraph_format.keep_with_next = True

    h2 = styles["Heading 2"]
    set_style_fonts(h2, "Arial", "黑体")
    h2.font.size = Pt(13.5)
    h2.font.bold = True
    h2.font.color.rgb = INK
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.3
    h2.paragraph_format.first_line_indent = Pt(0)
    h2.paragraph_format.keep_with_next = True

    h3 = styles["Heading 3"]
    set_style_fonts(h3, "Arial", "黑体")
    h3.font.size = Pt(11.5)
    h3.font.bold = True
    h3.font.color.rgb = BRAND
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.3
    h3.paragraph_format.first_line_indent = Pt(0)
    h3.paragraph_format.keep_with_next = True

    doc.core_properties.title = "晴川优品电商系统课程设计报告"
    doc.core_properties.subject = "基于 Vue 3、Flask 与 MySQL 的电商系统设计与实现"
    doc.core_properties.author = "课程设计"
    doc.core_properties.keywords = "Vue 3; Flask; MySQL; JWT; 电商系统; 课程设计"

    add_header_footer(section)
    return doc


def add_page_field(paragraph, instruction="PAGE"):
    run_begin = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_value = paragraph.add_run("1")

    run_end = paragraph.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)

    for run in (run_begin, run_instr, run_sep, run_value, run_end):
        set_run_font(run, size=9, color=MUTED)


def add_header_footer(section):
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.text = ""
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT)
    left = p.add_run("晴川优品电商系统课程设计报告")
    set_run_font(left, size=9, color=MUTED)
    p.add_run("\t")
    right = p.add_run("课程设计报告")
    set_run_font(right, size=9, color=MUTED)
    add_paragraph_border(p, color="DCD6CB", sz="4", space="4")

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.first_line_indent = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    prefix = fp.add_run("第 ")
    set_run_font(prefix, size=9, color=MUTED)
    add_page_field(fp, "PAGE")
    suffix = fp.add_run(" 页")
    set_run_font(suffix, size=9, color=MUTED)


def add_cover(doc):
    # Top dark-green band built as a borderless table so the shading spans the content width.
    band = doc.add_table(rows=1, cols=2)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    band.autofit = False
    set_table_borders(band, none=True)
    for cell, width in zip(band.rows[0].cells, (8.6, 7.2)):
        cell.width = Cm(width)
        shade_cell(cell, "143A30")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.0
    left_p = band.rows[0].cells[0].paragraphs[0]
    left_run = left_p.add_run("QINGCHUAN SELECT")
    set_run_font(left_run, ascii_font="Arial", east_font="Arial", size=10, bold=True, color=WHITE)
    right_p = band.rows[0].cells[1].paragraphs[0]
    right_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    right_run = right_p.add_run("课程设计报告 · 2026")
    set_run_font(right_run, size=10, color=RGBColor(0xE8, 0xDF, 0xCF))

    for _ in range(4):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run("")
        set_run_font(run, size=10)

    eyebrow = doc.add_paragraph()
    eyebrow.alignment = WD_ALIGN_PARAGRAPH.CENTER
    eyebrow.paragraph_format.first_line_indent = Pt(0)
    eyebrow.paragraph_format.space_after = Pt(8)
    run = eyebrow.add_run("E-COMMERCE SYSTEM DESIGN & IMPLEMENTATION")
    set_run_font(run, ascii_font="Arial", east_font="Arial", size=10, bold=True, color=ACCENT)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.first_line_indent = Pt(0)
    title.paragraph_format.space_after = Pt(8)
    run = title.add_run("晴川优品电商系统")
    set_run_font(run, ascii_font="Arial", east_font="黑体", size=30, bold=True, color=BRAND_DEEP)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.first_line_indent = Pt(0)
    subtitle.paragraph_format.space_after = Pt(10)
    run = subtitle.add_run("——基于 Vue 3、Flask 与 MySQL 的电商系统设计与实现")
    set_run_font(run, east_font="宋体", size=14.5, color=INK)

    rule = doc.add_paragraph()
    rule.paragraph_format.first_line_indent = Pt(0)
    rule.paragraph_format.space_after = Pt(26)
    add_paragraph_border(rule, color="C8A27E", sz="12", space="2")

    info_rows = [
        ("课程名称", "______________________"),
        ("学院 / 专业", "______________________"),
        ("班级", "______________________"),
        ("姓名", "______________________"),
        ("学号", "______________________"),
        ("指导教师", "______________________"),
    ]
    for label, value in info_rows:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Cm(3.1)
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(10)
        label_run = p.add_run(label + "：")
        set_run_font(label_run, east_font="黑体", size=11.5, color=BODY_GRAY)
        value_run = p.add_run(value)
        set_run_font(value_run, size=11.5, color=BODY_GRAY)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.first_line_indent = Pt(0)
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.space_before = Pt(0)
    run = spacer.add_run("")
    set_run_font(run, size=10)

    date = doc.add_paragraph()
    date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date.paragraph_format.first_line_indent = Pt(0)
    date.paragraph_format.space_before = Pt(40)
    date.paragraph_format.space_after = Pt(0)
    run = date.add_run("2026 年 12 月")
    set_run_font(run, east_font="黑体", size=12, color=BODY_GRAY)


def h1(doc, text):
    return doc.add_paragraph(text, style="Heading 1")


def h2(doc, text):
    return doc.add_paragraph(text, style="Heading 2")


def h3(doc, text):
    return doc.add_paragraph(text, style="Heading 3")


def body(doc, text, lead=None, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, space_after=0, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.first_line_indent = Pt(21) if indent else Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if lead:
        run = p.add_run(lead)
        set_run_font(run, size=size, bold=True, color=color or INK)
    run = p.add_run(text)
    set_run_font(run, size=size, color=color)
    return p


def bullet(doc, text, lead=None, level=0, size=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Pt(21 + 18 * level)
    p.paragraph_format.first_line_indent = Pt(-10.5)
    p.paragraph_format.space_after = Pt(2)
    mark = p.add_run("• ")
    set_run_font(mark, size=size, color=BRAND)
    if lead:
        run = p.add_run(lead)
        set_run_font(run, size=size, bold=True)
    run = p.add_run(text)
    set_run_font(run, size=size)
    return p


def step(doc, number, text, lead=None, size=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.first_line_indent = Pt(-21)
    p.paragraph_format.space_after = Pt(2)
    marker = p.add_run(f"{number}. ")
    set_run_font(marker, size=size, bold=True, color=BRAND)
    if lead:
        run = p.add_run(lead)
        set_run_font(run, size=size, bold=True)
    run = p.add_run(text)
    set_run_font(run, size=size)
    return p


def add_table_caption(doc, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(caption)
    set_run_font(run, east_font="宋体", size=9, bold=True, color=BODY_GRAY)


def add_table(doc, caption, headers, rows, widths, header_bg="EAF1ED", font_size=9, center_cols=None):
    center_cols = set(center_cols or [])
    add_table_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color="D9D2C6", size="4")
    set_cell_margins(table)
    header_cells = table.rows[0].cells
    mark_header_row(table.rows[0])
    for index, header in enumerate(headers):
        cell = header_cells[index]
        cell.width = Cm(widths[index])
        shade_cell(cell, header_bg)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(str(header))
        set_run_font(run, size=font_size, bold=True, color=BRAND_DEEP)

    for row_data in rows:
        row = table.add_row()
        trpr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        cant_split.set(qn("w:val"), "true")
        trpr.append(cant_split)
        for index, value in enumerate(row_data):
            cell = row.cells[index]
            cell.width = Cm(widths[index])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if index in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            lines = str(value).split("\n")
            for line_index, line_text in enumerate(lines):
                if line_index:
                    p.add_run().add_break()
                run = p.add_run(line_text)
                set_run_font(run, size=font_size, color=BODY_GRAY)
    # Keep a bit of space after each table.
    spacer = doc.add_paragraph()
    spacer.paragraph_format.first_line_indent = Pt(0)
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    spacer.paragraph_format.space_before = Pt(0)
    spacer_run = spacer.add_run("")
    set_run_font(spacer_run, size=4)
    return table


def add_figure(doc, path, caption, width_cm=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Pt(0)
    cap.paragraph_format.space_after = Pt(8)
    cap_run = cap.add_run(caption)
    set_run_font(cap_run, east_font="宋体", size=9, color=MUTED)
    return p


def add_code(doc, caption, code_lines):
    if caption:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(caption)
        set_run_font(run, east_font="宋体", size=9, bold=True, color=BODY_GRAY)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, none=True)
    cell = table.rows[0].cells[0]
    cell.width = Cm(CONTENT_WIDTH_CM)
    shade_cell(cell, "F7F4EE")
    set_cell_margins(table, top=100, bottom=100, left=140, right=120)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    for index, line in enumerate(code_lines):
        if index:
            p.add_run().add_break()
        run = p.add_run(line)
        set_run_font(run, ascii_font="Courier New", east_font="宋体", size=8.2, color=RGBColor(0x33, 0x3E, 0x38))
    spacer = doc.add_paragraph()
    spacer.paragraph_format.first_line_indent = Pt(0)
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    spacer.add_run("")
    return table


def add_toc(doc, outline, page_map):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.first_line_indent = Pt(0)
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(14)
    run = title.add_run("目  录")
    set_run_font(run, ascii_font="Arial", east_font="黑体", size=18, bold=True, color=BRAND_DEEP)

    for heading, level in outline:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.space_before = Pt(0)
        if level == 1:
            p.paragraph_format.left_indent = Pt(0)
        else:
            p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.tab_stops.add_tab_stop(
            Cm(CONTENT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        run = p.add_run(heading)
        if level == 1:
            set_run_font(run, ascii_font="Arial", east_font="黑体", size=10.5, bold=True, color=INK)
        else:
            set_run_font(run, east_font="宋体", size=10.5, color=BODY_GRAY)
        tab_run = p.add_run("\t")
        set_run_font(tab_run, size=10.5, color=BODY_GRAY)
        page_run = p.add_run(str(page_map.get(heading, "00")))
        if level == 1:
            set_run_font(page_run, ascii_font="Arial", east_font="黑体", size=10.5, bold=True, color=INK)
        else:
            set_run_font(page_run, east_font="宋体", size=10.5, color=BODY_GRAY)
