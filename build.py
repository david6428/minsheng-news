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
if err:
    print('檢查沒過，網站不更新：');[print(' -',e) for e in err];sys.exit(1)
t=open(os.path.join(D,'template.html'),encoding='utf-8').read()
js=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/')
t=t.replace('/*@@CURRENT@@*/[]',js(cur)).replace('/*@@ARCHIVE@@*/[]',js(arc)).replace('/*@@HERO@@*/[]',js(cfg['hero'])).replace('/*@@TK@@*/[]',js(cfg['ticker']))
cp=cfg['checked_note'].replace('&','&amp;').replace('<','&lt;')
t=t.replace('@@CP@@',cp)
assert '@@' not in t,'模板還有沒換掉的位置'
out=os.path.join(D,'site');shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(t)
used=set(re.findall(r"[\w\-]+\.jpg",t))|{f"hero_{i['id']}.jpg" for i in withimg}
for f in os.listdir(os.path.join(D,'images')):
    if f in used:shutil.copy(os.path.join(D,'images',f),out)
open(os.path.join(out,'.nojekyll'),'w').close()
# AI 主播預覽頁（Claude建 2026-12-17）：同一批新聞，照片沿用首頁同一份
ap=os.path.join(D,'anchor_template.html')
if os.path.exists(ap):
    a=open(ap,encoding='utf-8').read().replace('/*@@CURRENT@@*/[]',js(cur))
    assert '@@' not in a,'主播頁還有沒換掉的位置'
    open(os.path.join(out,'anchor.html'),'w',encoding='utf-8').write(a)

print(f'完成：首頁 {len(withimg)} 則有圖新聞，舊聞 {len(arc)} 則，照片 {len([f for f in os.listdir(out) if f.endswith('.jpg')])} 張')
