# -*- coding: utf-8 -*-
"""最终规范的结构、目录、表格、页脚与内容完整性验收。"""
import json
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

sys.stdout.reconfigure(encoding="utf-8")

DOCX = Path(r"D:\Documents\deepseek-harness\default-workspace\通用_UI_UX_设计规范_v3.0_自主设计版.docx")
SOURCE = Path(r"D:\通用_UI_UX_设计规范_v2.0_自主设计版 (1).docx")
PDF = Path(r"D:\Documents\deepseek-harness\default-workspace\uiux_spec\通用_UI_UX_设计规范_v3.0_校验版.pdf")
REPORT = Path(r"D:\Documents\deepseek-harness\default-workspace\uiux_spec\qa_report.json")

results = []
details = {}


def check(name, condition, evidence=""):
    results.append({"check": name, "pass": bool(condition), "evidence": str(evidence)})


def main():
    check("DOCX 存在且非空", DOCX.exists() and DOCX.stat().st_size > 100000, DOCX.stat().st_size if DOCX.exists() else 0)
    doc = Document(str(DOCX))
    paras = doc.paragraphs
    text = "\n".join(p.text for p in paras)
    h1 = [p.text for p in paras if p.style and p.style.name == "Heading 1"]
    h2 = [p.text for p in paras if p.style and p.style.name == "Heading 2"]
    expected_h1 = [p for p in h1 if re.match(r"^\d+ ", p)]
    chapter_nums = [int(re.match(r"^(\d+)", p).group(1)) for p in expected_h1]

    check("24 个编号章节且连续", chapter_nums == list(range(1, 25)), chapter_nums)
    check("二级标题覆盖充分", len(h2) >= 100, len(h2))
    check("正文与表格规模", len(paras) >= 700 and len(doc.tables) >= 90, "%d 段 / %d 表" % (len(paras), len(doc.tables)))
    check("无目录占位或 TODO", "【目录占位】" not in text and not re.search(r"\bTODO\b|待补充|lorem ipsum", text, re.I))
    all_text = text + "\n" + "\n".join(cell.text for table in doc.tables for row in table.rows for cell in row.cells)
    commercial_terms = ["需求意图与参考证据", "商业级 UI/UX 七维主动审计", "商业级任务最终交付说明", "真实浏览器"]
    check("商业级审计与重构内容完整", all(term in all_text for term in commercial_terms) and "19.6 主动审计与根因修复" in h2 and "19.7 重构实施闭环" in h2)
    check("缺陷与规则分级统一", "P0 阻断" in all_text and "R0" in all_text and "S0 阻断" not in all_text)
    check("质量门禁数量同步", "表 21-1 UI/UX 交付验收清单（32 项）" in text)

    toc = []
    for p in paras:
        style = p.style.name.lower() if p.style else ""
        if style in ("toc 1", "toc 2") and p.text.strip():
            m = re.search(r"(\d+)\s*$", p.text)
            toc.append({"style": style, "text": p.text, "page": int(m.group(1)) if m else None})
    check("目录已生成且条目数匹配", len(toc) == len(h1) + len(h2), "%d / %d" % (len(toc), len(h1) + len(h2)))
    check("目录每项均有真实页码", all(t["page"] and t["page"] > 0 for t in toc), sum(1 for t in toc if t["page"]))
    pages = [t["page"] for t in toc if t["page"]]
    check("目录页码顺序有效", pages == sorted(pages) and max(pages, default=0) > 24, "%s…%s" % (pages[:3], pages[-3:]))
    check("目录含第 1 与第 24 章", any(t["text"].startswith("1 ") for t in toc) and any(t["text"].startswith("24 ") for t in toc))
    details["tocFirst"] = toc[:5]
    details["tocLast"] = toc[-5:]
    details["tocChapters"] = [t for t in toc if t["style"] == "toc 1"]

    bad_tables = []
    data_tables = 0
    for i, table in enumerate(doc.tables, 1):
        tblPr = table._element.tblPr
        tblW = tblPr.find(qn("w:tblW"))
        width = int(tblW.get(qn("w:w"))) if tblW is not None and tblW.get(qn("w:w"), "").isdigit() else None
        grid = table._element.find(qn("w:tblGrid"))
        grid_widths = [int(c.get(qn("w:w"))) for c in grid.findall(qn("w:gridCol"))] if grid is not None else []
        if width is None or abs(width - 9072) > 2 or abs(sum(grid_widths) - 9072) > 2:
            bad_tables.append({"index": i, "width": width, "grid": grid_widths})
        if len(table.columns) > 1:
            data_tables += 1
            first_trpr = table.rows[0]._tr.find(qn("w:trPr"))
            if first_trpr is None or first_trpr.find(qn("w:tblHeader")) is None:
                bad_tables.append({"index": i, "issue": "missing tblHeader"})
    check("所有表格铺满版心（WPS 舍入差 ≤2 twips）", not bad_tables, bad_tables[:10])
    details["dataTables"] = data_tables

    section = doc.sections[0]
    check("A4 与 2.5cm 页边距", abs(section.page_width.cm - 21) < 0.02 and abs(section.left_margin.cm - 2.5) < 0.02,
          "%.2fcm / %.2fcm" % (section.page_width.cm, section.left_margin.cm))
    check("首页无页眉页脚且正文页启用", section.different_first_page_header_footer)

    with zipfile.ZipFile(DOCX) as zf:
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        document_xml = zf.read("word/document.xml")
        root = etree.fromstring(document_xml)
        instr = [str(x) for x in root.xpath("//w:instrText/text()", namespaces=ns)]
        check("保留原生 TOC 域", any(x.strip().startswith("TOC") for x in instr))
        check("目录含内部链接与页码域", any("PAGEREF" in x for x in instr) and any("HYPERLINK" in x for x in instr))
        footer_instr = []
        footer_text = []
        for name in zf.namelist():
            if re.fullmatch(r"word/footer\d+\.xml", name):
                fr = etree.fromstring(zf.read(name))
                footer_instr += [str(x) for x in fr.xpath("//w:instrText/text()", namespaces=ns)]
                footer_text += fr.xpath("//w:t/text()", namespaces=ns)
        check("页脚含 PAGE 与 NUMPAGES", any("PAGE" == x.strip() for x in footer_instr) and any("NUMPAGES" in x for x in footer_instr), footer_instr)
        check("页脚总页数已刷新", any(re.search(r"共\s*\d+\s*页", t) for t in footer_text) or any(re.fullmatch(r"\d+", t.strip()) and int(t) > 24 for t in footer_text), footer_text)

    check("PDF 已导出且有有效签名", PDF.exists() and PDF.stat().st_size > 100000 and PDF.read_bytes()[:5] == b"%PDF-",
          PDF.stat().st_size if PDF.exists() else 0)
    check("v2.0 源文件保持原大小", SOURCE.exists() and SOURCE.stat().st_size == 67920, SOURCE.stat().st_size if SOURCE.exists() else 0)
    check("文档元数据", doc.core_properties.title == "通用 UI/UX 设计规范 v3.0" and doc.core_properties.language == "zh-CN")

    details["counts"] = {"paragraphs": len(paras), "h1": len(h1), "h2": len(h2), "tables": len(doc.tables), "toc": len(toc)}
    report = {"passed": all(r["pass"] for r in results), "results": results, "details": details}
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in results:
        print("%s %s :: %s" % ("PASS" if r["pass"] else "FAIL", r["check"], r["evidence"]))
    print("REPORT=%s" % REPORT)
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
