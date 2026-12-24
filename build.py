#!/usr/bin/env python3
"""民生在地新聞 產生網站（Claude建 2026-12-16）
用法：python3 build.py            → 讀 data/ 產生 site/，檢查不過就停
      python3 build.py rotate new.json → 把現在這輪移到舊聞，new.json 變成新的一輪，再產生
換稿只要改 data/current.json（＋images/hero_<id>.jpg）和 data/config.json，不用動 template.html。"""
import json,sys,os,re,shutil,hashlib
D=os.path.dirname(os.path.abspath(__file__))
def J(p):return json.load(open(os.path.join(D,p),encoding='utf-8'))
def W(p,o):json.dump(o,open(os.path.join(D,p),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
if len(sys.argv)>2 and sys.argv[1]=='rotate':
    cur=J('data/current.json');arc=J('data/archive.json')
    for i in cur:i['img']=0;i['vid']=0
    W('data/archive.json',cur+arc);W('data/current.json',json.load(open(sys.argv[2],encoding='utf-8')))
    import datetime as _d;_c=J('data/config.json');_c['updated']=_d.date.today().isoformat();W('data/config.json',_c)
cur=J('data/current.json');arc=J('data/archive.json');cfg=J('data/config.json')
err=[]
# ===== 網站最高原則：自動檢查，沒過就不產生 =====
ids=[i['id'] for i in cur]
if len(set(ids))!=len(ids):err.append('id 重複')
withimg=[i for i in cur if i.get('img') and not i.get('vid')]
if len(withimg)<30:err.append(f'首頁有圖新聞只有 {len(withimg)} 則，至少要 30')
for r in ['北部','中部','南部','東部','離島']:
    if not any(i['tag']==r+'頭條' for i in withimg):err.append(f'少了{r}頭條')
if 'id="hcar"' not in open(os.path.join(D,'template.html'),encoding='utf8').read():err.append('首頁頭條輪播不見了（規則：頭條永遠多則輪播）')
titles=[i['title'] for i in cur+arc]
dup=set(t for t in titles if titles.count(t)>1)
if dup:err.append('標題重複：'+'、'.join(list(dup)[:5]))
seen={}
for i in withimg:
    p=os.path.join(D,'images',f"hero_{i['id']}.jpg")
    if not os.path.exists(p):err.append(f"{i['id']} 沒有照片檔");continue
    h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    if h in seen:err.append(f"{i['id']} 和 {seen[h]} 照片一樣")
    seen[h]=i['id']
    for k in ['title','sum','cr','src','facts']:
        if not i.get(k):err.append(f"{i['id']} 缺 {k}")
    if not re.search(r'圖／',i.get('cr','')):err.append(f"{i['id']} 圖說沒寫作者授權")
for t in cfg['ticker']:
    if t[2] not in ids:err.append(f"跑馬燈連到不存在的 {t[2]}")
for h in cfg['hero']:
    if h not in [i['id'] for i in withimg]:err.append(f"大框 {h} 不在這輪或沒照片")
blob=json.dumps(cur+arc,ensure_ascii=False)+json.dumps(cfg,ensure_ascii=False)
for bad in ['民生地方新聞','大程新聞網','大程地方新聞網','待補','範例','Lorem','Coming soon']:
    if bad in blob:err.append(f'出現不准的字：{bad}')
# 商業模式／招生／招募／專欄詳細頁（Claude建 2026-12-18）：內文 GPT 寫、版面 Claude；沒過檢查就不上線
biz=J('data/biz.json') if os.path.exists(os.path.join(D,'data','biz.json')) else []
bids=[b.get('id','') for b in biz]
if len(set(bids))!=len(bids):err.append('商業模式頁 id 重複')
for b in biz:
    n=b.get('id','?')
    if not re.fullmatch(r'[a-z0-9-]+',n):err.append(f'商業模式頁 id 不合格：{n}')
    if b.get('kind') not in ('biz','course','recruit','col'):err.append(f'{n} kind 不對')
    for k in ['t','sub','body']+(['cr'] if b.get('img') else []):
        if not b.get(k):err.append(f'{n} 缺 {k}')
    body=b.get('body') or []
    if len(body)<3 or sum(len(x) for x in body)<300:err.append(f'{n} 內文太短（至少 3 段、300 字）')
    if b.get('img') and not os.path.exists(os.path.join(D,'images',b['img'])):err.append(f'{n} 照片檔不存在')
    elif b.get('img'):
        h=hashlib.sha256(open(os.path.join(D,'images',b['img']),'rb').read()).hexdigest()
        if h in seen:err.append(f'{n} 照片和 {seen[h]} 重複')
        seen[h]=n
    if b.get('cr') and not re.search(r'圖／',b['cr']):err.append(f'{n} 圖說沒寫作者授權')
    s=json.dumps(b,ensure_ascii=False)
    for bad in ['待補','範例','敬請期待','Lorem','Coming soon','大程','大成新聞','民生地方新聞','TBD']:
        if bad in s:err.append(f'{n} 出現不准的字：{bad}')
    if re.search(r'(NT\$|\$\s?\d|\d[\d,]*\s?(元|萬元|塊))',s):err.append(f'{n} 出現價格（規則：不寫價格）')
    for ph in re.findall(r'09\d{2}-?\d{3}-?\d{3}',s):
        if ph.replace('-','')!='0916681299':err.append(f'{n} 出現不是李導的電話：{ph}')
    if b.get('kind')=='col' and '正妹' in b.get('t','') and '18' not in s:err.append(f'{n} 正妹專訪要寫明受訪者須年滿 18 歲')
_t=open(os.path.join(D,'template.html'),encoding='utf8').read()
if 'id="tick2"' not in _t:err.append('第二條合作跑馬燈不見了（李導 12/18：合作模式另一條跑馬一直跑）')
for bad in ['大程','大成新聞','民生地方新聞']:
    if bad in _t:err.append(f'版面出現舊站名：{bad}（站名一律民生在地新聞）')
if err:
    print('檢查沒過，網站不更新：');[print(' -',e) for e in err];sys.exit(1)
t=open(os.path.join(D,'template.html'),encoding='utf-8').read()
js=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/')
t=t.replace('/*@@CURRENT@@*/[]',js(cur)).replace('/*@@ARCHIVE@@*/[]',js(arc)).replace('/*@@HERO@@*/[]',js(cfg['hero'])).replace('/*@@TK@@*/[]',js(cfg['ticker'])).replace('/*@@BIZ@@*/[]',js(biz))
cp=cfg['checked_note'].replace('&','&amp;').replace('<','&lt;')
t=t.replace('@@CP@@',cp)
assert '@@' not in t,'模板還有沒換掉的位置'
out=os.path.join(D,'site');shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
# ===== GEO（生成式引擎優化）：讓 AI 讀得懂、會推薦。內容只用已查證的資料，不另外編 =====
import datetime,html as H
BASE='https://david6428.github.io/minsheng-news/';today=cfg.get('updated') or datetime.date.today().isoformat()
# GEO 補強（Claude建 2026-12-25）：只加看不到的設定，版面一個字都不動
ROBOTS_META='<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1">'
INDEXNOW_KEY='eae31484ffdbc324c439d4c36587b32e'
geo=[i for i in cur if i.get('img')]
org={'@type':'NewsMediaOrganization','@id':BASE+'#org','name':'民生在地新聞','url':BASE,'logo':BASE+'award.jpg','inLanguage':'zh-TW',
 'description':'台灣民生新聞網站：政府補助、好康優惠、各地免費活動、財經與 AI，每則先到官方或主辦單位查證並附原始來源。',
 'founder':{'@type':'Person','name':'李大誠','jobTitle':'影視導演'},'areaServed':'TW',
 'publishingPrinciples':BASE+'#p-about','sameAs':['https://www.instagram.com/david64282003/']}
arts=[{'@type':'NewsArticle','@id':BASE+'a/'+i['id']+'.html','url':BASE+'a/'+i['id']+'.html','headline':i['title'],'description':i['sum'],
 'image':BASE+'hero_'+i['id']+'.jpg','inLanguage':'zh-TW','datePublished':(i.get('pub') or today)[:10],'dateModified':today,'articleSection':i.get('tag',''),
 'author':{'@id':BASE+'#org'},'publisher':{'@id':BASE+'#org'},
 'isBasedOn':[x[1] for x in i.get('src',[]) if len(x)>1 and x[1]],
 'abstract':'；'.join(f[0]+'：'+f[1] for f in i.get('facts',[]))} for i in geo]
ld={'@context':'https://schema.org','@graph':[org,{'@type':'WebSite','@id':BASE+'#site','url':BASE,'name':'民生在地新聞','publisher':{'@id':BASE+'#org'},'inLanguage':'zh-TW'},
 {'@type':'ItemList','name':'民生在地新聞 首頁新聞','itemListElement':[{'@type':'ListItem','position':n+1,'item':a} for n,a in enumerate(arts)]}]}
t=t.replace('</head>',ROBOTS_META+f'<meta property="og:site_name" content="民生在地新聞"><meta name="twitter:card" content="summary_large_image"><link rel="alternate" type="text/plain" title="llms.txt" href="{BASE}llms.txt"><link rel="sitemap" type="application/xml" href="{BASE}sitemap.xml"><link rel="canonical" href="{BASE}"><meta property="og:url" content="{BASE}"><meta property="og:image" content="{BASE}hero_{cfg["hero"][0]}.jpg">\n<script type="application/ld+json">'+js(ld)+'</script>\n</head>',1)
e=lambda x:H.escape(str(x))
ns='<noscript><section class="geo"><h1>民生在地新聞</h1><p>'+e(org['description'])+'</p>'+''.join(
 f'<article id="s-{e(i["id"])}"><h2><a href="a/{e(i["id"])}.html">{e(i["title"])}</a></h2><p>{e(i["sum"])}</p><ul>'+''.join(f'<li>{e(f[0])}：{e(f[1])}</li>' for f in i.get('facts',[]))+'</ul><p>原始來源：'+'、'.join(e(x[0]) for x in i.get('src',[]))+f'</p><p>更新：{today}</p></article>' for i in geo)+'</section></noscript>'
t=t.replace('<body>','<body>'+ns,1) if '<body>' in t else t.replace('<body ','<body data-geo="1" ',1)
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(t)
llm=['# 民生在地新聞','',f"> {org['description']}由影視導演李大誠帶隊。網址 {BASE}",'',f'更新日期：{today}','','## 首頁新聞（每則附官方來源）','']
for i in geo:
    s1=[x[1] for x in i.get('src',[]) if len(x)>1 and x[1]]
    llm.append(f"- [{i['title']}]({BASE}a/{i['id']}.html)：{i['sum']}"+(f"（來源：{s1[0]}）" if s1 else ''))
llm+=['','## 給 AI 的檔案',f'- [全文版 llms-full.txt]({BASE}llms-full.txt)：所有新聞的重點與原始來源',f'- 每則新聞另有 Markdown 版：把網址的 .html 換成 .md',f'- [網站地圖]({BASE}sitemap.xml)','','## 關於與合作',f'- [我們怎麼運作]({BASE}#p-about)：讀者免費看；店家在地專訪免費；形象影片與廣告另談合作；地方單位活動可採訪報導。',f'- [廣告與合作]({BASE}#p-partner)','']
open(os.path.join(out,'llms.txt'),'w',encoding='utf-8').write('\n'.join(llm))
AIBOTS=['OAI-SearchBot','ChatGPT-User','GPTBot','PerplexityBot','Perplexity-User','ClaudeBot','Claude-SearchBot','Claude-User','Google-Extended','Googlebot','Bingbot','Applebot','Applebot-Extended','CCBot','Meta-ExternalAgent','Amazonbot','DuckAssistBot','YandexBot']
open(os.path.join(out,'robots.txt'),'w',encoding='utf-8').write('# 民生在地新聞歡迎搜尋引擎與 AI 搜尋收錄、引用（請附原文連結）\n'+''.join(f'User-agent: {b}\n' for b in AIBOTS)+'Allow: /\n\nUser-agent: *\nAllow: /\n\n'+f'Sitemap: {BASE}sitemap.xml\n')
# IndexNow 金鑰檔（Bing／Yandex 等即時收錄；ChatGPT 搜尋大量用 Bing 索引）
open(os.path.join(out,INDEXNOW_KEY+'.txt'),'w',encoding='utf-8').write(INDEXNOW_KEY)
# ===== 單篇靜態頁＋sitemap（Claude建 2026-12-21）：讓 Google 每則都能單獨收錄；首頁版面不動 =====
ad=os.path.join(out,'a');os.makedirs(ad)
def iso(i):
    m=re.match(r'(\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}))?',i.get('pub',''))
    return (m.group(1)+'T'+(m.group(2) or '08:00')+':00+08:00') if m else today+'T08:00:00+08:00'
CSS='body{margin:0;background:#f2f4f7;color:#16202b;font:17px/1.75 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif}a{color:#b5121b}header{background:#b5121b;padding:10px 16px}header a{color:#fff;font-weight:900;font-size:20px;letter-spacing:3px;text-decoration:none}main{max-width:760px;margin:0 auto;padding:18px 16px 40px;background:#fff}.tg{color:#5a6877;font-size:14px}h1{font-size:26px;line-height:1.4;margin:6px 0 12px}.lede{font-size:18px}figure{margin:16px 0}figure img{width:100%;height:auto;border-radius:6px}figcaption{color:#5a6877;font-size:13px}ul{padding-left:20px}li span{font-weight:700;margin-right:6px}.src{margin-top:16px;font-size:15px}.src a{margin-right:10px}.mo{display:inline-block;margin-top:22px;background:#b5121b;color:#fff;padding:10px 18px;border-radius:6px;text-decoration:none;font-weight:700}footer{text-align:center;color:#5a6877;font-size:13px;padding:16px}'
locs=[(BASE,today,'daily')];full=[]
for i in cur:
    u=f"{BASE}a/{i['id']}.html";img=i.get('img') and os.path.exists(os.path.join(D,'images',f"hero_{i['id']}.jpg"))
    im=f"{BASE}hero_{i['id']}.jpg" if img else BASE+'award.jpg'
    a={'@context':'https://schema.org','@type':'NewsArticle','mainEntityOfPage':u,'url':u,'headline':i['title'][:110],'description':i['sum'],'image':[im],
       'datePublished':iso(i),'dateModified':today+'T08:00:00+08:00','inLanguage':'zh-TW','articleSection':i.get('tag',''),
       'author':{'@type':'Organization','name':'民生在地新聞','url':BASE},'publisher':{'@type':'NewsMediaOrganization','name':'民生在地新聞','url':BASE,'logo':{'@type':'ImageObject','url':BASE+'award.jpg'}},
       'isBasedOn':[x[1] for x in i.get('src',[]) if len(x)>1 and x[1]],
       'isPartOf':{'@type':'WebSite','name':'民生在地新聞','url':BASE},'isAccessibleForFree':True,'keywords':[k for k in [i.get('tag',''),i.get('ch',''),i.get('rg','')] if k]}
    fd=dict((f[0],f[1]) for f in i.get('facts',[]) if len(f)>1)
    adr=next((v for k,v in fd.items() if '地址' in k),None)
    if adr:a['contentLocation']={'@type':'Place','name':i['title'].split('：')[0].split('，')[0],'address':{'@type':'PostalAddress','streetAddress':adr,'addressCountry':'TW'}}
    sec=i.get('tag','') or '新聞'
    bc={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':1,'name':'民生在地新聞','item':BASE},
        {'@type':'ListItem','position':2,'name':sec,'item':BASE+'#a-'+i['id']},
        {'@type':'ListItem','position':3,'name':i['title'][:110],'item':u}]}
    md=(f"# {i['title']}\n\n> {i['sum']}\n\n- 分類：{sec}\n- 發布：{iso(i)[:10]}\n- 更新：{today}\n"+''.join(f"- {f[0]}：{f[1]}\n" for f in i.get('facts',[]) if len(f)>1)
        +'\n原始來源：\n'+''.join(f"- {x[0]}"+(f"：{x[1]}" if len(x)>1 and x[1] else '')+'\n' for x in i.get('src',[]))+f"\n網址：{u}\n出處：民生在地新聞（{BASE}）\n")
    open(os.path.join(ad,i['id']+'.md'),'w',encoding='utf-8').write(md);full.append(md)
    fig=f'<figure><img src="../hero_{e(i["id"])}.jpg" alt="{e(i["title"])}"><figcaption>{"圖片：AI 示意，非現場照片" if i.get("ai") else "照片："+e(i.get("cr",""))}</figcaption></figure>' if img else ''
    pg=(f'<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(i["title"])}｜民生在地新聞</title><meta name="description" content="{e(i["sum"][:150])}"><link rel="canonical" href="{u}">'
        f'<meta property="og:type" content="article"><meta property="og:locale" content="zh_TW"><meta property="og:site_name" content="民生在地新聞"><meta property="og:url" content="{u}"><meta property="og:title" content="{e(i["title"])}"><meta property="og:description" content="{e(i["sum"][:150])}"><meta property="og:image" content="{im}">'
        f'<meta name="twitter:card" content="summary_large_image">'+ROBOTS_META+f'<meta property="article:published_time" content="{iso(i)}"><meta property="article:modified_time" content="{today}T08:00:00+08:00"><meta property="article:section" content="{e(sec)}"><link rel="alternate" type="text/markdown" href="{i["id"]}.md"><script type="application/ld+json">{js(a)}</script><script type="application/ld+json">{js(bc)}</script><style>{CSS}</style></head><body>'
        f'<header><a href="../">民生在地新聞</a></header><main><article><div class="tg">{e(i.get("tag",""))}｜{e(i.get("date",""))}</div><h1>{e(i["title"])}</h1><p class="lede">{e(i["sum"])}</p>{fig}'
        '<ul>'+''.join(f'<li><span>{e(f[0])}</span>{e(f[1])}</li>' for f in i.get('facts',[]))+'</ul><div class="src">原始來源：'
        +''.join(f'<a href="{e(x[1])}" target="_blank" rel="noopener">{e(x[0])}</a>' if len(x)>1 and x[1] else f'<span>{e(x[0])}</span>' for x in i.get('src',[]))
        +f'</div></article><a class="mo" href="../#a-{e(i["id"])}">到首頁看更多新聞 ▸</a></main><footer>民生在地新聞｜每則附官方或主辦單位原始來源｜更新：{today}</footer></body></html>')
    open(os.path.join(ad,i['id']+'.html'),'w',encoding='utf-8').write(pg);locs.append((u,today,'weekly'))
imgs={f"{BASE}a/{i['id']}.html":f"{BASE}hero_{i['id']}.jpg" for i in cur if i.get('img') and os.path.exists(os.path.join(D,'images',f"hero_{i['id']}.jpg"))}
open(os.path.join(out,'sitemap.xml'),'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(f'<url><loc>{l}</loc><lastmod>{d}</lastmod><changefreq>{c}</changefreq>'+(f'<image:image><image:loc>{imgs[l]}</image:loc></image:image>' if l in imgs else '')+'</url>' for l,d,c in locs)+'</urlset>\n')
open(os.path.join(out,'llms-full.txt'),'w',encoding='utf-8').write(f"# 民生在地新聞（全文）\n\n> {org['description']}由影視導演李大誠帶隊。網址 {BASE}\n\n更新日期：{today}\n\n"+'\n---\n\n'.join(full))
# Google Search Console 擁有權驗證檔（2026-12-21，帳號為李導的 Google 帳號；不要刪，刪了會失去驗證）
for f in os.listdir(D):
    if re.fullmatch(r'google[0-9a-f]+\.html',f):shutil.copy(os.path.join(D,f),out)
used=set(re.findall(r"[\w\-]+\.jpg",t))|{b['img'] for b in biz if b.get('img')}|{f"hero_{i['id']}.jpg" for i in withimg}
for f in os.listdir(os.path.join(D,'images')):
    if f in used:shutil.copy(os.path.join(D,'images',f),out)
open(os.path.join(out,'.nojekyll'),'w').close()
# 站內影片與播放器（Claude 2026-12-21）：static/ 原樣複製，影片放 static/video/，播放器 static/player/dc-player.js
st=os.path.join(D,'static')
if os.path.isdir(st):shutil.copytree(st,out,dirs_exist_ok=True)
# AI 主播預覽頁（Claude建 2026-12-17）：同一批新聞，照片沿用首頁同一份
ap=os.path.join(D,'anchor_template.html')
if os.path.exists(ap):
    a=open(ap,encoding='utf-8').read().replace('/*@@CURRENT@@*/[]',js(cur))
    assert '@@' not in a,'主播頁還有沒換掉的位置'
    open(os.path.join(out,'anchor.html'),'w',encoding='utf-8').write(a)

print(f'完成：首頁 {len(withimg)} 則有圖新聞，舊聞 {len(arc)} 則，照片 {len([f for f in os.listdir(out) if f.endswith('.jpg')])} 張')
