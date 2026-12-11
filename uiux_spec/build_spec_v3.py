# -*- coding: utf-8 -*-
"""构建《通用 UI/UX 设计规范 v3.0》完整 DOCX。"""
from datetime import datetime, timezone
from pathlib import Path

from docx_kit import SpecDoc
import spec_front
import spec_foundations
import spec_components
import spec_advanced
import spec_delivery

OUT = Path(r"D:\Documents\deepseek-harness\default-workspace\通用_UI_UX_设计规范_v3.0_自主设计版.docx")


def main():
    d = SpecDoc()
    props = d.doc.core_properties
    props.title = "通用 UI/UX 设计规范 v3.0"
    props.subject = "自主设计版 · 五仓库实证增强"
    props.author = "UI/UX 设计规范项目组"
    props.keywords = "UI, UX, Design Token, Component Contract, Accessibility, AI Agent"
    props.category = "设计规范"
    props.comments = "基于 v2.0 完善；保留原始文件，另行生成 v3.0。"
    props.language = "zh-CN"
    props.revision = 3
    props.created = datetime(2026, 12, 11, tzinfo=timezone.utc)
    props.modified = datetime.now(timezone.utc)

    for module in (spec_front, spec_foundations, spec_components, spec_advanced, spec_delivery):
        module.build(d)

    d.save(str(OUT))
    print("OUTPUT=%s" % OUT)
    print("PARAGRAPHS=%d" % len(d.doc.paragraphs))
    print("TABLES=%d" % len(d.doc.tables))
    print("BYTES=%d" % OUT.stat().st_size)


if __name__ == "__main__":
    main()
