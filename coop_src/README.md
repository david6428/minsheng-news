# 異業合作模式專欄（Claude建 2026-12-30）

李導 2026-12-30 13:53 原話：「有一些我们提案的内容，企划案，其实你就放在那个民生在地新闻其中一页，图文都弄好，案例也做好…你给他网址就好了…不同的厂商就会有不同的提案的模式…可以有一个专栏…有 ABCDE…以后流量多了以后，这种商业机密就不要让人家知道，只要给厂商有兴趣的厂商看就好了。」
13:55：「内容不要乱做…有哪一些作品，自己去整理好」

## 怎麼改
- 內容與照片都在 `tools/build_coop.py` 上方的 MODES、PHOTO。加一種合作模式＝加一筆。
- 內容只寫李導講過的合作方式（每筆 src 寫來源日期）；照片只用 PHOTO 表（李導作品照對照表），同一張不用在兩個模式；作品目錄更新後，案例照片從目錄換。
- 產生：`python3 tools/build_coop.py site` → 把 `site/coop/` 放進 gh-pages 根目錄 `coop/`。
- 公開網址：https://david6428.github.io/minsheng-news/coop/

## 以後改成「只給廠商看」（現在先不做，李導說再做）
1. `PRIVATE=1 PRIVATE_DIR=<隨機字串> python3 tools/build_coop.py site`：頁面放到不公開的網址、每頁 noindex、不產 llms-coop.txt。
2. gh-pages 刪掉舊的 `coop/`，sitemap.xml、llms.txt 拿掉 coop 那幾行，首頁不放連結。
3. 開發信範本與共用技能裡的網址換成新的不公開網址。
4. 注意：GitHub Pages 沒有密碼功能，不公開網址只是「搜尋不到、沒有連結」，拿到網址的人還是看得到。
