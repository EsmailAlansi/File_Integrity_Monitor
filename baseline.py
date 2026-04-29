#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
baseline.py — إنشاء Baseline ثابت بصيغة JSON لمراقبة سلامة الملفات
"""
from __future__ import annotations

import os
import stat
import pwd
import grp
import hashlib
import json
import time
from typing import Dict, Any, Iterable, Optional

VERSION = "2.0"

PRUNE_IF_ROOT = {"/proc", "/sys", "/dev", "/run"}

def _iter_paths(root: str) -> Iterable[str]:
    """يمرّ تكراريًا على جميع العناصر بدءًا من root باستخدام os.scandir (أسرع من os.walk في كثير من الحالات)."""
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    full = entry.path
                    yield full
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(full)
        except PermissionError:
            # تخطّ الأدلة غير المسموح بها
            continue
        except FileNotFoundError:
            # ربما تم حذف العنصر أثناء المسح
            continue

def _sha256(path: str) -> Optional[str]:
    """يحسب SHA-256 لملف عادي. يعيد None عند الفشل."""
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

def _file_info(path: str, enable_hash: bool = False) -> Optional[Dict[str, Any]]:
    """يجمع خصائص العنصر باستخدام lstat (لا يتبع الروابط الرمزية)."""
    try:
        st = os.lstat(path)
    except (FileNotFoundError, PermissionError, OSError):
        return None

    mode = st.st_mode
    if stat.S_ISDIR(mode):
        ftype = "dir"
    elif stat.S_ISREG(mode):
        ftype = "file"
    elif stat.S_ISLNK(mode):
        ftype = "symlink"
    elif stat.S_ISCHR(mode):
        ftype = "char"
    elif stat.S_ISBLK(mode):
        ftype = "block"
    elif stat.S_ISFIFO(mode):
        ftype = "fifo"
    elif stat.S_ISSOCK(mode):
        ftype = "socket"
    else:
        ftype = "other"

    try:
        user = pwd.getpwuid(st.st_uid).pw_name
    except KeyError:
        user = st.st_uid
    try:
        group = grp.getgrgid(st.st_gid).gr_name
    except KeyError:
        group = st.st_gid

    info: Dict[str, Any] = {
        "path": path,
        "type": ftype,
        "inode": int(st.st_ino),
        "mode": oct(st.st_mode & 0o777),
        "nlink": int(st.st_nlink),
        "user": user,
        "group": group,
        "size": int(st.st_size),
        "mtime": float(st.st_mtime),
        "symlink_target": None,
        "sha256": None,
    }

    if ftype == "symlink":
        try:
            info["symlink_target"] = os.readlink(path)
        except OSError:
            info["symlink_target"] = None

    if enable_hash and ftype == "file":
        info["sha256"] = _sha256(path)

    return info

def create_baseline(root: str, out_file: str, enable_hash: bool = False) -> None:
    """يبني Baseline ويكتبه إلى out_file بصيغة JSON (قائمة كائنات)."""
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise NotADirectoryError(f"المسار ليس دليلًا: {root}")

    items = []
    # استثناء أنظمة الملفات الضجيج إذا كان الجذر '/'
    exclude = set()
    if os.path.abspath(root) == "/":
        exclude = PRUNE_IF_ROOT

    for path in _iter_paths(root):
        # تخطّي المسارات الإفتراضية إن كنا في /
        if exclude and any(os.path.abspath(path).startswith(e + os.sep) or os.path.abspath(path) == e for e in exclude):
            continue
        info = _file_info(path, enable_hash=enable_hash)
        if info is not None:
            items.append(info)

    items.sort(key=lambda x: x["path"])

    payload = {
        "version": VERSION,
        "root": root,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hash_enabled": bool(enable_hash),
        "items": items,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_file)), exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"✔ Baseline محفوظ: {out_file}  (عدد العناصر: {len(items)})")
