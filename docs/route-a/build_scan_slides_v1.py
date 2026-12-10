#!/usr/bin/env python3
"""Scan Slides to PDF v1 —— slide-photo-automation 路線 A 的最小原型

目的：在 iPhone 上驗證兩件事
  1. 「掃描文件」的透視校正品質（vs 現用手機 app）
  2. resize + Convert JPEG 之後，Make PDF 會不會再二次壓縮

設計（刻意最小，全部用已知 identifier，唯 scan.document 待實測）：
  1. scan.document        掃描文件（無參數，走預設 UI，多頁由掃描 UI 控制）
  2. image.resize         寬 1000（沿用 Mac Resize JPG Compress Photos 慣例；v1 不做只縮不放大 guard）
  3. image.convert        JPEG 品質 0.3487（402 次驗證過的口味）
  4. makepdf              多頁合成
  5. documentpicker.save  AskWhereToSave=true，v1 手動選位置（檔名在對話框改）
                          —— v2 才做自動命名 + 存固定 iCloud 資料夾

用法：python3 build_scan_slides_v1.py
"""
import sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "apple-shortcuts" / "build"))
from shortcut_kit import act, write_shortcut

NAME = "Scan Slides to PDF v1"

U1 = "A1000001-0000-0000-0000-000000000001"

actions = [
    act("scan.document", UUID=U1),
    act("image.resize",
        UUID="A1000002-0000-0000-0000-000000000002",
        WFImage={"Value": {"OutputName": "Scanned Document",
                           "OutputUUID": U1,
                           "Type": "ActionOutput"},
                 "WFSerializationType": "WFTextTokenAttachment"},
        WFImageResizeWidth="1000"),
    act("image.convert",
        UUID="A1000003-0000-0000-0000-000000000003",
        WFInput={"Value": {"OutputName": "Resized Image",
                           "OutputUUID": "A1000002-0000-0000-0000-000000000002",
                           "Type": "ActionOutput"},
                 "WFSerializationType": "WFTextTokenAttachment"},
        WFImageCompressionQuality=0.3487,
        WFImageFormat="JPEG"),
    act("makepdf",
        UUID="A1000004-0000-0000-0000-000000000004",
        WFInput={"Value": {"OutputName": "Converted Image",
                           "OutputUUID": "A1000003-0000-0000-0000-000000000003",
                           "Type": "ActionOutput"},
                 "WFSerializationType": "WFTextTokenAttachment"}),
    act("documentpicker.save",
        WFInput={"Value": {"OutputName": "PDF",
                           "OutputUUID": "A1000004-0000-0000-0000-000000000004",
                           "Type": "ActionOutput"},
                 "WFSerializationType": "WFTextTokenAttachment"},
        WFAskWhereToSave=True),
]

write_shortcut(actions, NAME, glyph=59446, color=946986751,
               input_classes=["WFImageContentItem"])
