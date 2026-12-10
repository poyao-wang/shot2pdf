# Route A：iPhone Shortcuts「掃描文件」一條龍（緩置）

> 狀態：**緩置**（2026-10-25 定案）。主工具改走本 repo 的單檔 web app（`shot2pdf.html`）。
> 本文件保留當年的研究結論與工作流提案，日後若 ScanDocument 生態改善可從這裡續。

## 原始構想

拍完 slides 當場在手機出 PDF（掃描 → resize → 壓縮 → 合成 → 存 iCloud Drive），消掉「傳 MacBook」瓶頸；Mac 端 OpenCV 腳本當 fallback（Route B，後來獨立成 `tools/batch_convert.py`）。

## 實證發現（2026-10-24，為什麼緩置）

1. **`com.apple.DocumentsApp.ScanDocument` 是 Files app 的 App Intent**，不是 `is.workflow.actions` 家族——Mac 版 Shortcuts 動作庫裡沒有它（Unknown Action 是預期行為）
2. **編輯器裡零參數**：intent 是純「開掃描 UI」行為，掃描品質／存哪裡都無法從參數控制（Boyo 在 iPhone 建 probe 讀 blob 的鐵證）
3. **輸出只能事後撈**：掃完落地 Files／iCloud Drive 資料夾，下游要「掃進資料夾 → Get Contents of Folder」繞路——社群（Cassinelli／HeyDingus／Actions app）一致反映不好接
4. 當下掃描 app 慣用的是 vFlat Scan（`com.voyagerx.scanner`），ScanDocument 的校正品質也待實測

→ 「掃描後直接 resize 一條龍」的設計無法落地，路線轉向 web app（同日 16:38 起見 log.md）。

## 工作流提案 v1（mermaid）

> 預覽：VS Code `bierner.markdown-mermaid` 插件，或貼到 mermaid.live。

```mermaid
---
config:
  layout: elk
---
flowchart TD
    START([上課 開始拍 slides]) --> DEC{Shortcuts 掃描文件<br>這堂課適用？}
    DEC -->|適用 預設路線| SCAN
    DEC -->|不適用 品質不足或臨時狀況| SHOOT

    subgraph RTA[路線 A · iPhone Shortcuts 一條龍]
        SCAN["掃描文件<br>自動快門＋四角偵測＋透視校正<br>多頁連拍"] --> RZ["Resize Image<br>只縮不放大<br>目標 1000px"]
        RZ --> CMP["Convert to JPEG<br>品質 ~0.35 壓縮"]
        CMP --> MKPDF["製作 PDF<br>多頁合成"]
        MKPDF --> NAME["命名 YYYY-MM-DD 課程名"]
        NAME --> SAVE["存 iCloud Drive 歸檔資料夾"]
    end

    subgraph RTB[路線 B · Mac 收尾腳本 fallback]
        SHOOT["iPhone 相簿原始照片"] --> TRANS["AirDrop 或 iCloud 相簿<br>進 Mac watched folder"]
        TRANS --> CV["slides2pdf 腳本<br>OpenCV 透視校正"]
        CV --> SIPS["sips -Z 1000"]
        SIPS --> IMG2PDF["img2pdf 多頁合成"]
    end

    SAVE --> SYNC["iCloud Drive 自動同步到 MacBook"]
    SYNC --> ARCHIVE["PDF 歸檔完成"]
    IMG2PDF --> ARCHIVE

    classDef verify fill:#fff3bf,stroke:#e8590c,color:#1f1f1f,stroke-dasharray:5 5
    class SCAN,MKPDF verify
```

當年剩兩個待驗證點：SCAN 校正品質、MKPDF 是否對內嵌圖像二次壓縮。壓縮慣例不用猜——沿用 `Mac Resize JPG Compress Photos`（402 次執行）實測：品質 0.3487（≈本工具預設 35%）、只縮不放大。

## 原型資產

- `route-a/build_scan_slides_v1.py` — 「Scan Slides to PDF v1」shortcut 的建置腳本（5 actions：scan.document → resize 1000 → JPEG 0.3487 → makepdf → save 問位置；Z_PK 97 匯入驗證過）
- shortcut 的 sqlite 讀取／build／sign／import 工法在 life-os `3_resources/H_Digital-Management/mac-related/apple-shortcuts/`（knowhow 不在這個 repo）
- 匯出的 .shortcut binary 當年只在本地未進版控，需要時用腳本重建
