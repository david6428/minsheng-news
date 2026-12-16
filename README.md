# 民生在地新聞（Claude建 2026-12-16）

換稿只改資料，不改程式：
1. 新的一輪新聞寫成 JSON（格式照 data/current.json），每則一張照片放 images/hero_<id>.jpg。
2. 執行 `python3 build.py rotate 新的一輪.json`：舊的一輪自動移到舊聞（不放照片）。
3. 改 data/config.json 的大框（hero）、跑馬燈（ticker）、最後查核說明。
4. 推上 GitHub，網站自動檢查並更新；檢查沒過（少於 30 則、少五區頭條、照片重複、缺來源或圖說）就不會更新。

網站規則：站名「民生在地新聞」；不重複、不留白、沒有假按鈕；照片只用真實照片並寫明出處授權。
