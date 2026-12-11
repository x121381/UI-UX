# -*- coding: utf-8 -*-
import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

sys.stdout.reconfigure(encoding="utf-8")

parser = argparse.ArgumentParser()
parser.add_argument("path")
parser.add_argument("--details", action="store_true")
args = parser.parse_args()
path = Path(args.path)
doc = Document(str(path))

headings = []
for p in doc.paragraphs:
    name = p.style.name if p.style else ""
    if name.startswith("Heading") or name in ("Title", "TOC Title"):
        headings.append({"style": name, "text": p.text})

widths = []
for i, table in enumerate(doc.tables, 1):
    tblPr = table._element.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    grid = table._element.find(qn("w:tblGrid"))
    grid_widths = [int(c.get(qn("w:w"))) for c in grid.findall(qn("w:gridCol"))] if grid is not None else []
    widths.append({
        "index": i,
        "rows": len(table.rows),
        "cols": len(table.columns),
        "tblW": int(tblW.get(qn("w:w"))) if tblW is not None and tblW.get(qn("w:w"), "").isdigit() else None,
        "grid": grid_widths,
        "gridSum": sum(grid_widths),
    })

with zipfile.ZipFile(path) as zf:
    xml = zf.read("word/document.xml")
    root = etree.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    instr = [str(x) for x in root.xpath("//w:instrText/text()", namespaces=ns)]
    texts = root.xpath("//w:t/text()", namespaces=ns)
    all_text = "\n".join(texts)
    toc_text = []
    for p in doc.paragraphs:
        style_name = p.style.name.lower() if p.style else ""
        if style_name.startswith("toc ") and p.text.strip():
            toc_text.append({"style": p.style.name, "text": p.text})
    for p in root.xpath("//w:p", namespaces=ns):
        ptext = "".join(p.xpath(".//w:t/text()", namespaces=ns)).strip()
        pstyle = p.xpath("./w:pPr/w:pStyle/@w:val", namespaces=ns)
        if pstyle and ("TOC" in pstyle[0] or pstyle[0].startswith("Contents") or pstyle[0].startswith("20")):
            toc_text.append({"style": pstyle[0], "text": ptext})
    settings = zf.read("word/settings.xml").decode("utf-8")
    footer_text = ""
    for name in zf.namelist():
        if re.fullmatch(r"word/footer\d+\.xml", name):
            footer_text += " ".join(etree.fromstring(zf.read(name)).xpath("//w:t/text()", namespaces=ns))

result = {
    "file": str(path),
    "bytes": path.stat().st_size,
    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    "paragraphs": len(doc.paragraphs),
    "tables": len(doc.tables),
    "headings": headings,
    "headingCounts": {
        key: sum(1 for h in headings if h["style"] == key)
        for key in sorted({h["style"] for h in headings})
    },
    "tableWidths": widths,
    "allTablesFullWidth": all(w["tblW"] == 9072 and w["gridSum"] == 9072 for w in widths),
    "fields": instr,
    "tocEntries": toc_text,
    "tocPlaceholderPresent": "【目录占位】" in all_text,
    "updateFields": "updateFields" in settings,
    "footerText": footer_text,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
if args.details:
    print("\n=== PARAGRAPHS ===")
    for i, p in enumerate(doc.paragraphs[:120], 1):
        if p.text.strip():
            print("%03d [%s] %s" % (i, p.style.name if p.style else "", p.text))
