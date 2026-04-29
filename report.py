#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
report.py — تحويل تقرير JSON الوسيط إلى تقرير نصّي مُرتّب حسب الأولوية.
"""
from __future__ import annotations

import json
import time
from typing import Dict, Any

def build_text_report(intermediate_report_json: str, out_text_path: str) -> str:
    with open(intermediate_report_json, "r", encoding="utf-8") as f:
        rep = json.load(f)

    new = rep.get("new", [])
    deleted = rep.get("deleted", [])
    changed = rep.get("changed", [])

    high = [c for c in changed if c.get("severity") == "high"]
    med  = [c for c in changed if c.get("severity") == "medium"]
    low  = [c for c in changed if c.get("severity") == "low"]

    lines = []
    lines.append("==============================================")
    lines.append(" File Integrity Monitor (Python) — v2 Report")
    lines.append(f" Generated at: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    lines.append("==============================================\n")

    lines.append("== عناصر جديدة (NEW) ==")
    lines += [f" + {p}" for p in new] or [" (لا يوجد)"]
    lines.append("")

    lines.append("== عناصر محذوفة (DELETED) ==")
    lines += [f" - {p}" for p in deleted] or [" (لا يوجد)"]
    lines.append("")

    def _dump_changes(title: str, items):
        lines.append(title)
        if not items:
            lines.append(" (لا يوجد)\n")
            return
        for c in items:
            lines.append(f" * {c['path']}")
            diffs = c.get("diffs", {})
            for k, d in diffs.items():
                lines.append(f"    - {k}: {d.get('old')} → {d.get('new')}")
            lines.append("")
    _dump_changes("== تغييرات عالية الأولوية ==", high)
    _dump_changes("== تغييرات متوسطة الأولوية ==", med)
    _dump_changes("== تغييرات منخفضة/معلوماتية ==", low)

    lines.append("== ملحوظات ==")
    lines.append("- قد تظهر إعادة تسمية كـ (DELETED + NEW). يمكن دعم اكتشافها عبر ثبات inode عند الطلب.")
    lines.append("- إن كان SHA256 مفعّلًا في الـ Baseline فسيُقارن تلقائيًا.\n")

    content = "\n".join(lines)
    with open(out_text_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✔ Final text report: {out_text_path}")
    return out_text_path
