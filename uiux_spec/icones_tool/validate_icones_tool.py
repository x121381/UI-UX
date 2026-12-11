# -*- coding: utf-8 -*-
"""图标索引、中文别名与本地 SVG 缓存的完整自检。"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from icones import ALIAS_FILE, CACHE, Catalog, ID_RE, META_FILE

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent


def main():
    catalog = Catalog()
    aliases = catalog.aliases
    failures = []
    missing_prefer = {}
    for alias, entry in aliases.items():
        if not entry.get("queries"):
            failures.append(f"{alias}: empty queries")
        valid = []
        for icon_id in entry.get("prefer", []):
            if not ID_RE.match(icon_id):
                failures.append(f"{alias}: invalid id {icon_id}")
            elif catalog.valid_icon(icon_id):
                valid.append(icon_id)
        if not valid:
            missing_prefer[alias] = entry.get("prefer", [])

    search_failures = {}
    for alias in aliases:
        result = catalog.search(alias, limit=3)
        if not result["icons"]:
            search_failures[alias] = aliases[alias]["queries"]

    style_checks = {}
    for query, expected in [("线性删除", "Line"), ("实心删除", "Filled"), ("彩色 github", "Color")]:
        result = catalog.search(query, limit=5)
        style_checks[query] = [i["id"] for i in result["icons"]]
        if not result["icons"] or any(i["variant"] != expected for i in result["icons"]):
            failures.append(f"{query}: expected {expected}")

    cached = list(CACHE.glob("*/*.svg")) if CACHE.exists() else []
    invalid_svg = []
    for path in cached:
        try:
            root = ET.parse(path).getroot()
            if not root.tag.endswith("svg"):
                invalid_svg.append(str(path))
        except Exception:
            invalid_svg.append(str(path))

    report = {
        "passed": not failures and not missing_prefer and not search_failures and not invalid_svg,
        "activeCollections": len(catalog.active()),
        "activeIcons": sum(len(c.get("icons", [])) for c in catalog.active()),
        "aliases": len(aliases),
        "cachedSvg": len(cached),
        "missingPreferred": missing_prefer,
        "searchFailures": search_failures,
        "styleChecks": style_checks,
        "invalidSvg": invalid_svg,
        "failures": failures,
        "metadataBytes": META_FILE.stat().st_size,
        "aliasBytes": ALIAS_FILE.stat().st_size,
    }
    (ROOT / "validation-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
