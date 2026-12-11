#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Icônes / Iconify 本地检索与按需缓存工具，仅使用 Python 标准库。"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CACHE = ROOT / "cache"
ALIAS_FILE = ROOT / "icon_aliases.json"
META_FILE = DATA / "collections-meta.json"
COLLECTIONS_FILE = DATA / "collections.json"
API = "https://api.iconify.design"
SITE = "https://icones.js.org"
ID_RE = re.compile(r"^([a-z0-9-]+):([a-z0-9-]+)$")
STYLE_WORDS = {
    "Line": ["线性", "线框", "描边", "线条", "outline", "line"],
    "Filled": ["实心", "填充", "面性", "filled", "solid"],
    "Duotone": ["双色", "双色调", "duotone", "twotone"],
    "Color": ["彩色", "多色", "color"],
    "Pixel": ["像素", "pixel"],
    "Animated": ["动画", "动效", "animated"],
}
FILLER_WORDS = ["给我", "我要", "我想", "调用", "一个", "图标", "按钮"]
PIXEL_SETS = {"pixelarticons", "pixel", "streamline-pixel", "memory", "dinkie-icons"}
FILLED_SETS = {
    "mdi", "material-symbols", "material-symbols-light", "ic", "ion", "famicons",
    "fa7-solid", "fa6-solid", "fa-solid", "fa", "heroicons-solid", "simple-icons",
    "icon-park-solid", "uis", "bxs", "uix-solid", "entypo", "zondicons", "la",
}
PREFERRED = {
    "Line": ["lucide", "tabler", "heroicons", "carbon", "ph", "solar", "mdi"],
    "Filled": ["mdi", "tabler", "ph", "solar", "heroicons", "fa6-solid", "material-symbols"],
    "Duotone": ["ph", "solar", "icon-park-twotone", "stash", "si"],
    "Color": ["logos", "fluent-color", "noto", "twemoji", "emojione", "openmoji"],
    "Pixel": ["pixelarticons", "pixel", "streamline-pixel", "memory"],
    "Animated": ["line-md", "svg-spinners", "eos-icons", "struq"],
    "": ["lucide", "tabler", "mdi", "carbon", "ph", "solar", "heroicons"],
}


def log(message):
    print(message, file=sys.stderr)


def read_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def download(url, path=None, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "DSH-Icones-Tool/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read()
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def classify_variant(info, name):
    tags = info.get("tags") or []
    if "Contains Animations" in tags or info["id"] == "line-md":
        return "Animated"
    if info["id"] in PIXEL_SETS:
        return "Pixel"
    if info.get("palette") is True:
        return "Color"
    if re.search(r"-(?:duotone|twotone|two-tone|duocolor|bold-duotone|line-duotone)(?:-|$)", name):
        return "Duotone"
    if re.search(r"-(?:outline|outlined|line|lines|linear|stroke|thin|light|broken|regular)(?:-\d+(?:px)?)?$", name):
        return "Line"
    if re.search(r"-(?:fill|filled|solid|bulk|bold)(?:-\d+)?$", name):
        return "Filled"
    return "Filled" if info["id"] in FILLED_SETS else "Line"


class Catalog:
    def __init__(self):
        if not META_FILE.exists():
            raise SystemExit("Metadata missing. Run: python icones.py refresh")
        self.collections = read_json(META_FILE)
        self.by_id = {c["id"]: c for c in self.collections}
        self.aliases = read_json(ALIAS_FILE) if ALIAS_FILE.exists() else {}

    def active(self, include_deprecated=False):
        return [c for c in self.collections if include_deprecated or not c.get("hidden")]

    def valid_icon(self, icon_id):
        match = ID_RE.match(icon_id)
        if not match:
            return False
        prefix, name = match.groups()
        info = self.by_id.get(prefix)
        return bool(info and name in info.get("icons", []))

    def resolve_query(self, text):
        original = text.strip()
        cleaned = original.lower()
        variant = ""
        for name, words in STYLE_WORDS.items():
            if any(word in cleaned for word in words):
                variant = name
                for word in words:
                    cleaned = cleaned.replace(word, " ")
                break
        for word in FILLER_WORDS:
            cleaned = cleaned.replace(word, " ")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        alias_name = None
        if cleaned in self.aliases:
            alias_name = cleaned
        else:
            for key in sorted(self.aliases, key=len, reverse=True):
                if key.lower() in cleaned:
                    alias_name = key
                    break
        if alias_name:
            entry = self.aliases[alias_name]
            return {
                "alias": alias_name,
                "queries": entry["queries"],
                "prefer": entry.get("prefer", []),
                "variant": variant,
            }
        return {"alias": None, "queries": [cleaned or original], "prefer": [], "variant": variant}

    def search(self, query, collection=None, category=None, variant=None, limit=20, include_deprecated=False):
        resolved = self.resolve_query(query)
        variant = variant or resolved["variant"]
        if collection and collection != "all" and collection not in self.by_id:
            raise SystemExit(f"Unknown collection: {collection}")
        sources = self.active(include_deprecated)
        if collection and collection != "all":
            sources = [self.by_id[collection]]
        if category and collection and collection != "all":
            allowed = set()
            for key, names in (sources[0].get("categories") or {}).items():
                if key.lower() == category.lower():
                    allowed.update(names)
            sources = [dict(sources[0], icons=[n for n in sources[0].get("icons", []) if n in allowed])]
        elif category:
            sources = [c for c in sources if (c.get("category") or "").lower() == category.lower()]

        preferred_order = {p: i for i, p in enumerate(PREFERRED.get(variant, PREFERRED[""]))}
        found = {}
        for word_query in resolved["queries"]:
            words = [w for w in re.split(r"[\s:]+", word_query.lower()) if w]
            if not words:
                continue
            typed = "-".join(words)
            for info in sources:
                prefix = info["id"]
                for name in info.get("icons", []):
                    if not all(word in name for word in words):
                        continue
                    actual_variant = classify_variant(info, name)
                    if variant and actual_variant != variant:
                        continue
                    parts = name.split("-")
                    if name == typed:
                        match_rank = 0
                    elif name.startswith(typed):
                        match_rank = 1
                    elif any(part in words for part in parts):
                        match_rank = 2
                    else:
                        match_rank = 3
                    icon_id = f"{prefix}:{name}"
                    score = (match_rank, preferred_order.get(prefix, 50), len(icon_id), icon_id)
                    old = found.get(icon_id)
                    if old is None or score < old[0]:
                        found[icon_id] = (score, info, actual_variant)

        ordered = sorted(found.items(), key=lambda item: item[1][0])
        results = []
        seen_results = set()
        preferred_set = set(resolved["prefer"])
        for icon_id in resolved["prefer"]:
            if icon_id in seen_results or not self.valid_icon(icon_id):
                continue
            prefix, name = icon_id.split(":", 1)
            info = self.by_id[prefix]
            if info.get("hidden") and not include_deprecated:
                continue
            if collection and collection != "all" and prefix != collection:
                continue
            actual_variant = classify_variant(info, name)
            if variant and actual_variant != variant:
                continue
            seen_results.add(icon_id)
            results.append(self.result(icon_id, info, actual_variant, preferred=True))
        for icon_id, (_, info, actual_variant) in ordered:
            if len(results) >= limit:
                break
            if icon_id in seen_results:
                continue
            seen_results.add(icon_id)
            results.append(self.result(icon_id, info, actual_variant, preferred=icon_id in preferred_set))
        return {
            "query": query,
            "alias": resolved["alias"],
            "variant": variant or None,
            "totalDirectMatches": len(found),
            "icons": results[:limit],
        }

    def result(self, icon_id, info, variant, preferred=False):
        return {
            "id": icon_id,
            "collection": info.get("name"),
            "category": info.get("category"),
            "variant": variant,
            "license": (info.get("license") or {}).get("title"),
            "preferred": preferred,
            "url": f"{SITE}/collection/{info['id']}?icon={urllib.parse.quote(icon_id)}",
        }

    def resolve_icon(self, text, variant=None, collection=None):
        text = text.strip()
        if ID_RE.match(text):
            prefix = text.split(":", 1)[0]
            if prefix not in self.by_id:
                raise SystemExit(f"Unknown icon collection: {prefix}")
            return text
        result = self.search(text, collection=collection, variant=variant, limit=1)
        if not result["icons"]:
            raise SystemExit(f"No icon matched: {text}. Try an English keyword or add an alias.")
        icon_id = result["icons"][0]["id"]
        log(f"Resolved {text!r} -> {icon_id}")
        return icon_id


def api_url(icon_id, color=None, size=None):
    prefix, name = icon_id.split(":", 1)
    params = {}
    if color and color != "currentColor":
        params["color"] = color
    if size:
        params["height"] = str(size)
    query = "?" + urllib.parse.urlencode(params) if params else ""
    return f"{API}/{prefix}/{name}.svg{query}"


def cache_path(icon_id):
    prefix, name = icon_id.split(":", 1)
    return CACHE / prefix / f"{name}.svg"


def collection_path(prefix):
    return DATA / "collections" / f"{prefix}.json"


def ensure_collection(prefix):
    path = collection_path(prefix)
    if not path.exists():
        download(f"{SITE}/collections/{prefix}.json", path, timeout=90)
    return path


_COLLECTION_DATA = {}


def read_collection(prefix):
    if prefix not in _COLLECTION_DATA:
        _COLLECTION_DATA[prefix] = read_json(collection_path(prefix))
    return _COLLECTION_DATA[prefix]


def svg_from_collection(icon_id):
    prefix, name = icon_id.split(":", 1)
    data = read_collection(prefix)
    icons = data.get("icons") or {}
    aliases = data.get("aliases") or {}
    chain = [name]
    current = name
    while current in aliases:
        current = aliases[current].get("parent")
        if not current or current in chain:
            raise SystemExit(f"Invalid alias chain for {icon_id}")
        chain.append(current)
    if current not in icons:
        raise SystemExit(f"Icon is not present in collection {prefix}: {name}")
    icon = dict(icons[current])
    for alias_name in reversed(chain[:-1]):
        icon.update(aliases[alias_name])
    body = icon.get("body")
    if not body:
        raise SystemExit(f"Icon has no SVG body: {icon_id}")
    width = icon.get("width", data.get("width", 24))
    height = icon.get("height", data.get("height", 24))
    left = icon.get("left", data.get("left", 0))
    top = icon.get("top", data.get("top", 0))
    transforms = []
    rotate = int(icon.get("rotate", 0) or 0) % 4
    if rotate:
        transforms.append(f"rotate({rotate * 90} {float(left) + float(width) / 2:g} {float(top) + float(height) / 2:g})")
    if icon.get("hFlip"):
        transforms.append(f"translate({float(left) * 2 + float(width):g} 0) scale(-1 1)")
    if icon.get("vFlip"):
        transforms.append(f"translate(0 {float(top) * 2 + float(height):g}) scale(1 -1)")
    if transforms:
        body = f'<g transform="{" ".join(transforms)}">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{left} {top} {width} {height}">{body}</svg>')


def load_svg(icon_id, offline=False):
    path = cache_path(icon_id)
    if path.exists():
        return path.read_text(encoding="utf-8"), True
    prefix = icon_id.split(":", 1)[0]
    if collection_path(prefix).exists():
        svg = svg_from_collection(icon_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8")
        return svg, False
    if offline:
        raise SystemExit(f"Icon is not cached: {icon_id}")
    try:
        data = download(api_url(icon_id), path, timeout=25)
        return data.decode("utf-8"), False
    except Exception as api_error:
        try:
            ensure_collection(prefix)
            svg = svg_from_collection(icon_id)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg, encoding="utf-8")
            return svg, False
        except Exception as collection_error:
            raise SystemExit(f"SVG fetch failed for {icon_id}: {api_error}; collection fallback: {collection_error}")


def customize_svg(svg, color=None, size=None):
    if color and color != "currentColor":
        svg = svg.replace("currentColor", color)
    if size:
        size = str(size)
        if not re.match(r"^(?:\d+(?:\.\d+)?(?:px|em|rem|%)?|auto|none)$", size):
            raise SystemExit(f"Invalid SVG size: {size}")

        def set_root_size(match):
            tag = re.sub(r'\s(?:width|height)="[^"]*"', "", match.group(0))
            return tag.replace("<svg", f'<svg width="{size}" height="{size}"', 1)

        svg = re.sub(r"<svg\b[^>]*>", set_root_size, svg, count=1)
    return svg.strip()


def component_name(icon_id):
    return "".join(part.capitalize() for part in re.split(r"[:-]", icon_id) if part)


def jsx_svg(svg):
    replacements = {
        "stroke-width": "strokeWidth", "stroke-linecap": "strokeLinecap",
        "stroke-linejoin": "strokeLinejoin", "stroke-dasharray": "strokeDasharray",
        "stroke-dashoffset": "strokeDashoffset", "stroke-miterlimit": "strokeMiterlimit",
        "fill-rule": "fillRule", "clip-rule": "clipRule", "clip-path": "clipPath",
        "stop-color": "stopColor", "stop-opacity": "stopOpacity", "fill-opacity": "fillOpacity",
        "stroke-opacity": "strokeOpacity", "color-interpolation-filters": "colorInterpolationFilters",
    }
    for source, target in replacements.items():
        svg = svg.replace(source + "=", target + "=")
    return svg


def format_icon(catalog, icon_id, fmt, color="currentColor", size=None, offline=False):
    prefix, name = icon_id.split(":", 1)
    if fmt == "id":
        return icon_id
    if fmt == "url":
        return api_url(icon_id, color, size)
    if fmt == "html":
        style = "" if color == "currentColor" else f' style="color: {color}"'
        return f'<span class="iconify" data-icon="{icon_id}" data-inline="false"{style}></span>'
    if fmt == "css":
        return f"background: url('{api_url(icon_id, color, size)}') no-repeat center center / contain;"
    if fmt == "unocss":
        return f'<div class="i-{icon_id}" />'
    if fmt == "unocss-attributify":
        return f'<div i-{icon_id} />'
    if fmt == "unplugin":
        return f"import {component_name(icon_id)} from '~icons/{prefix}/{name}'"

    svg = customize_svg(load_svg(icon_id, offline=offline)[0], color, size)
    if fmt in {"svg", "pure-jsx"}:
        return svg
    if fmt == "data_url":
        encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        return "data:image/svg+xml;base64," + encoded
    if fmt in {"jsx", "tsx"}:
        name_js = component_name(icon_id)
        props = "props" if fmt == "jsx" else "props: React.SVGProps<SVGSVGElement>"
        body = jsx_svg(svg)
        body = re.sub(r"<svg\b([^>]*)>", r"<svg\1 {...props}>", body, count=1)
        import_line = "" if fmt == "jsx" else "import type React from 'react'\n\n"
        return f"{import_line}export function {name_js}({props}) {{\n  return (\n    {body}\n  )\n}}\n"
    if fmt in {"vue", "vue-ts"}:
        script = "<script setup lang=\"ts\">\n</script>\n\n" if fmt == "vue-ts" else ""
        return f"{script}<template>\n  {svg}\n</template>\n"
    if fmt == "svelte":
        return svg + "\n"
    raise SystemExit(f"Unsupported format: {fmt}")


def print_search(result, as_json=False):
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"QUERY={result['query']}  ALIAS={result['alias']}  VARIANT={result['variant']}  DIRECT={result['totalDirectMatches']}")
    for i, icon in enumerate(result["icons"], 1):
        marker = "*" if icon["preferred"] else " "
        print(f"{i:02d}{marker} {icon['id']:<42} {icon['variant']:<8} {icon['collection']}  [{icon['license']}]")


def command_precache(catalog, args):
    candidates = []
    for entry in catalog.aliases.values():
        for icon_id in entry.get("prefer", []):
            if catalog.valid_icon(icon_id):
                if icon_id not in candidates:
                    candidates.append(icon_id)
                break
    candidates = candidates[:args.limit]
    CACHE.mkdir(parents=True, exist_ok=True)
    prefixes = sorted({i.split(":", 1)[0] for i in candidates if not cache_path(i).exists()})
    for prefix in prefixes:
        if not collection_path(prefix).exists():
            try:
                path = ensure_collection(prefix)
                print(f"COLLECTION  {prefix} :: {path.stat().st_size} bytes")
            except Exception as exc:
                print(f"COLLECTION  {prefix} :: download failed: {exc}")

    def fetch(icon_id):
        try:
            _, cached = load_svg(icon_id, offline=False)
            return icon_id, "cached" if cached else "downloaded", None
        except SystemExit as exc:
            return icon_id, "failed", str(exc)

    counts = {"cached": 0, "downloaded": 0, "failed": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for icon_id, status, error in pool.map(fetch, candidates):
            counts[status] += 1
            print(f"{status.upper():<10} {icon_id}" + (f" :: {error}" if error else ""))
    print(json.dumps({"requested": len(candidates), **counts}, ensure_ascii=False))
    return 0 if counts["failed"] == 0 else 1


def main():
    parser = argparse.ArgumentParser(description="Search Iconify metadata and cache SVG icons locally.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("stats")
    refresh = sub.add_parser("refresh")
    refresh.add_argument("--timeout", type=int, default=60)
    fetch_collection = sub.add_parser("fetch-collection")
    fetch_collection.add_argument("prefix")
    search = sub.add_parser("search")
    search.add_argument("query")
    search.add_argument("--collection")
    search.add_argument("--category")
    search.add_argument("--variant", choices=list(STYLE_WORDS))
    search.add_argument("--limit", type=int, default=20)
    search.add_argument("--include-deprecated", action="store_true")
    search.add_argument("--json", action="store_true")
    get = sub.add_parser("get")
    get.add_argument("icon", help="prefix:name or a Chinese/English search phrase")
    get.add_argument("--format", default="svg", choices=["id", "url", "svg", "pure-jsx", "html", "css", "data_url", "jsx", "tsx", "vue", "vue-ts", "svelte", "unplugin", "unocss", "unocss-attributify"])
    get.add_argument("--color", default="currentColor")
    get.add_argument("--size")
    get.add_argument("--variant", choices=list(STYLE_WORDS))
    get.add_argument("--collection")
    get.add_argument("--offline", action="store_true")
    get.add_argument("--out")
    get.add_argument("--json", action="store_true")
    pre = sub.add_parser("precache")
    pre.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    if args.command == "refresh":
        DATA.mkdir(parents=True, exist_ok=True)
        for name in ["collections.json", "collections-meta.json", "llms.txt"]:
            download(f"{SITE}/{name}", DATA / name, timeout=args.timeout)
            print(f"REFRESHED={DATA / name}")
        return 0

    catalog = Catalog()
    if args.command == "fetch-collection":
        if args.prefix not in catalog.by_id:
            raise SystemExit(f"Unknown collection: {args.prefix}")
        path = ensure_collection(args.prefix)
        print(json.dumps({"prefix": args.prefix, "path": str(path), "bytes": path.stat().st_size}, ensure_ascii=False))
        return 0
    if args.command == "stats":
        active = catalog.active()
        cached = list(CACHE.glob("*/*.svg")) if CACHE.exists() else []
        offline_collections = sorted((DATA / "collections").glob("*.json")) if (DATA / "collections").exists() else []
        print(json.dumps({
            "collections": len(active),
            "icons": sum(len(c.get("icons", [])) for c in active),
            "aliases": len(catalog.aliases),
            "cachedSvg": len(cached),
            "offlineCollections": len(offline_collections),
            "offlineCollectionIds": [p.stem for p in offline_collections],
            "metadata": str(META_FILE),
            "cache": str(CACHE),
        }, ensure_ascii=False, indent=2))
        return 0
    if args.command == "search":
        result = catalog.search(args.query, args.collection, args.category, args.variant, args.limit, args.include_deprecated)
        print_search(result, args.json)
        return 0 if result["icons"] else 1
    if args.command == "get":
        icon_id = catalog.resolve_icon(args.icon, args.variant, args.collection)
        code = format_icon(catalog, icon_id, args.format, args.color, args.size, args.offline)
        if args.out:
            out = Path(args.out).resolve()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(code + ("\n" if not code.endswith("\n") else ""), encoding="utf-8")
            print(json.dumps({"id": icon_id, "format": args.format, "out": str(out), "bytes": out.stat().st_size}, ensure_ascii=False))
        elif args.json:
            info = catalog.by_id[icon_id.split(":", 1)[0]]
            print(json.dumps({"id": icon_id, "format": args.format, "code": code, "collection": info.get("name"), "license": (info.get("license") or {}).get("title")}, ensure_ascii=False, indent=2))
        else:
            print(code)
        return 0
    if args.command == "precache":
        return command_precache(catalog, args)
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
