#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main.py — واجهة تفاعلية بسيطة لأداة مراقبة سلامة الملفات (Python v2)
"""
from __future__ import annotations

import os
import sys
import json
from pathlib import Path

from baseline import create_baseline
from check import run_check
from report import build_text_report

PROJECT_DIR = Path(__file__).resolve().parent
BASELINES = PROJECT_DIR / "Baselines"
REPORTS   = PROJECT_DIR / "Reports"
BASELINES.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

def default_baseline_name(root: str) -> str:
    base = os.path.basename(os.path.abspath(root.rstrip(os.sep))) or "root"
    return f"{base}_baseline.json"

def ask_path() -> str:
    try:
        p = input("أدخل المسار الكامل للجذر المراد مراقبته (مثال: /var/www): ").strip() or "/"
    except EOFError:
        p = "/"
    return p

def main():
    while True:
        os.system("clear" if os.name != "nt" else "cls")
        print("=" * 46)
        print("  File Integrity Monitor (Python) — v2")
        print("=" * 46)
        print("\n[1] إنشاء Baseline JSON")
        print("[2] تشغيل الفحص وإنتاج تقرير وسيط")
        print("[3] توليد تقرير نصّي نهائي")
        print("[q] خروج\n")
        opt = input("اختر خيارًا: ").strip().lower()

        if opt == "1":
            root = ask_path()
            bl_name = default_baseline_name(root)
            bl_path = BASELINES / bl_name
            enable_hash = (os.environ.get("ENABLE_HASH", "0") == "1")
            print(f"- سيُحفظ: {bl_path}")
            print(f"- SHA256 مفعّل؟ {'نعم' if enable_hash else 'لا'} (يمكنك export ENABLE_HASH=1 لتفعيله)")
            create_baseline(root, str(bl_path), enable_hash=enable_hash)
            input("تم. اضغط Enter للعودة للقائمة...")
        elif opt == "2":
            root = ask_path()
            bl_name = default_baseline_name(root)
            bl_path = BASELINES / bl_name
            if not bl_path.exists():
                print(f"❌ لا يوجد Baseline: {bl_path}")
                input("اضغط Enter للعودة..."); continue
            snap_json = REPORTS / "temp_snapshot.json"
            mid_report = REPORTS / "temp_report.json"
            run_check(root, str(bl_path), str(snap_json), str(mid_report))
            input("تم. اضغط Enter للعودة للقائمة...")
        elif opt == "3":
            mid_report = REPORTS / "temp_report.json"
            if not mid_report.exists():
                print(f"❌ لا يوجد تقرير وسيط: {mid_report}")
                input("اضغط Enter للعودة..."); continue
            out_name = input("أدخل اسم ملف التقرير النهائي (مثال: final_report.txt): ").strip() or "final_report.txt"
            out_path = REPORTS / out_name
            build_text_report(str(mid_report), str(out_path))
            print(f"✔ تم إنشاء التقرير: {out_path}")
            input("تم. اضغط Enter للعودة للقائمة...")
        elif opt == "q":
            print("وداعًا!"); return
        else:
            print("خيار غير صحيح."); input("اضغط Enter...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nتم الإنهاء.")
