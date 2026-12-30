# -*- coding: utf-8 -*-
"""民生在地新聞「異業合作模式」專欄產生器
Gemini 2.5-flash 初版：1 號 D:\\CLAUDE_COOP_PAGES_20261230_Claude建\\build_coop_gemini初版.py（規則卡第 24 條）
Claude 2026-12-30 修改：內容全換成李導講過的合作方式、照片只用作品照對照表上的李導作品、版面對齊民生在地新聞。

用法：python3 tools/build_coop.py 輸出資料夾
  產生 <輸出>/coop/index.html、<輸出>/coop/<slug>.html、<輸出>/coop/img/*.jpg、<輸出>/coop/llms-coop.txt
  PRIVATE=1 時：改放 <輸出>/<PRIVATE_DIR>/、全部 noindex、不寫 sitemap（以後只給廠商看時用，見 coop_src/README.md）
"""
import os, sys, json, html, shutil

BASE = "https://david6428.github.io/minsheng-news"
PHONE = "0916-681-299"; TEL = "0916681299"
PRIVATE = os.environ.get("PRIVATE") == "1"
DIR = os.environ.get("PRIVATE_DIR", "coop") if PRIVATE else "coop"
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coop_src")
UPDATED = "2026-12-30"

# 照片只能用《李導作品目錄_20261230_Claude建》A、B 類「可公開＝是」的作品（Drive id 142LC-NTfECn7a2YACIkC0IkfA3mzCp88）
# 目前只有 B1-01、B2-01（＋A1-01 得獎照只放團隊介紹）。其他模式不放圖，用文字卡；李導確認更多作品後再加。
PHOTO = {
 "b1-01.jpg": "作品 B1-01：咖啡機品牌形象片畫面",
 "b2-01.jpg": "作品 B2-01：momo 購物台《紅桃傳奇 光透珍珠美顏棒》畫面",
}

# 內容只寫李導講過的合作方式（來源日期寫在 src，不顯示）
MODES = [
 dict(slug="a-reciprocal", L="A", img="b1-01.jpg",
  t="互惠合作：先幫你拍、上新聞，不先談錢",
  seo="互惠合作｜先幫店家拍形象影片、上民生在地新聞專訪，不先談錢",
  d="第一次合作不先談錢：李大誠導演團隊先幫你拍形象影片、民生在地新聞做專訪，你提供優惠、贈品或產品給讀者，看到效果再談長期短影音。",
  lead="第一次合作，我們先不談錢。李大誠導演團隊先幫你拍一支形象影片，民生在地新聞幫你做一篇專訪；你提供店裡的優惠、贈品或產品，讓我們的讀者也拿到好康。看到效果，再談長期的短影音合作。",
  get=["一支形象影片，可以放在你的官網和社群","民生在地新聞專訪報導","你的優惠放進「地方好康」，讓讀者知道","合作滿意，再一起規劃長期短影音"],
  give=["店裡的優惠、贈品或產品（給讀者或活動用）","一段可以拍攝的時間和場地","願意分享你開店的故事"],
  steps=[("打給李導","說說你的店、你的產品。"),("先拍再寫","導演團隊到店拍形象影片，記者做專訪。"),("刊出一起看","影片和專訪刊出後，一起看效果。"),("滿意再談長期","想繼續，再規劃每個月的短影音。")],
  faq=[("真的不用付錢嗎？","第一次合作用優惠、贈品或產品交換，不收現金。"),("要提供多少產品？","依你的產品和活動大小不同，打給李導聊。"),("影片可以放在哪裡？","你的官網、社群、店裡螢幕都可以用。")],
  src="2026-12-06 統一合作模式；2026-12-22「先不談錢」互惠開發"),
 dict(slug="b-one-day", L="B", img=None,
  t="一日員工＋企業理念專訪",
  seo="一日員工＋企業理念專訪｜到店當一天員工，用 AI 改善最花時間的工作並拍成節目",
  d="我們到你店裡當一天員工，找出最花時間的工作，試著用簡單的 AI 工具改善，拍下前後差別，再做一篇企業理念專訪。正在做第一集，目前完全不收費。",
  lead="我們到你店裡當一天員工，找出最花時間的那件工作，試著用簡單的 AI 工具改善，把前後差別拍成節目；同時做一篇企業理念專訪，讓讀者知道你為什麼開這家店。現在正在做第一集，還沒有成片範例，所以目前完全不收費。",
  get=["現場找出最花時間的工作","建議並試做簡單的 AI 工具","前後差別拍成節目","企業理念專訪刊在民生在地新聞"],
  give=["讓我們跟店裡一天","告訴我們哪件工作最花時間","分享你的創業理念、最近的優惠、遇過最大的困難"],
  steps=[("打給李導","說說哪件事最花時間。"),("約一天到店","我們跟著做一天，看原本怎麼做。"),("拍攝與試做","找一個能用 AI 改善的步驟，現場試。"),("節目與專訪刊出","前後差別和你的故事一起刊出。")],
  faq=[("要付費嗎？","現在正在做第一集，完全不收費。"),("AI 工具會很難嗎？","只挑你自己用得來的，不用懂程式。"),("店裡的資料會被拍到嗎？","不能公開的資料不用拿出來，拍什麼、公開什麼先一起確認。")],
  src="2026-12-17 11:47 唯一開發話術；2026-12-13 統一四題"),
 dict(slug="c-consign", L="C", img=None,
  t="店家寄賣與通路合作",
  seo="店家寄賣與通路合作｜幫你的商品找到客人同一群的店家互相寄賣，並拍短片曝光",
  d="幫你的商品找到客人同一群、賣的東西不搶生意的店家互相寄賣，並把店家和商品拍成短片、上民生在地新聞。",
  lead="商品很好，卻只放在自己店裡賣？我們幫你找客人同一群、賣的東西不搶生意的店家，互相放貨寄賣，並把雙方的店和商品拍成短片曝光。像伴手禮適合放在民宿和觀光區的店，料理包適合放在一般店家。",
  get=["幫你找適合寄賣的店家和通路","商品與店家短片","民生在地新聞曝光","賣出後依合約抽成、按月對帳"],
  give=["常溫、好保存的商品（食品要有完整中文標示）","或是店裡一個可以放小貨架的空位","簽一份簡單的寄賣合約"],
  steps=[("打給李導","說說你的商品，或店裡的空位。"),("幫你配對","找客人同一群、商品不衝突的店家。"),("簽約上架","抽成比例、結帳日、退貨方式寫清楚。"),("拍片曝光","拍短片、上新聞，每月對帳。")],
  faq=[("抽成多少？","依商品毛利不同，寫在合約裡，打給李導談。"),("放貨的店要先付錢進貨嗎？","不用，賣出後再結帳。"),("食品可以寄賣嗎？","包裝食品要有完整的中文標示，標示不完整的不能上架。")],
  src="2026-12-06 通路寄賣（伴手禮放民宿觀光區、料理包放一般店家）；2026-12-21 店家互相寄賣"),
 dict(slug="d-live", L="D", img="b2-01.jpg",
  t="直播帶貨：產品就是報酬",
  seo="直播帶貨合作｜廠商提供產品當報酬，我們用直播和短影音幫你賣",
  d="你提供產品，產品就當作我們的報酬；我們用直播和短影音幫你推廣、銷售。第一次先免費做，你滿意再談長期合作。",
  lead="想用直播和短影音賣東西，卻沒有人手，也不想先付一筆行銷費？你提供產品，產品就當作我們的報酬；我們用直播和短影音幫你推廣、銷售。第一次先免費做，你滿意再談長期合作。",
  get=["直播節目介紹你的產品","直播精華剪成短影音","民生在地新聞曝光"],
  give=["直播活動用的產品（當作合作報酬）","產品的介紹資料和賣點","一起排定直播的時間"],
  steps=[("打給李導","介紹你的產品。"),("排直播","一起決定直播時間和內容。"),("直播＋短影音","直播完剪成短影音再推一次。"),("看成果再談","滿意再談長期合作。")],
  faq=[("要付現金嗎？","不用，產品就當作報酬，第一次先免費做。"),("什麼產品最適合？","能在鏡頭前示範、看得出差別的產品最適合。")],
  src="2026-12-11 產品抵報酬、第一次先免費；2026-12-12 一條龍含直播帶貨"),
 dict(slug="e-annual", L="E", img=None,
  t="長期形象影片＋新聞曝光",
  seo="長期形象影片方案｜一天拍完一年份口播短片，每月播出一支，民生在地新聞同步曝光",
  d="給有行銷預算、想長期經營形象的品牌：一天集中拍完一年份的口播短片，之後每個月播出一支，民生在地新聞同步曝光。先聽需求，再配方案。",
  lead="有行銷預算、想長期經營形象的品牌：我們一天集中拍完一整年份的口播短片，之後每個月幫你播出一支，民生在地新聞同步曝光；有需要，再規劃其他新聞媒體聯播。我們拍的是採訪型、實拍的影片，不是千篇一律的 AI 口播。不先報價，先聽你的需求，再配適合的方案。",
  get=["一天拍完一年份的口播短片（約 12 支）","每個月播出一支","民生在地新聞同步曝光","依預算規劃其他新聞媒體聯播（另外報價）"],
  give=["一天的拍攝時間","產品和品牌資料","一年的合作期間"],
  steps=[("打給李導","說說你的需求和目標。"),("規劃一年主題","12 支影片的主題和腳本先排好。"),("一天集中拍","導演團隊一天拍完。"),("每月播出","每個月播一支，定期一起看成效。")],
  faq=[("多少錢？","依支數、播出管道和需求不同，先聊需求再報價。"),("影片是 AI 做的嗎？","不是，我們拍的是採訪型、實拍的影片。")],
  src="2026-12-13 一天拍 12 支每月播 1 支；2026-12-13 先問需求不先報價；2026-12-23 實拍定位"),
]

CSS = """:root{--bg:#f2f4f7;--card:#fff;--line:#dde2e8;--tx:#16202b;--mu:#5a6877;--brand:#b5121b;--brand2:#12263a}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--tx);font:17px/1.75 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;padding-bottom:72px}
a{color:inherit;text-decoration:none}
.wrap{max-width:880px;margin:0 auto;padding:0 16px}
header{background:var(--brand);box-shadow:0 2px 6px rgba(0,0,0,.18)}
.hd{display:flex;align-items:center;gap:12px;height:48px}
.logo{font-weight:900;font-size:20px;letter-spacing:3px;color:#fff;white-space:nowrap}.logo b{color:#f2b84b}
.hd nav{display:flex;gap:4px;margin-left:auto}.hd nav a{color:#fff;font-weight:700;font-size:15px;padding:5px 10px;border-radius:4px}.hd nav a:hover{background:rgba(0,0,0,.22)}
.bar{background:linear-gradient(90deg,#c0261b,#e8590c 55%,#f08c00);color:#fff;font-weight:700;font-size:15px;padding:7px 0;letter-spacing:1px}
.bar .wrap{display:flex;gap:10px;align-items:center}.bar span{background:#ffd43b;color:#7a1408;font-weight:900;padding:1px 10px;border-radius:3px}
.crumb{font-size:14px;color:var(--mu);margin:14px 0 6px}.crumb a{color:var(--brand)}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:20px;margin:14px 0}
h1{font-size:28px;line-height:1.35;font-weight:900;margin:6px 0 10px}
.lt{display:inline-block;background:var(--brand);color:#fff;font-weight:900;border-radius:4px;padding:1px 10px;font-size:15px;margin-right:6px}
.lead{color:#2b3a49}
.hero{margin:0 0 6px}.hero img{width:100%;height:auto;max-height:440px;object-fit:cover;display:block;border-radius:6px}
figcaption{font-size:13px;color:var(--mu);margin-top:6px}
.call{display:inline-block;background:var(--brand);color:#fff;font-weight:900;border-radius:6px;padding:12px 22px;margin-top:14px;font-size:18px}
h2{display:flex;align-items:center;gap:10px;font-size:21px;font-weight:900;color:var(--brand);border-bottom:2px solid var(--brand);padding-bottom:6px;margin-bottom:12px}
h2:before{content:"";width:10px;height:10px;background:var(--brand)}
ul.ck{list-style:none}ul.ck li{padding:6px 0 6px 28px;position:relative;border-bottom:1px dashed var(--line)}ul.ck li:last-child{border:0}
ul.ck li:before{content:"✓";position:absolute;left:4px;color:var(--brand);font-weight:900}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}.two .card{margin:0}
ol.st{list-style:none;counter-reset:s;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
ol.st li{counter-increment:s;border:1px solid var(--line);border-top:3px solid var(--brand);border-radius:6px;padding:12px;background:#fff}
ol.st li:before{content:counter(s);display:inline-flex;width:26px;height:26px;border-radius:50%;background:var(--brand);color:#fff;font-weight:900;align-items:center;justify-content:center;margin-bottom:4px}
ol.st b{display:block}ol.st p{font-size:15px;color:var(--mu)}
details{border-bottom:1px solid var(--line);padding:10px 0}details:last-child{border:0}summary{font-weight:700;cursor:pointer}details p{color:#2b3a49;margin-top:6px}
.others{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.others a{display:flex;gap:10px;align-items:center;border:1px solid var(--line);border-radius:6px;padding:10px;background:#fff}.others a:hover{border-color:var(--brand)}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.mc{background:#fff;border:1px solid var(--line);border-radius:6px;overflow:hidden;display:flex;flex-direction:column}.mc:hover{border-color:var(--brand);box-shadow:0 4px 14px rgba(0,0,0,.08)}
.tc{display:flex;flex-direction:column;align-items:center;justify-content:center;aspect-ratio:16/9;background:linear-gradient(135deg,#12263a,#b5121b);color:#fff;font-style:normal;font-size:54px;font-weight:900}.tc small{font-size:18px;letter-spacing:2px}
.mc img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block}.mc div{padding:12px 14px}.mc b{font-size:19px;display:block;margin:4px 0}.mc p{font-size:15px;color:var(--mu)}
.trust{display:grid;grid-template-columns:200px 1fr;gap:16px;align-items:center}.trust img{width:100%;border-radius:6px}
.trust ul{list-style:none}.trust li{padding:3px 0}.trust li b{color:var(--brand)}
footer{background:var(--brand2);color:#c9d3de;font-size:14px;padding:18px 0;margin-top:24px}footer a{color:#fff;text-decoration:underline}
.dial{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid var(--line);padding:8px 12px;z-index:9;box-shadow:0 -2px 10px rgba(0,0,0,.08)}
.dial a{display:block;text-align:center;background:var(--brand);color:#fff;font-weight:900;border-radius:6px;padding:11px;font-size:18px}
@media(min-width:900px){.dial{display:none}body{padding-bottom:0}}
@media(max-width:640px){h1{font-size:23px}.two,.grid,.others{grid-template-columns:1fr}ol.st{grid-template-columns:1fr 1fr}.trust{grid-template-columns:1fr}.hd nav a{font-size:13px;padding:4px 6px}.logo{font-size:17px;letter-spacing:1px}}"""

E = html.escape
def url(p): return f"{BASE}/{DIR}/{p}"

def head(title, desc, canon, img, lds):
    robots = '<meta name="robots" content="noindex,nofollow">' if PRIVATE else '<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    return f"""<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">{robots}<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="zh_TW"><meta property="og:site_name" content="民生在地新聞">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{img}"><meta property="og:url" content="{canon}">
<!-- Claude建 2026-12-30｜Gemini 初版改寫 -->
<style>{CSS}</style>{ld}</head><body>
<header><div class="wrap hd"><a class="logo" href="../">民生<b>在地</b>新聞</a><nav><a href="../">回首頁</a><a href="index.html">合作模式</a><a href="tel:{TEL}">打給李導</a></nav></div></header>
<div class="bar"><div class="wrap"><span>合作</span>異業合作模式專欄｜李大誠導演團隊</div></div>"""

def foot():
    return f"""<footer><div class="wrap">民生在地新聞｜導演李大誠帶隊。合作請洽 <a href="tel:{TEL}">{PHONE}</a>（李導）。內容更新：{UPDATED}</div></footer>
<div class="dial"><a href="tel:{TEL}">打給李導 {PHONE}</a></div></body></html>"""

ORG = {"@type": "Organization", "name": "民生在地新聞・李大誠導演團隊", "url": BASE + "/", "telephone": "+886-916-681-299"}

def crumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def page(m):
    canon = url(m["slug"] + ".html"); img = url("img/" + (m["img"] or "b1-01.jpg"))
    lds = [crumb_ld([("民生在地新聞", BASE + "/"), ("異業合作模式", url("index.html")), (m["t"], canon)]),
           {"@context": "https://schema.org", "@type": "Service", "name": m["t"], "description": m["d"], "provider": ORG,
            "areaServed": "TW", "url": canon, **({"image": img} if m["img"] else {})},
           {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
               {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in m["faq"]]}]
    li = lambda xs: "".join(f"<li>{E(x)}</li>" for x in xs)
    others = "".join(f'<a href="{o["slug"]}.html"><span><span class="lt">{o["L"]}</span>{E(o["t"])}</span></a>' for o in MODES if o is not m)
    hero = ""
    if m["img"]:
        w, h = SIZES[m["img"]]
        hero = f'<figure class="hero"><img src="img/{m["img"]}" alt="{E(PHOTO[m["img"]])}" width="{w}" height="{h}"><figcaption>我們的作品：{E(PHOTO[m["img"]])}</figcaption></figure>'
    return head(m["seo"], m["d"], canon, img, lds) + f"""
<main class="wrap"><p class="crumb"><a href="../">民生在地新聞</a> › <a href="index.html">異業合作模式</a> › 合作模式 {m["L"]}</p>
<article class="card"><h1><span class="lt">{m["L"]}</span>{E(m["t"])}</h1>
{hero}
<p class="lead">{E(m["lead"])}</p><a class="call" href="tel:{TEL}">打給李導 {PHONE}</a></article>
<div class="two"><section class="card"><h2>你得到什麼</h2><ul class="ck">{li(m["get"])}</ul></section>
<section class="card"><h2>你提供什麼</h2><ul class="ck">{li(m["give"])}</ul></section></div>
<section class="card"><h2>怎麼進行</h2><ol class="st">{"".join(f"<li><b>{E(a)}</b><p>{E(b)}</p></li>" for a, b in m["steps"])}</ol></section>
<section class="card"><h2>常見問題</h2>{"".join(f"<details open><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in m["faq"])}</section>
<section class="card"><h2>其他合作方式</h2><div class="others">{others}</div></section>
</main>""" + foot()

def index():
    canon = url("index.html")
    desc = "跟民生在地新聞、李大誠導演團隊合作的五種方式：互惠合作、一日員工專訪、店家寄賣、直播帶貨、長期形象影片。每一種都說清楚你得到什麼、你提供什麼。"
    lds = [crumb_ld([("民生在地新聞", BASE + "/"), ("異業合作模式", canon)]),
           {"@context": "https://schema.org", "@type": "ItemList", "name": "異業合作模式",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": m["t"], "url": url(m["slug"] + ".html")} for i, m in enumerate(MODES)]}]
    def thumb(m):
        if m["img"]:
            w, h = SIZES[m["img"]]
            return f'<img src="img/{m["img"]}" alt="{E(PHOTO[m["img"]])}" width="{w}" height="{h}" loading="lazy">'
        return f'<i class="tc">{m["L"]}<small>{E(m["t"].split("：")[0])}</small></i>'
    cards = "".join(f'<a class="mc" href="{m["slug"]}.html">{thumb(m)}<div><span class="lt">{m["L"]}</span><b>{E(m["t"])}</b><p>{E(m["d"])}</p></div></a>' for m in MODES)
    return head("異業合作模式｜民生在地新聞 × 李大誠導演團隊", desc, canon, url("img/b1-01.jpg"), lds) + f"""
<main class="wrap"><p class="crumb"><a href="../">民生在地新聞</a> › 異業合作模式</p>
<section class="card"><h1>想讓更多人認識你的店和產品？</h1><p class="lead">下面五種合作方式，挑一種最適合你的。每一種都寫清楚你得到什麼、你要提供什麼。第一次合作多半先不談錢，先讓你看到效果；有興趣直接打給李導。</p><a class="call" href="tel:{TEL}">打給李導 {PHONE}</a></section>
<div class="grid">{cards}</div>
<section class="card"><h2>誰在幫你拍</h2><div class="trust"><img src="../award.jpg" alt="李大誠導演與團隊上台領取全國青年提案競賽微電影第一名" width="200" height="154">
<ul><li><b>導演李大誠：</b>十年以上影視製作經驗</li><li><b>得過獎：</b>團隊微電影獲全國青年提案競賽第一名（勞動部指導）</li><li><b>做過的作品：</b>品牌廣告、購物台與商品節目、直播節目、微電影</li><li><b>自家媒體：</b>民生在地新聞，每天整理補助、好康與民生消息</li></ul></div></section>
</main>""" + foot()

def llms():
    out = [f"# 民生在地新聞・異業合作模式（{UPDATED}）", f"> 跟民生在地新聞、李大誠導演團隊合作的方式。聯絡：李導 {PHONE}。總覽：{url('index.html')}", ""]
    for m in MODES:
        out += [f"## {m['L']}. {m['t']}", f"網址：{url(m['slug'] + '.html')}", m["d"],
                "你得到：" + "；".join(m["get"]), "你提供：" + "；".join(m["give"]), ""]
    return "\n".join(out)

SIZES = {}
def main(out):
    from PIL import Image  # 只用來讀圖片尺寸
    d = os.path.join(out, DIR); os.makedirs(os.path.join(d, "img"), exist_ok=True)
    used = [m["img"] for m in MODES if m["img"]]
    assert len(used) == len(set(used)), "同一張作品照不可用在兩個模式"
    for f in used:
        assert f in PHOTO, f"{f} 不在作品照對照表"
        shutil.copy(os.path.join(SRC, "img", f), os.path.join(d, "img", f))
        SIZES[f] = Image.open(os.path.join(SRC, "img", f)).size
    files = {"index.html": index(), **{m["slug"] + ".html": page(m) for m in MODES}}
    if not PRIVATE: files["llms-coop.txt"] = llms()
    for n, s in files.items():
        open(os.path.join(d, n), "w", encoding="utf-8").write(s)
        print(DIR + "/" + n, len(s))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "site")
