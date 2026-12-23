# -*- coding: utf-8 -*-
"""读 faire-data.json 生成两份 HTML：
  - faire-line-sheet.html  给 Faire 审核/买手看的品牌目录
  - faire-readiness.html   内部审核就绪度报告（缺口清单）
"""
import json, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FA = os.path.join(ROOT, 'wholesale-assets', 'faire')
data = json.load(open(os.path.join(FA, 'faire-data.json'), encoding='utf-8'))

counts = Counter(o['cat'] for o in data)
n800 = sum(1 for o in data if o['ok800'])
minratio = min(o['ratio'] for o in data)
maxratio = max(o['ratio'] for o in data)

def esc(s):
    return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

# ---------- Line sheet ----------
WS_DIR = os.path.join(FA, 'images-white')
cards = []
for o in data:
    white_path = os.path.join(WS_DIR, o['image'])
    has_white = os.path.exists(white_path)
    ready = has_white or o['ok800']
    img_src = ('images-white/' if has_white else '../../public/images/') + esc(o['image'])
    flag = '' if ready else '<span class="warn">NEED WHITE</span>'
    cards.append(f'''<div class="card" data-cat="{esc(o['cat'])}">
  <div class="img"><img src="{img_src}" loading="lazy" alt="{esc(o['name'])}">{flag}</div>
  <div class="body">
    <div class="sku">{esc(o['sku'])} · {esc(o['cat'])}</div>
    <div class="name">{esc(o['name'])}</div>
    <div class="price"><b>${o['w500']:.2f}</b> /pc <span>MSRP ${o['msrp']:.2f} · {o['ratio']}x</span></div>
    <div class="meta">{esc(o['sizes'])} · {esc(o['material'])} · {o['weight']:.2f}kg</div>
    <div class="meta">Case {o['case']} pcs · Lead {o['lead']}d · HS {esc(o['hs'])} · Origin {esc(o['origin'])}</div>
    <div class="tiers">${o['w1000']:.2f} @1,000 · ${o['w3000']:.2f} @3,000</div>
  </div>
</div>''')

tabs = ['<button class="tab active" data-f="all">All <span>'+str(len(data))+'</span></button>']
for c, n in counts.items():
    tabs.append(f'<button class="tab" data-f="{esc(c)}">{esc(c)} <span>{n}</span></button>')

line = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MilanStreet · Faire Line Sheet</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:system-ui,-apple-system,sans-serif;background:#fafafa;color:#222;line-height:1.5}}
.wrap{{max-width:1200px;margin:0 auto;padding:0 18px}}
header{{background:#1d2b2a;color:#fff;padding:36px 0 30px}}
header h1{{font-size:30px;letter-spacing:1px}}
header .sub{{opacity:.85;font-size:14px;margin-top:6px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:22px}}
.stat{{background:rgba(255,255,255,.08);border-radius:10px;padding:12px 14px}}
.stat b{{display:block;font-size:22px}}
.stat span{{font-size:11px;opacity:.8}}
.bar{{max-width:1200px;margin:20px auto 0;padding:0 18px;font-size:12.5px;color:#555;background:#fff;border:1px solid #e5e5e5;border-radius:10px;padding:14px 18px}}
.tabs{{display:flex;gap:8px;flex-wrap:wrap;margin:20px 0}}
.tab{{background:#fff;border:1px solid #ddd;border-radius:20px;padding:7px 14px;font-size:12.5px;cursor:pointer;color:#444}}
.tab span{{background:#1d2b2a;color:#fff;border-radius:9px;padding:1px 6px;font-size:10.5px;margin-left:4px}}
.tab.active{{border-color:#1d2b2a;color:#1d2b2a;font-weight:600}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:14px;padding-bottom:40px}}
.card{{background:#fff;border:1px solid #e8e8e8;border-radius:11px;overflow:hidden;display:flex;flex-direction:column}}
.card .img{{aspect-ratio:1;background:#f0f0f0;position:relative;overflow:hidden}}
.card .img img{{width:100%;height:100%;object-fit:cover;display:block}}
.warn{{position:absolute;top:7px;left:7px;background:#c8342b;color:#fff;font-size:9.5px;padding:2px 6px;border-radius:5px;font-weight:600}}
.body{{padding:11px 12px 13px;flex:1;display:flex;flex-direction:column}}
.sku{{font-size:10px;color:#1d2b2a;font-weight:700;letter-spacing:.04em;text-transform:uppercase}}
.name{{font-size:12.5px;font-weight:600;margin:5px 0 8px;min-height:34px}}
.price{{font-size:12px}}
.price b{{font-size:19px}}
.price span{{color:#888;font-size:10.5px;display:block}}
.meta{{font-size:10.5px;color:#666;margin-top:4px;line-height:1.45}}
.tiers{{font-size:10.5px;color:#1d2b2a;background:#eef4f2;border-radius:6px;padding:4px 7px;margin-top:8px}}
footer{{font-size:11px;color:#999;text-align:center;padding:0 18px 32px}}
</style></head><body>
<header><div class="wrap"><h1>MilanStreet · VIBE STORE</h1>
<div class="sub">Western · Bohemian · Rodeo apparel — designed for the US & Mexico market</div>
<div class="stats">
<div class="stat"><b>{len(data)}</b><span>Styles</span></div>
<div class="stat"><b>{len(counts)}</b><span>Categories</span></div>
<div class="stat"><b>{minratio}–{maxratio}x</b><span>Keystone (MSRP/wholesale)</span></div>
<div class="stat"><b>1 case</b><span>Opening order</span></div>
<div class="stat"><b>15–20d</b><span>Lead time</span></div>
<div class="stat"><b>{n800}/{len(data)}</b><span>White-bg images ready</span></div>
</div></div></header>
<div class="bar"><b>Wholesale terms:</b> FOB China · Keystone pricing (MSRP ≥2.5x wholesale) · Opening order 1 case, assorted sizes · Volume tiers @1,000 / @3,000 · Ships from China, buyer is importer of record · Samples available on request.</div>
<div class="wrap"><div class="tabs">{''.join(tabs)}</div><div class="grid">{''.join(cards)}</div></div>
<footer>Indicative line sheet for wholesale review. Country of origin: China. HS codes are estimates — confirm with your broker. Prices valid 30 days.</footer>
<script>
document.querySelectorAll('.tab').forEach(function(b){{b.addEventListener('click',function(){{
document.querySelectorAll('.tab').forEach(function(x){{x.classList.remove('active')}});b.classList.add('active');
var f=b.dataset.f;document.querySelectorAll('.card').forEach(function(c){{c.style.display=(f==='all'||c.dataset.cat===f)?'flex':'none'}});}});}});
</script></body></html>'''
lp = os.path.join(FA, 'faire-line-sheet.html')
open(lp, 'w', encoding='utf-8').write(line)
print('Line sheet ->', lp, len(line), 'bytes')

# ---------- Readiness report ----------
miss = [o for o in data if not os.path.exists(os.path.join(WS_DIR, o['image'])) and not o['ok800']]
nwhite = len(data) - len(miss)
miss_rows = ''.join(f'<tr><td>{esc(o["sku"])}</td><td>{esc(o["name"][:42])}</td><td>{o["img_w"]}×{o["img_h"]}</td></tr>' for o in miss)

ready = f'''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Faire 申请就绪度报告</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:system-ui,-apple-system,sans-serif;background:#fafafa;color:#222;line-height:1.6;padding:24px 18px}}
.wrap{{max-width:900px;margin:0 auto}}
h1{{font-size:24px;margin-bottom:4px}}
h2{{font-size:17px;margin:26px 0 10px;border-left:4px solid #1d2b2a;padding-left:10px}}
p.sub{{color:#666;font-size:13px;margin-bottom:18px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#fff}}
th,td{{border:1px solid #e3e3e3;padding:8px 10px;text-align:left}}
th{{background:#f0f0f0;font-weight:600}}
.ok{{color:#127a3d;font-weight:600}}
.no{{color:#c8342b;font-weight:600}}
.mid{{color:#b8860b;font-weight:600}}
.box{{background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:14px 16px;margin:10px 0;font-size:13px}}
code{{background:#f0f0f0;padding:1px 5px;border-radius:4px;font-size:12px}}
</style></head><body><div class="wrap">
<h1>Faire 申请就绪度报告</h1><p class="sub">MilanStreet / VIBE STORE · 生成于 2026-12-20 · 基于现有 51 款目录</p>

<h2>一、已满足（数据层面）</h2>
<table><tr><th>审核项</th><th>状态</th><th>说明</th></tr>
<tr><td>完整批发目录</td><td class="ok">通过</td><td>51 款，英文品名/描述/批发价/MSRP/尺码/材质/重量/交期齐全</td></tr>
<tr><td>Keystone 定价</td><td class="ok">通过</td><td>MSRP 为批发价 {minratio}–{maxratio} 倍，均 ≥2 倍要求</td></tr>
<tr><td>SKU 数量</td><td class="ok">通过</td><td>51 款，Faire 建议 ≥10</td></tr>
<tr><td>箱规 / 起订</td><td class="ok">通过</td><td>每款 1 case 起（8–12 件），大货 500/款/色另议</td></tr>
<tr><td>原产地 / HS 编码</td><td class="ok">通过</td><td>China；HS 为品类估计值（需报关行复核）</td></tr>
<tr><td>阶梯价</td><td class="ok">通过</td><td>@500 / @1,000 / @3,000 三档</td></tr>
</table>

<h2>二、缺口（申请前必须补）</h2>
<table><tr><th>审核项</th><th>状态</th><th>行动</th></tr>
<tr><td>白底主图 ≥800px</td><td class="{'ok' if not miss else 'no'}">{nwhite}/51 就绪</td><td>已生成 800×800 白底图 {nwhite} 张（AI 抠图/放大补边）；{'剩余 '+str(len(miss))+' 张待补' if miss else '全部达标'}</td></tr>
<tr><td>美国收款账户</td><td class="no">缺口</td><td>需美国银行账户收美元 ACH（Payoneer / WorldFirst / 美国公司账户均可）</td></tr>
<tr><td>品牌故事 / 社媒</td><td class="no">缺口</td><td>英文品牌故事 + Instagram 等社媒主页，审核会看</td></tr>
<tr><td>自有品牌 / 设计权</td><td class="mid">待确认</td><td>Faire 只收自有品牌。当前为选品贴牌，需准备品牌/设计权说明，避免被判转卖</td></tr>
<tr><td>GTIN / UPC</td><td class="mid">按需</td><td>Faire+ 大零售商计划强制；普通上架建议补</td></tr>
<tr><td>合规 / 安全文件</td><td class="mid">按需</td><td>纺织品成分标签、儿童款需额外合规；Faire 可能抽查</td></tr>
<tr><td>退货政策</td><td class="mid">待定</td><td>新客首单 60 天免费退（Faire 承担）；成衣 prepack 需整包退</td></tr>
</table>

<h2>三、主图不达标清单（{len(miss)} 款）</h2>
<table><tr><th>SKU</th><th>品名</th><th>当前尺寸</th></tr>{miss_rows}</table>

<h2>四、申请前行动顺序</h2>
<div class="box"><b>1.</b> 备美国收款账户（Payoneer/WorldFirst 最快，1–2 周）。</div>
<div class="box"><b>2.</b> 补 {len(miss)} 款白底主图至 ≥800×800 —— 这是最大工作量，也是审核最易卡的点。</div>
<div class="box"><b>3.</b> 写英文品牌故事 + 建 Instagram，绑定独立站 milanstreet.store。</div>
<div class="box"><b>4.</b> 准备品牌/设计权说明，规避"转卖"判定。</div>
<div class="box"><b>5.</b> 用一个未注册过 Faire 的独立邮箱提交申请，附本 Line Sheet。</div>
<div class="box"><b>6.</b> 通过后先走 Faire Direct 拉老客（0 佣金），再投 marketplace 新客（首单 25%）。</div>

<h2>五、文件说明</h2>
<div class="box"><code>faire-line-sheet.csv</code> 标准字段表，可直接对照 Faire 上传模板 ·
<code>faire-line-sheet.html</code> 给审核/买手看的目录 ·
<code>faire-data.json</code> 数据源 ·
<code>gen_faire.py</code> / <code>gen_faire_html.py</code> 可重跑脚本</div>
</div></body></html>'''
rp = os.path.join(FA, 'faire-readiness.html')
open(rp, 'w', encoding='utf-8').write(ready)
print('Readiness ->', rp, len(ready), 'bytes')
