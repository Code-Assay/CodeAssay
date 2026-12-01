import xml.etree.ElementTree as ET
from datetime import date
from xml.sax.saxutils import escape

_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
_MAX_ENTRIES = 50000


def _xml_safe(text: str) -> bool:
    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)


def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
    path = entry.get("path")
    if not isinstance(path, str) or not path.startswith("/") or not _xml_safe(path):
        raise ValueError(f"path must start with '/' and hold no control characters: {path!r}")
    if path in seen:
        raise ValueError(f"duplicate path: {path!r}")
    seen.add(path)
    fields: list[tuple[str, str]] = []
    if "lastmod" in entry:
        lastmod = entry["lastmod"]
        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
            raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
        date.fromisoformat(lastmod)
        fields.append(("lastmod", lastmod))
    if "changefreq" in entry:
        if entry["changefreq"] not in _CHANGEFREQS:
            raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
        fields.append(("changefreq", entry["changefreq"]))
    if "priority" in entry:
        priority = entry["priority"]
        if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
            raise ValueError(f"priority must be between 0.0 and 1.0: {priority!r}")
        fields.append(("priority", format(priority, ".1f")))
    return fields


def build_sitemap(entries: list[dict], base_url: str) -> str:
    if (not (base_url.startswith("http://") or base_url.startswith("https://")) or base_url.endswith("/")
            or not _xml_safe(base_url)):
        raise ValueError(f"invalid base_url: {base_url!r}")
    if len(entries) > _MAX_ENTRIES:
        raise ValueError("a sitemap may hold at most 50000 entries")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{_NS}">']
    seen: set[str] = set()
    for entry in entries:
        fields = _validate(entry, seen)
        fields.insert(0, ("loc", base_url + entry["path"]))
        lines.append("  <url>")
        lines.extend(f"    <{name}>{escape(value)}</{name}>" for name, value in fields)
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def parse_sitemap(xml_text: str) -> list[dict]:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError("sitemap is not well-formed XML") from exc
    if root.tag != f"{{{_NS}}}urlset":
        raise ValueError("root element must be a sitemap urlset")
    result = []
    for url in root.findall(f"{{{_NS}}}url"):
        loc = url.find(f"{{{_NS}}}loc")
        if loc is None:
            raise ValueError("url element without loc")
        item = {"loc": loc.text or ""}
        for name in ("lastmod", "changefreq", "priority"):
            child = url.find(f"{{{_NS}}}{name}")
            if child is not None:
                item[name] = float(child.text) if name == "priority" else (child.text or "")
        result.append(item)
    return result
