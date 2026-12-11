#!/usr/bin/env python3
"""Minimal shared helpers for the few LuCI view patches with interactive/DOM enhancements."""

from __future__ import annotations

from pathlib import Path


def css_to_js(lines: list[str], indent: str = "\t\t\t\t") -> str:
    return " +\n".join(indent + repr(line + "\n") for line in lines)


def ensure_po_entry(js_path: Path, po_name: str, msgid: str, msgstr: str) -> None:
    for parent in list(js_path.parents)[3:8]:
        for lang in ("zh_Hans", "zh-cn"):
            cand = parent / "po" / lang / po_name
            if cand.is_file():
                po = cand.read_text(encoding="utf-8")
                if f'msgid "{msgid}"' not in po:
                    cand.write_text(po + f'\nmsgid "{msgid}"\nmsgstr "{msgstr}"\n', encoding="utf-8")
                return
