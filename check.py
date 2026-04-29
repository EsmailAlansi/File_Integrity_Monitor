#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py — أخذ لقطة حالية ومقارنتها مع Baseline، وإخراج تقرير JSON وسيط
"""
from __future__ import annotations

import os
import json
import time
from typing import Dict, Any, Tuple

from baseline import create_baseline, _file_info, _iter_paths, PRUNE_IF_ROOT  # إعادة استخدام المنطق

def _load_baseline(baseline_file: str) -> Dict[str, Any]:
    with open(baseline_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    # خرائط للوصول السريع
    base_map = {it["path"]: it for it in data.get("items", [])}
    return {"meta": data, "map": base_map}

HIGH = {"type", "inode", "mode", "user", "group", "sha256"}
MED  = {"nlink", "size", "mtime", "symlink_target"}
# أي حقول أخرى تُعتبر معلومات/منخفضة

def _snapshot(root: str, enable_hash: bool) -> Dict[str, Any]:
    """يبني لقطة سريعة بنفس الحقول المستخدمة في baseline."""
    root = os.path.abspath(root)
    items = []
    exclude = set()
    if os.path.abspath(root) == "/":
        exclude = PRUNE_IF_ROOT

    for path in _iter_paths(root):
        if exclude and any(os.path.abspath(path).startswith(e + os.sep) or os.path.abspath(path) == e for e in exclude):
            continue
        info = _file_info(path, enable_hash=enable_hash)
        if info is not None:
            items.append(info)

    items.sort(key=lambda x: x["path"])
    return {
        "version": "2.0",
        "root": root,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hash_enabled": bool(enable_hash),
        "items": items,
    }

def _compare(base_map: Dict[str, Any], snap_map: Dict[str, Any]) -> Dict[str, Any]:
    """يقارن خريطتين path->info ويُنتِج تقرير تغييرات."""
    new_paths = sorted(set(snap_map) - set(base_map))
    deleted_paths = sorted(set(base_map) - set(snap_map))

    changed = []
    for p in sorted(set(base_map).intersection(snap_map)):
        old = base_map[p]
        new = snap_map[p]
        diffs = {}
        for key in ("type","inode","mode","nlink","user","group","size","mtime","symlink_target","sha256"):
            if old.get(key) != new.get(key):
                diffs[key] = {"old": old.get(key), "new": new.get(key)}
        if diffs:
            # تحديد أولوية العنصر بناءً على أشد حقل تغيّر
            severity = "low"
            if any(k in diffs for k in HIGH):
                severity = "high"
            elif any(k in diffs for k in MED):
                severity = "medium"
            changed.append({"path": p, "diffs": diffs, "severity": severity})

    return {"new": new_paths, "deleted": deleted_paths, "changed": changed}

def run_check(root: str, baseline_file: str, snapshot_out: str, report_out: str) -> Tuple[str,str]:
    """ينشئ snapshot JSON ثم يُنتج تقريرًا وسيطًا JSON لنتائج المقارنة."""
    with open(baseline_file, "r", encoding="utf-8") as f:
        base_data = json.load(f)

    snap = _snapshot(root, enable_hash=bool(base_data.get("hash_enabled")))

    os.makedirs(os.path.dirname(os.path.abspath(snapshot_out)), exist_ok=True)
    with open(snapshot_out, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=2)

    base_map = {it["path"]: it for it in base_data.get("items", [])}
    snap_map = {it["path"]: it for it in snap.get("items", [])}

    comp = _compare(base_map, snap_map)

    with open(report_out, "w", encoding="utf-8") as f:
        json.dump(comp, f, ensure_ascii=False, indent=2)

    print(f"✔ Snapshot JSON: {snapshot_out}")
    print(f"✔ Intermediate Report JSON: {report_out}")
    return snapshot_out, report_out
