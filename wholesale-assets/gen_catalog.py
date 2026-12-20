# -*- coding: utf-8 -*-
"""生成批发目录：HTML(客户可读) + CSV(可编辑数据表)
定价逻辑：现有 price_usd 体系混乱(早期=成本价/新款=零售价)，
故按品类国际市场行情重定批发价区间，品类中按现有相对价格线性分档。
阶梯价：500件基准 / 1000件92折 / 3000件85折。FOB中国(不含运费/关税)。
"""
import json, csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'public/products.json'), encoding='utf-8'))

# 品类 -> (中文名, 英文名, 西语名, 批发价下限, 上限, 材质, 重量kg, 典型终端零售)
CAT = {
    'men_shirt':  ('男式衬衫','Men’s Shirts','Camisas Caballero', 11.9, 18.9, '棉涤混纺/雪纺（刺绣印花）', 0.28, '$35–55'),
    'women_shirt':('女式衬衫','Women’s Tops','Blusas Dama', 12.9, 18.9, '雪纺/棉涤混纺（刺绣印花）', 0.25, '$35–55'),
    'leggings':   ('裤装','Pants & Leggings','Pantalones', 14.9, 26.9, '涤纶/棉麻（印花阔腿）', 0.38, '$45–70'),
    'denim_bag':  ('牛仔包','Denim Bags','Bolsos de Mezclilla', 18.9, 28.9, '水洗牛仔布/帆布', 0.65, '$50–80'),
}

def r09(x):
    """取到 .9 结尾的心理学定价"""
    return float(f"{int(x)}.9")

def tier(base, factor):
    """阶梯价：按整数部分打折后取 .9，保证与基准价有区分度"""
    v = int(base * factor)
    # 若打折后整数部分与基准相同，则下调 1 美元，确保阶梯有差异
    if v >= int(base):
        v -= 1
    return float(f"{v}.9")

def cat_of(p):
    return CAT.get(p['category'], CAT['men_shirt'])

# 每个品类内按现有 price 线性分档
groups = {}
for p in d:
    groups.setdefault(p['category'], []).append(p)

rows = []
for cid, items in groups.items():
    zh, en, es, pmin, pmax, material, weight, retail = CAT[cid]
    prices = [p['price_usd'] for p in items]
    lo, hi = min(prices), max(prices)
    span = (hi - lo) or 1
    for p in items:
        ratio = (p['price_usd'] - lo) / span
        base = r09(pmin + ratio * (pmax - pmin))
        row = {
            'sku': p['id'], 'category': cid, 'cat_zh': zh, 'cat_en': en, 'cat_es': es,
            'title_en': p['title_en'],
            'image': p['images'][0],
            'w500': base, 'w1000': tier(base, 0.92), 'w3000': tier(base, 0.85),
            'moq': p.get('min_qty', 500), 'material': material, 'weight': weight,
            'retail': retail, 'ref_price': p['price_usd'],
        }
        rows.append(row)

order = {'men_shirt':0,'women_shirt':1,'leggings':2,'denim_bag':3}
rows.sort(key=lambda r: (order.get(r['category'],9), r['sku']))

# ---- CSV ----
csv_path = os.path.join(ROOT, 'wholesale-assets', 'wholesale-catalog.csv')
with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['SKU','品类','品名(英文)','批发价@500','批发价@1000','批发价@3000','MOQ(件/款/色)','材质','单件重量(kg)','建议终端零售','图片','站内参考价'])
    for r in rows:
        w.writerow([r['sku'], r['cat_zh'], r['title_en'], r['w500'], r['w1000'], r['w3000'],
                    r['moq'], r['material'], r['weight'], r['retail'], r['image'], r['ref_price']])
print('CSV ->', csv_path, len(rows), '款')

# ---- HTML ----
cat_counts = {}
for r in rows:
    cat_counts[r['cat_en']] = cat_counts.get(r['cat_en'], 0) + 1

cards = []
for r in rows:
    cards.append(f'''<div class="card" data-cat="{r['cat_en']}">
  <div class="img"><img src="images/{r['image']}" loading="lazy" alt="{r['title_en'][:50]}"></div>
  <div class="body">
    <div class="cat">{r['cat_en']} · {r['sku']}</div>
    <div class="name">{r['title_en']}</div>
    <div class="price">${r['w500']:.2f}<span> /pc @500</span></div>
    <div class="tiers"><b>${r['w1000']:.2f}</b> @1000 &nbsp;·&nbsp; <b>${r['w3000']:.2f}</b> @3000</div>
    <div class="meta">MOQ {r['moq']} /style/color · {r['material']} · {r['weight']:.2f}kg</div>
    <div class="retail">Suggested retail {r['retail']}</div>
  </div>
</div>''')

tabs = ['<button class="tab active" data-f="all">All <span>'+str(len(rows))+'</span></button>']
for en, c in cat_counts.items():
    tabs.append(f'<button class="tab" data-f="{en}">{en} <span>{c}</span></button>')

html = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MilanStreet Wholesale Catalog 2026</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Nunito',system-ui,-apple-system,sans-serif;background:#faf7f5;color:#2d2d2d;line-height:1.5}
.wrap{max-width:1100px;margin:0 auto;padding:0 16px}
header{background:linear-gradient(135deg,#FF6B6B,#ff8e72);color:#fff;padding:34px 0 30px;text-align:center}
header h1{font-size:30px;font-weight:900;letter-spacing:.5px}
header p{opacity:.95;font-size:14px;margin-top:8px}
.hl{display:inline-block;background:rgba(255,255,255,.2);border-radius:20px;padding:4px 14px;font-size:12px;font-weight:800;margin-top:14px}
.info{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:22px 0}
.icard{background:#fff;border-radius:14px;padding:16px;box-shadow:0 2px 10px rgba(0,0,0,.05);border-top:3px solid #FF6B6B}
.icard h3{font-size:13px;color:#FF6B6B;font-weight:900;margin-bottom:6px}
.icard p{font-size:12.5px;color:#555}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 20px}
.tab{background:#fff;border:2px solid #eee;border-radius:22px;padding:8px 16px;font-size:13px;font-weight:800;cursor:pointer;color:#555}
.tab span{background:#FF6B6B;color:#fff;border-radius:10px;padding:1px 7px;font-size:11px;margin-left:4px}
.tab.active{border-color:#FF6B6B;color:#FF6B6B}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:14px;padding-bottom:40px}
.card{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);display:flex;flex-direction:column}
.card .img{aspect-ratio:1;background:#f2f2f2;overflow:hidden}
.card .img img{width:100%;height:100%;object-fit:cover;display:block}
.card .body{padding:12px 13px 14px;flex:1;display:flex;flex-direction:column}
.cat{font-size:10.5px;color:#FF6B6B;font-weight:900;letter-spacing:.06em;text-transform:uppercase}
.name{font-size:12.5px;font-weight:700;margin:5px 0 9px;min-height:36px;color:#333}
.price{font-size:23px;font-weight:900;color:#2d2d2d}
.price span{font-size:11px;color:#999;font-weight:700}
.tiers{font-size:11.5px;color:#666;margin:4px 0 9px;background:#fff6f4;border-radius:8px;padding:5px 8px}
.tiers b{color:#FF6B6B}
.meta{font-size:10.5px;color:#777;margin-top:auto;line-height:1.5}
.retail{font-size:10px;color:#aaa;margin-top:5px;font-style:italic}
.cta{background:#2d2d2d;color:#fff;text-align:center;padding:30px 16px}
.cta h2{font-size:20px;font-weight:900}
.cta p{font-size:13px;opacity:.8;margin:8px 0 16px}
.cta a{display:inline-block;background:#FF6B6B;color:#fff;text-decoration:none;padding:12px 28px;border-radius:24px;font-weight:900}
.note{max-width:1100px;margin:0 auto;padding:0 16px 30px;font-size:11px;color:#999;text-align:center}
@media(max-width:600px){header h1{font-size:24px}.grid{grid-template-columns:repeat(2,1fr);gap:10px}.name{font-size:11.5px}.price{font-size:19px}}
</style></head><body>
<header><div class="wrap"><h1>🏢 MilanStreet Wholesale Catalog</h1>
<p>Western · Bohemian · Rodeo fashion — Factory direct, made for the US & Mexico market</p>
<div class="hl">MOQ 500 pcs/style/color · Custom designs welcome · FOB China</div></div></header>
<div class="wrap">
<div class="info">
  <div class="icard"><h3>💰 TIERED PRICING</h3><p>500 pcs = base price · 1000 pcs = −8% · 3000 pcs = −15%. Volume discounts apply per style/color.</p></div>
  <div class="icard"><h3>📦 MOQ & CUSTOM</h3><p>500 pcs per style per color. Custom designs from your photos — discuss with our team.</p></div>
  <div class="icard"><h3>✈️ SHIPPING FROM CHINA</h3><p>Sample by DHL 3–5d · Air 7–12d (~$6–9/kg) · Sea 25–35d (~$1.5–3/kg) to US West / Mexico.</p></div>
  <div class="icard"><h3>🧾 TERMS & DUTY</h3><p>FOB China (freight & duty excluded). US textile duty ~16–32%, Mexico ~15–25% — confirm by HS code.</p></div>
</div>
<div class="tabs">__TABS__</div>
<div class="grid">__CARDS__</div>
</div>
<div class="cta"><h2>Ready to order?</h2>
<p>Send us your application and our team will send a full quotation with freight & lead time.</p>
<a href="/wholesale">Apply for Wholesale →</a></div>
<div class="note">Prices are indicative FOB China quotes, valid 30 days. Final price, freight and lead time confirmed per order. Product weight & material are estimates — confirm with samples.</div>
<script>
document.querySelectorAll('.tab').forEach(function(b){
  b.addEventListener('click',function(){
    document.querySelectorAll('.tab').forEach(function(x){x.classList.remove('active')});
    b.classList.add('active');
    var f=b.dataset.f;
    document.querySelectorAll('.card').forEach(function(c){
      c.style.display=(f==='all'||c.dataset.cat===f)?'flex':'none';
    });
  });
});
</script></body></html>'''

html = html.replace('__TABS__', '\n'.join(tabs)).replace('__CARDS__', '\n'.join(cards))
html_path = os.path.join(ROOT, 'public', 'wholesale-catalog.html')
open(html_path, 'w', encoding='utf-8').write(html)
print('HTML ->', html_path, len(html), 'bytes')

# 汇总
print('\n=== 批发价区间汇总 ===')
for cid,(zh,en,es,pmin,pmax,mat,wt,ret) in CAT.items():
    sub=[r for r in rows if r['category']==cid]
    print(f"  {zh}: {len(sub)}款 批发价 ${min(r['w500'] for r in sub):.2f}–${max(r['w500'] for r in sub):.2f} 材质{mat} 重{wt}kg")
print('总计', len(rows), '款')
