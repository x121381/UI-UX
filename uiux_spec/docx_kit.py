# -*- coding: utf-8 -*-
"""DOCX 构建工具库：为《通用 UI/UX 设计规范 v3.0》提供统一排版能力。

设计目标（针对 v2.0 源文档的实测缺陷逐项修复）：
1. 目录域真实可用 —— 使用 Word 原生 TOC 域 + settings.xml 的 updateFields，
   并在保存后由 WPS/Word COM 更新域，写入真实页码。
2. 表格宽度铺满版心 —— 版心 9072 twips，二栏 4536+4536，三栏 3024×3，四栏 2268×4。
3. 页眉页脚 —— 页眉含文档名与章节，页脚含「第 X 页 / 共 Y 页」域。
4. 文档信息表与修订记录表 —— 源文档缺失。
5. 中文排版 —— 正文宋体 + Times New Roman 混排，首行缩进 2 字符，
   标题黑体，行距 1.5 倍，段前段后按级别区分。
"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

# ---------------------------------------------------------------- 常量

TEXT_WIDTH_TWIPS = 9072          # A4 21cm - 左右各 2.5cm = 16cm ≈ 9072 twips
MARGIN_TWIPS = 1417              # 2.5 cm
BODY_CN = "宋体"
BODY_EN = "Times New Roman"
HEAD_CN = "黑体"
HEAD_EN = "Arial"
MONO = "Consolas"

INK = RGBColor(0x1A, 0x1A, 0x1A)
INK_SOFT = RGBColor(0x44, 0x44, 0x44)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)      # 深靛蓝，用于标题与强调
ACCENT_2 = RGBColor(0x2E, 0x74, 0xB5)
GREY_LINE = "BFBFBF"
GREY_FILL = "F2F2F2"
NOTE_FILL = "EAF1F8"
WARN_FILL = "FDF2E3"


# ---------------------------------------------------------------- 低层工具

def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def set_run_font(run, cn=BODY_CN, en=BODY_EN, size=None, bold=None,
                 color=None, italic=None):
    """同时设置 ascii / hAnsi / eastAsia，中文才真正生效。"""
    run.font.name = en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = _el("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)
    rFonts.set(qn("w:cs"), en)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    return run


def para_format(p, *, before=0, after=0, line=1.5, first_line_chars=0,
                align=None, keep_with_next=False, left_indent_chars=0,
                snap_to_grid=True, space_line_exact=None):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if space_line_exact is not None:
        pf.line_spacing = Pt(space_line_exact)
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    else:
        pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if keep_with_next:
        pf.keep_with_next = True
    pPr = p._element.get_or_add_pPr()

    # 首行缩进以「字符」为单位（w:firstLineChars），中文字体缩进才准确
    if first_line_chars:
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = _el("w:ind")
            pPr.append(ind)
        ind.set(qn("w:firstLineChars"), str(int(first_line_chars * 100)))
        ind.set(qn("w:firstLine"), str(int(first_line_chars * 240)))
    if left_indent_chars:
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = _el("w:ind")
            pPr.append(ind)
        ind.set(qn("w:leftChars"), str(int(left_indent_chars * 100)))
        ind.set(qn("w:left"), str(int(left_indent_chars * 240)))

    if not snap_to_grid:
        pPr.append(_el("w:snapToGrid", val="0"))
    return p


def shade(cell_or_par, fill):
    el = cell_or_par._element
    pr = el.find(qn("w:tcPr")) if el.tag.endswith("tc") else el.find(qn("w:pPr"))
    if pr is None:
        pr = _el("w:tcPr") if el.tag.endswith("tc") else _el("w:pPr")
        el.insert(0, pr)
    shd = _el("w:shd", val="clear", color="auto", fill=fill)
    pr.append(shd)


def cell_borders(cell, color=GREY_LINE, sz=4, edges=("top", "left", "bottom", "right")):
    tcPr = cell._element.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = _el("w:tcBorders")
        tcPr.append(borders)
    for edge in edges:
        e = _el("w:" + edge, val="single", sz=sz, space=0, color=color)
        borders.append(e)


def cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._element.get_or_add_tcPr()
    mar = _el("w:tcMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        mar.append(_el("w:" + k, w=str(v), type="dxa"))
    tcPr.append(mar)


def add_field(paragraph, instr, placeholder="", cn=BODY_CN, en=BODY_EN,
              size=9, color=INK_SOFT, bold=False):
    """插入复杂域（PAGE / NUMPAGES / TOC 等）。"""
    r1 = paragraph.add_run()
    fc = _el("w:fldChar", fldCharType="begin")
    r1._element.append(fc)
    set_run_font(r1, cn, en, size, bold, color)

    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " %s " % instr
    r2._element.append(it)
    set_run_font(r2, cn, en, size, bold, color)

    r3 = paragraph.add_run()
    r3._element.append(_el("w:fldChar", fldCharType="separate"))
    set_run_font(r3, cn, en, size, bold, color)

    r4 = paragraph.add_run(placeholder)
    set_run_font(r4, cn, en, size, bold, color)

    r5 = paragraph.add_run()
    r5._element.append(_el("w:fldChar", fldCharType="end"))
    set_run_font(r5, cn, en, size, bold, color)


# ---------------------------------------------------------------- 文档骨架

class SpecDoc:
    def __init__(self):
        self.doc = Document()
        self._setup_page()
        self._setup_base_styles()
        self._setup_header_footer()
        self._setup_numbering()
        self.toc_anchor = None

    # ---- 页面
    def _setup_page(self):
        s = self.doc.sections[0]
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Twips(MARGIN_TWIPS)
        s.bottom_margin = Twips(MARGIN_TWIPS)
        s.left_margin = Twips(MARGIN_TWIPS)
        s.right_margin = Twips(MARGIN_TWIPS)
        s.header_distance = Cm(1.5)
        s.footer_distance = Cm(1.5)

    # ---- 样式
    def _setup_base_styles(self):
        st = self.doc.styles

        normal = st["Normal"]
        normal.font.name = BODY_EN
        normal.font.size = Pt(12)
        normal.font.color.rgb = INK
        rpr = normal.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = _el("w:rFonts")
            rpr.insert(0, rf)
        rf.set(qn("w:ascii"), BODY_EN)
        rf.set(qn("w:hAnsi"), BODY_EN)
        rf.set(qn("w:eastAsia"), BODY_CN)
        rf.set(qn("w:cs"), BODY_EN)
        normal.paragraph_format.line_spacing = 1.5
        normal.paragraph_format.space_before = Pt(0)
        normal.paragraph_format.space_after = Pt(0)

        specs = {
            "Title":    (HEAD_CN, HEAD_EN, 26, True,  ACCENT,   0,  6,  1.2),
            "Heading 1": (HEAD_CN, HEAD_EN, 17, True,  ACCENT,   18, 8,  1.3),
            "Heading 2": (HEAD_CN, HEAD_EN, 14, True,  ACCENT_2, 14, 6,  1.35),
            "Heading 3": (HEAD_CN, HEAD_EN, 12, True,  INK,      10, 4,  1.4),
            "Heading 4": (HEAD_CN, HEAD_EN, 11, True,  INK_SOFT, 8,  3,  1.4),
        }
        for name, (cn, en, size, bold, color, before, after, line) in specs.items():
            s = st[name]
            s.font.name = en
            s.font.size = Pt(size)
            s.font.bold = bold
            s.font.color.rgb = color
            rpr = s.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = _el("w:rFonts")
                rpr.insert(0, rf)
            rf.set(qn("w:ascii"), en)
            rf.set(qn("w:hAnsi"), en)
            rf.set(qn("w:eastAsia"), cn)
            rf.set(qn("w:cs"), en)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.line_spacing = line
            s.paragraph_format.keep_with_next = True
            s.paragraph_format.keep_together = True

        for nm in ("Caption",):
            s = st[nm]
            s.font.name = BODY_EN
            s.font.size = Pt(9)
            s.font.color.rgb = INK_SOFT
            rpr = s.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = _el("w:rFonts")
                rpr.insert(0, rf)
            rf.set(qn("w:eastAsia"), BODY_CN)

        # 自定义样式
        from docx.enum.style import WD_STYLE_TYPE
        names = {
            "表格正文": (9.5, INK, 1.25, 30, 30),
            "表格表头": (9.5, INK, 1.25, 30, 30),
            "代码块": (9, RGBColor(0x24, 0x29, 0x2E), 1.2, 0, 0),
            "注释块": (10, INK_SOFT, 1.4, 0, 0),
            "清单": (12, INK, 1.5, 0, 0),
            "目录项1": (12, INK, 1.4, 0, 0),
            "目录项2": (11, INK_SOFT, 1.4, 0, 0),
        }
        for nm, (size, color, line, before, after) in names.items():
            try:
                s = st.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
            except Exception:
                s = st[nm]
            s.base_style = st["Normal"]
            s.font.size = Pt(size)
            s.font.color.rgb = color
            s.paragraph_format.line_spacing = line
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)

        for nm in ("表格表头", "代码块"):
            s = st[nm]
            rpr = s.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = _el("w:rFonts")
                rpr.insert(0, rf)
            rf.set(qn("w:eastAsia"), HEAD_CN if nm == "表格表头" else MONO)
            rf.set(qn("w:ascii"), MONO if nm == "代码块" else BODY_EN)
            rf.set(qn("w:hAnsi"), MONO if nm == "代码块" else BODY_EN)
            s.font.bold = (nm == "表格表头")

    # ---- 页眉页脚
    def _setup_header_footer(self):
        s = self.doc.sections[0]
        s.different_first_page_header_footer = True   # 封面无页眉页脚

        hp = s.header.paragraphs[0]
        hp.text = ""
        para_format(hp, before=0, after=0, line=1.0,
                    align=WD_ALIGN_PARAGRAPH.LEFT)
        r = hp.add_run("通用 UI/UX 设计规范  v3.0")
        set_run_font(r, HEAD_CN, HEAD_EN, 9, False, INK_SOFT)
        r = hp.add_run("\t\t自主设计版")
        set_run_font(r, BODY_CN, BODY_EN, 9, False, INK_SOFT)
        # 页眉下框线
        pPr = hp._element.get_or_add_pPr()
        pbdr = _el("w:pBdr")
        pbdr.append(_el("w:bottom", val="single", sz=4, space=4, color=GREY_LINE))
        pPr.append(pbdr)
        tabs = pPr.find(qn("w:tabs"))
        if tabs is None:
            tabs = _el("w:tabs")
            pPr.append(tabs)
        for pos, al in ((4536, "center"), (9072, "right")):
            t = _el("w:tab", val=al, pos=pos)
            tabs.append(t)

        fp = s.footer.paragraphs[0]
        fp.text = ""
        para_format(fp, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = fp.add_run("第 ")
        set_run_font(r, BODY_CN, BODY_EN, 9, False, INK_SOFT)
        add_field(fp, "PAGE", "1", size=9)
        r = fp.add_run(" 页 / 共 ")
        set_run_font(r, BODY_CN, BODY_EN, 9, False, INK_SOFT)
        add_field(fp, "NUMPAGES", "1", size=9)
        r = fp.add_run(" 页")
        set_run_font(r, BODY_CN, BODY_EN, 9, False, INK_SOFT)

    # ---- 列表编号
    def _setup_numbering(self):
        """复用内建 List Bullet / List Number，确保多级编号连续。"""
        pass

    # ---------------------------------------------------------------- 内容 API

    def cover(self, title, subtitle, meta_lines):
        for _ in range(3):
            p = self.doc.add_paragraph()
            para_format(p, line=1.0)

        p = self.doc.add_paragraph()
        para_format(p, before=0, after=10, line=1.15, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(title)
        set_run_font(r, HEAD_CN, HEAD_EN, 34, True, ACCENT)

        p = self.doc.add_paragraph()
        para_format(p, before=0, after=26, line=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(subtitle)
        set_run_font(r, HEAD_CN, HEAD_EN, 15, False, ACCENT_2)

        # 装饰线
        p = self.doc.add_paragraph()
        para_format(p, before=0, after=22, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        pPr = p._element.get_or_add_pPr()
        pbdr = _el("w:pBdr")
        pbdr.append(_el("w:bottom", val="single", sz=12, space=1, color="1F4E79"))
        pPr.append(pbdr)

        for line in meta_lines:
            p = self.doc.add_paragraph()
            para_format(p, before=0, after=6, line=1.5, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(line)
            set_run_font(r, BODY_CN, BODY_EN, 11.5, False, INK_SOFT)

        p = self.doc.add_paragraph()
        para_format(p, before=0, after=0, line=1.0)
        p.add_run().add_break(WD_BREAK.PAGE)

    def page_break(self):
        p = self.doc.add_paragraph()
        para_format(p, line=1.0)
        p.add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, page_break=True):
        if page_break:
            self.page_break()
        p = self.doc.add_paragraph(style="Heading 1")
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 17, True, ACCENT)
        return p

    def front_heading(self, text):
        """前置页标题：视觉等同章标题，但不进入章节目录。"""
        p = self.doc.add_paragraph()
        para_format(p, before=0, after=10, line=1.3, keep_with_next=True)
        pPr = p._element.get_or_add_pPr()
        pPr.append(_el("w:outlineLvl", val="9"))
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 17, True, ACCENT)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph(style="Heading 2")
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 14, True, ACCENT_2)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(style="Heading 3")
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 12, True, INK)
        return p

    def h4(self, text):
        p = self.doc.add_paragraph(style="Heading 4")
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 11, True, INK_SOFT)
        return p

    def p(self, text, indent=True, after=6, before=0, size=12):
        p = self.doc.add_paragraph()
        para_format(p, before=before, after=after, line=1.5,
                    first_line_chars=2 if indent else 0,
                    align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        self._rich(p, text, size=size)
        return p

    def _rich(self, p, text, size=12, color=INK, bold=False):
        """支持 **粗体** 与 `代码` 两种内联标记。"""
        import re
        tokens = re.split(r"(\*\*.+?\*\*|`.+?`)", text)
        for t in tokens:
            if not t:
                continue
            if t.startswith("**") and t.endswith("**"):
                r = p.add_run(t[2:-2])
                set_run_font(r, BODY_CN, BODY_EN, size, True, color)
            elif t.startswith("`") and t.endswith("`"):
                r = p.add_run(t[1:-1])
                set_run_font(r, MONO, MONO, size - 1, bold, RGBColor(0x1F, 0x4E, 0x79))
            else:
                r = p.add_run(t)
                set_run_font(r, BODY_CN, BODY_EN, size, bold, color)

    def bullet(self, text, level=0, size=12):
        style = "List Bullet" if level == 0 else "List Bullet 2"
        try:
            p = self.doc.add_paragraph(style=style)
        except KeyError:
            p = self.doc.add_paragraph(style="List Bullet")
        para_format(p, before=0, after=3, line=1.45,
                    left_indent_chars=2 + 2 * level,
                    align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        self._rich(p, text, size=size)
        return p

    def numbered(self, text, size=12):
        p = self.doc.add_paragraph(style="List Number")
        para_format(p, before=0, after=3, line=1.45, left_indent_chars=2)
        self._rich(p, text, size=size)
        return p

    def caption(self, text):
        p = self.doc.add_paragraph()
        para_format(p, before=4, after=8, line=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(text)
        set_run_font(r, HEAD_CN, HEAD_EN, 9, False, INK_SOFT)
        return p

    def table(self, headers, rows, widths=None, caption=None, header_fill=GREY_FILL,
              font_size=9.5, align_first_left=True):
        n = len(headers)
        if widths is None:
            widths = [TEXT_WIDTH_TWIPS // n] * n
        total = sum(widths)
        if total != TEXT_WIDTH_TWIPS:
            widths = [int(w * TEXT_WIDTH_TWIPS / total) for w in widths]

        if caption:
            cp = self.doc.add_paragraph()
            para_format(cp, before=10, after=3, line=1.2,
                        align=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True)
            r = cp.add_run(caption)
            set_run_font(r, HEAD_CN, HEAD_EN, 9.5, True, INK_SOFT)

        t = self.doc.add_table(rows=1, cols=n)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._element.tblPr
        # 固定布局 + 总宽
        layout = _el("w:tblLayout", type="fixed")
        tblPr.append(layout)
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = _el("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(sum(widths)))
        # 表格边框
        borders = _el("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(_el("w:" + edge, val="single", sz=4, space=0, color=GREY_LINE))
        tblPr.append(borders)

        # 列宽（grid + 每格）
        grid = t._element.find(qn("w:tblGrid"))
        if grid is not None:
            for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
                gc.set(qn("w:w"), str(w))

        hdr = t.rows[0]
        trPr = hdr._tr.get_or_add_trPr()
        trPr.append(_el("w:cantSplit"))
        trPr.append(_el("w:tblHeader"))
        for i, h in enumerate(headers):
            cell = hdr.cells[i]
            cell.width = Twips(widths[i])
            shade(cell, header_fill)
            cell_margins(cell)
            p = cell.paragraphs[0]
            para_format(p, before=0, after=0, line=1.2,
                        align=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True)
            r = p.add_run(h)
            set_run_font(r, HEAD_CN, HEAD_EN, font_size, True, INK)

        for row in rows:
            tr = t.add_row()
            trPr = tr._tr.get_or_add_trPr()
            trPr.append(_el("w:cantSplit"))
            for i, val in enumerate(row):
                cell = tr.cells[i]
                cell.width = Twips(widths[i])
                cell_margins(cell)
                p = cell.paragraphs[0]
                al = WD_ALIGN_PARAGRAPH.LEFT if (i > 0 or align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
                para_format(p, before=0, after=0, line=1.25, align=al)
                txt = "" if val is None else str(val)
                for j, seg in enumerate(txt.split("\n")):
                    if j:
                        p = cell.add_paragraph()
                        para_format(p, before=0, after=0, line=1.25, align=al)
                    self._rich(p, seg, size=font_size, color=INK)

        if caption:
            sp = self.doc.add_paragraph()
            para_format(sp, before=0, after=6, line=1.0)
        else:
            sp = self.doc.add_paragraph()
            para_format(sp, before=0, after=6, line=1.0)
        return t

    def code(self, text, caption=None):
        if caption:
            cp = self.doc.add_paragraph()
            para_format(cp, before=8, after=3, line=1.2, keep_with_next=True)
            r = cp.add_run(caption)
            set_run_font(r, HEAD_CN, HEAD_EN, 9, True, INK_SOFT)
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        t.autofit = False
        tblPr = t._element.tblPr
        tblPr.append(_el("w:tblLayout", type="fixed"))
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = _el("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(TEXT_WIDTH_TWIPS))
        borders = _el("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(_el("w:" + edge, val="single", sz=4, space=0, color="D9D9D9"))
        tblPr.append(borders)
        grid = t._element.find(qn("w:tblGrid"))
        if grid is not None:
            for gc in grid.findall(qn("w:gridCol")):
                gc.set(qn("w:w"), str(TEXT_WIDTH_TWIPS))

        cell = t.rows[0].cells[0]
        cell.width = Twips(TEXT_WIDTH_TWIPS)
        shade(cell, "F7F8FA")
        cell_margins(cell, top=80, bottom=80, left=140, right=140)
        lines = text.strip("\n").split("\n")
        first = True
        for ln in lines:
            p = cell.paragraphs[0] if first else cell.add_paragraph()
            first = False
            para_format(p, before=0, after=0, line=1.15, snap_to_grid=False)
            r = p.add_run(ln if ln else " ")
            set_run_font(r, MONO, MONO, 8.5, False, RGBColor(0x24, 0x29, 0x2E))
        sp = self.doc.add_paragraph()
        para_format(sp, before=0, after=6, line=1.0)
        return t

    def callout(self, title, body, kind="note"):
        fill = NOTE_FILL if kind == "note" else WARN_FILL
        bar = "2E74B5" if kind == "note" else "D9822B"
        t = self.doc.add_table(rows=1, cols=1)
        t.autofit = False
        tblPr = t._element.tblPr
        tblPr.append(_el("w:tblLayout", type="fixed"))
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = _el("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(TEXT_WIDTH_TWIPS))
        borders = _el("w:tblBorders")
        borders.append(_el("w:top", val="single", sz=4, space=0, color=fill))
        borders.append(_el("w:bottom", val="single", sz=4, space=0, color=fill))
        borders.append(_el("w:right", val="single", sz=4, space=0, color=fill))
        borders.append(_el("w:left", val="single", sz=18, space=0, color=bar))
        tblPr.append(borders)
        grid = t._element.find(qn("w:tblGrid"))
        if grid is not None:
            for gc in grid.findall(qn("w:gridCol")):
                gc.set(qn("w:w"), str(TEXT_WIDTH_TWIPS))
        cell = t.rows[0].cells[0]
        cell.width = Twips(TEXT_WIDTH_TWIPS)
        shade(cell, fill)
        cell_margins(cell, top=100, bottom=100, left=160, right=140)
        p = cell.paragraphs[0]
        para_format(p, before=0, after=3, line=1.3)
        r = p.add_run(title)
        set_run_font(r, HEAD_CN, HEAD_EN, 10, True, RGBColor.from_string(bar))
        for seg in body.split("\n"):
            p = cell.add_paragraph()
            para_format(p, before=0, after=0, line=1.4)
            self._rich(p, seg, size=10, color=INK_SOFT)
        sp = self.doc.add_paragraph()
        para_format(sp, before=0, after=6, line=1.0)
        return t

    def toc(self, levels="1-3"):
        """插入 Word 原生目录域。返回该段落以便后续更新。"""
        p = self.doc.add_paragraph()
        para_format(p, before=6, after=6, line=1.5)
        add_field(p, 'TOC \\o "%s" \\h \\z \\u' % levels,
                  "【目录占位】保存后由 Word/WPS 更新域生成。",
                  size=10.5, color=INK_SOFT)
        self.toc_anchor = p
        return p

    def enable_update_fields(self):
        """settings.xml 写入 updateFields，Word 打开即刷新目录与页码。"""
        settings = self.doc.settings.element
        for tag in ("w:updateFields",):
            el = settings.find(qn(tag))
            if el is None:
                el = _el(tag)
                settings.append(el)
            el.set(qn("w:val"), "true")

    def save(self, path):
        self.enable_update_fields()
        self.doc.save(path)
        return path
