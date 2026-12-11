# -*- coding: utf-8 -*-
"""WPS 更新域后恢复其核心属性中未保留的语言字段；不改正文与分页。"""
import os
import sys
import zipfile
from pathlib import Path

from lxml import etree

sys.stdout.reconfigure(encoding="utf-8")

PATH = Path(r"D:\Documents\deepseek-harness\default-workspace\通用_UI_UX_设计规范_v3.0_自主设计版.docx")
NS = {
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
}


def main():
    tmp = PATH.with_name(PATH.name + ".metadata.tmp")
    with zipfile.ZipFile(PATH, "r") as source, zipfile.ZipFile(tmp, "w") as target:
        for item in source.infolist():
            data = source.read(item.filename)
            if item.filename == "docProps/core.xml":
                root = etree.fromstring(data)
                lang = root.find("dc:language", namespaces=NS)
                if lang is None:
                    lang = etree.SubElement(root, "{%s}language" % NS["dc"])
                lang.text = "zh-CN"
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            target.writestr(item, data)
    os.replace(tmp, PATH)
    print("PATCHED=%s" % PATH)
    print("BYTES=%d" % PATH.stat().st_size)


if __name__ == "__main__":
    main()
