# log

> 2026-12-10 自 life-os `3_resources/H_Digital-Management/slide-photo-automation/log.md` 遷入（專案升格獨立 repo 後，活動記錄統一記這裡；內容原樣保留）。Route A（Shortcuts）研究細節另見 `docs/route-a-shortcuts.md`。

## System Log

- 2026-10-24 15:29 [sys] life-os 建立 slide-photo-automation/ 子資料夾，開始 research slides 拍照後處理自動化

## Activity Log

### 2026-10-24 — 研究日（兩路線 → 轉向 web app）

- 從 Notion Records_Main 條目（2026-10-23）展開研究：盤點現況手動流程（手機 app 補正 → Mac resize 長邊 1000px → 合成 PDF），列出兩條候選路線——A. iPhone Shortcuts「掃描文件」一條龍、B. Mac 端 OpenCV+sips 收尾腳本，暫傾向 A
- 15:34 [flow] 畫出提案工作流 v1（A 主線 Shortcuts 一條龍、B fallback Mac 腳本，終點同一歸檔資料夾），標記 SCAN/RZ 兩個待驗證點（圖現存 `docs/route-a-shortcuts.md`）
- 15:42 [shortcuts] 參考 Mac Resize JPG Compress Photos（402 次執行）把壓縮併入路線 A：Resize 只縮不放大 → JPEG 品質 0.3487 → 製作 PDF（品質慣例沿用至今＝預設 35%）
- 15:51 [shortcuts] 建立 Scan Slides to PDF v1（5 actions：scan.document → resize 1000 → JPEG 0.3487 → makepdf → save 問位置），匯入完成（Z_PK 97）、結構比對通過
- 16:10 [research] 查明掃描文件生態：Mac 版 Shortcuts 無此動作（Unknown Action 是預期行為）；它是 iOS 17+ Files 動作、輸出掃進 Files 資料夾的 PDF，社群（Cassinelli/HeyDingus/Actions app）一致反映下游不好接、常走「掃進資料夾 → Get Contents of Folder」繞路。確認現行掃描 app 為 vFlat Scan（com.voyagerx.scanner）
- 16:26 [research] Boyo 在 iPhone 建「Scan Document」probe 同步回來，讀 blob 拿到鐵證：真 identifier 是 com.apple.DocumentsApp.ScanDocument（Files 的 App Intent，非 is.workflow.actions 家族）；probe 用全預設值故參數區為空
- 16:29 [research] ScanDocument intent 在編輯器零參數（純「開掃描 UI」行為），存哪無法從參數控制——只能「事後撈檔」。路線 A 評估至此轉向（詳見 docs/route-a-shortcuts.md）
- 16:38 [web] 方向改定：Boyo 給 40 張 iPhone 16 直出 4032×3024（IMG_54xx 連拍）當測例，需求＝整批匯入 → 補正 → 一個 PDF。改做本地單檔 web app slides2pdf.html（拖入縮圖牆/拖曳排序/旋轉/四角編輯器/OpenCV.js 自動偵測+手動拖角 fallback/warp+長邊 1000+品質 0.35/jsPDF 合成下載）；OpenCV 偵測在 900px 縮圖做、warp 在 1600px 做、輸出再縮目標長邊
- 16:48 [web] Boyo 實測踩到 Safari Page Unresponsive：OpenCV 10MB WASM 首次編譯卡死主執行緒。重構：所有 cv 工作搬進 Web Worker（inline script → Blob Worker，主頁面零卡頓），detect+warp 都走 worker message queue（ImageData transferable 往返），warp 改 INTER_CUBIC+BORDER_REPLICATE；修掉 contour Mat 漏 delete
- 16:52 [web] 四角編輯器圖片爆版（Safari 對 #stage img 的 CSS max 縮放處理不可靠）。改為 JS 明定顯示尺寸（92vw/74vh 內等比縮、img.style.width 直寫），handles/canvas 座標全改 getBoundingClientRect 為準，加 resize 監聽；順手補回重構時弄丟的 editCorners 初始化
- 17:08 [debug] 接手前狀態整併：自動偵測 0/40——已用 Pillow+numpy 排除照片因素（slides 佔 frame 40-60%、暗邊、亮四邊形存在），問題在管線且錯誤被 console 吞掉

### 2026-10-25 — 破關＋升格獨立 repo＋部署

- 11:04 [fix] hermes-pi5 瀏覽器實測追出 0/40 雙根因（見 README 踩坑 1/2）：findContours 容器誤用 Mat、drawImage 缺縮放尺寸＝中央裁切。修正＋主路線改 Otsu 亮區分割（Canny 降 fallback）、失敗訊息顯示到 status 列。瀏覽器端 5/5 命中，端到端 PDF 輸出正常
- 11:04 [poc] Pi5 起 PoC 站（:8000），Python/OpenCV 獨立管線（後成 tools/batch_convert.py）對同批測資 5/5 命中，與瀏覽器版交叉驗證一致
- 11:05 [sys] 專案升格獨立 repo（Boyo 指示）：修正後版 slides2pdf.html 遷入本 repo，life-os 僅留研究記錄
- 15:40 [rename] Boyo 命名定案 **shot2pdf**（不限 slides，發票/文件也用）：repo 改名 poyao-wang/shot2pdf，工具列加版本 badge（每改必 bump）；Boyo 走 Pi5 :8000 實測逐版迭代
- 15:41 [iter] v0.2.1–v0.5.8 迭代收口：jsPDF mediaBox 錯亂重寫 export（每頁帶自己尺寸+orientation）；縮圖校正後預覽+contain 不裁切；產出 ZIP（三位序號）+自動檔名 YYYYMMDDThhmmss；旋轉變形修復（drawImage 雙重 swap）；邊拖柄「四邊角度鎖定」直線交點解（法向量 typo 修 v0.4.3）；px/品質改 preset+custom radio（品質改 1-100 百分比整數、輸入紅框檢查+匯出夾值）；拉柄放大 1.5 倍+隨邊角度旋轉；♻️ 全部重設（含確認）
- 15:42 [deploy] 部署 GitHub Pages：repo 轉 public（Boyo 核可，內容僅工具無敏感資料）→ https://poyao-wang.github.io/shot2pdf/shot2pdf.html ，push main 自動部署（30-60s）；v0.5.8 為第一個上線版；README 踩坑清單補到 8 條

### 2026-11-12 — v0.5.12–v0.5.13（hermes-cloud）

- 21:20 [iter] favicon＋apple-touch-icon（Boyo 用 Gemini 生成四角拉柄風格圖；.gitignore *.png 需加 icon 白名單例外才進得了 repo）＋iOS Safari 防縮放與禁止選取（viewport maximum-scale、touch-action: manipulation、gesture/dblclick guard、全域 user-select none）——pattern 取自 notion-todoist-sync UI；iPhone 上長按不再選取圖片/文字、雙擊捏合不縮放

### 2026-12-10 — 文件遷移

- 文件統一：本 log 自 life-os 遷入；Route A 研究與工作流圖整理進 `docs/route-a-shortcuts.md`。life-os 側降級為索引頁 `notes/shot2pdf.md`，原資料夾拆除
