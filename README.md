# 民生在地新聞（Claude建 2026-12-16）

換稿只改資料，不改程式：
1. 新的一輪新聞寫成 JSON（格式照 data/current.json），每則一張照片放 images/hero_<id>.jpg。
2. 執行 `python3 build.py rotate 新的一輪.json`：舊的一輪自動移到舊聞（不放照片）。
3. 改 data/config.json 的大框（hero）、跑馬燈（ticker）、最後查核說明。
4. 推上 GitHub，網站自動檢查並更新；檢查沒過（少於 30 則、少五區頭條、照片重複、缺來源或圖說）就不會更新。

網站規則：站名「民生在地新聞」；不重複、不留白、沒有假按鈕；照片只用真實照片並寫明出處授權。

## 發布方式（Claude 2026-12-21 實查）
- 公開網址：https://david6428.github.io/minsheng-news/ ，實際由 **gh-pages 分支** 提供（GitHub 的 pages build）。main 的 Actions 部署每次都會被 github-pages 環境保護擋下（失敗是正常的，不影響網站）。
- 發布步驟：`python3 build.py` → 把 `site/` 全部內容覆蓋到 gh-pages 分支根目錄 → push gh-pages。
- 每則新聞會產生單篇頁 `a/<id>.html`，sitemap.xml 自動列出；Google Search Console 已用 `google0f2b3e1f7e34f48c.html` 驗證（李導的 Google 帳號），**這個檔不要刪**。
- 回滾：gh-pages 退回前一個 commit 即可（2026-12-21 前的版本是 46dc101）。

## GEO（讓 AI 搜尋找得到、會引用）— Claude 2026-12-25
- build 自動產生：robots.txt（逐一列出歡迎的 AI 爬蟲）、sitemap.xml（含圖片）、llms.txt、llms-full.txt、每則 a/<id>.md（Markdown 版）、IndexNow 金鑰檔 <key>.txt。
- 單篇頁加：麵包屑結構化資料、地點（有地址的）、robots max-snippet、article 發布/更新時間。全部在 <head>，版面不動。
- 內容更新日期看 data/config.json 的 `updated`（rotate 換稿時自動改成當天），不再每次 build 就變今天。
- 推上 gh-pages 後到 1 號跑 IndexNow 通知 Bing（見共用技能 site-geo）。
