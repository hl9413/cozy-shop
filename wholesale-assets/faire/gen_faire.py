# -*- coding: utf-8 -*-
"""把现有批发目录改造成 Faire 审核/上架格式。
输入：wholesale-catalog.csv（批发价与现有目录一致）+ products.json（尺码/描述）
输出：
  - faire-line-sheet.csv   英文标准字段，可直接对照 Faire 批量上传
  - faire-data.json        供 HTML 报告渲染
定价：MSRP = floor(批发价*2.5)+0.99，保证 keystone (>=2x)
Faire 起订：按 case（1 case 起），不同于大货 500/款/色
"""
import json, csv, os, math, struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FA = os.path.join(ROOT, 'wholesale-assets', 'faire')

prod = json.load(open(os.path.join(ROOT, 'public', 'products.json'), encoding='utf-8'))
pmap = {p['id']: p for p in prod}

# 品类 -> (英文名, case件数, 尺码范围, HS编码估计, 交期天, 图片类型)
META = {
    'men_shirt':   ('Men’s Western Shirts', 12, 'S–XXL', '6205.30', 20, 'Lifestyle / flat'),
    'women_shirt': ('Women’s Bohemian Tops', 12, 'S–XXL', '6206.40', 20, 'Lifestyle / flat'),
    'leggings':    ('Women’s Pants & Leggings', 12, 'One size / S–XL', '6204.63', 20, 'Lifestyle / flat'),
    'denim_bag':   ('Denim Bags', 8, 'One size', '4202.92', 15, 'Lifestyle / flat'),
}

def jpg_size(fp):
    try:
        with open(fp, 'rb') as f:
            f.read(2)
            while True:
                b = f.read(1)
                if not b: return None
                if b != b'\xff': continue
                m = f.read(1)
                while m == b'\xff': m = f.read(1)
                if m in (b'\xd8', b'\xd9', b'\x01') or 0xd0 <= m[0] <= 0xd7: continue
                seg = struct.unpack('>H', f.read(2))[0]
                if m[0] in (0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf):
                    f.read(1); h, w = struct.unpack('>HH', f.read(4)); return (w, h)
                f.seek(seg - 2, 1)
    except Exception:
        return None

rows_src = list(csv.DictReader(open(os.path.join(ROOT, 'wholesale-assets', 'wholesale-catalog.csv'), encoding='utf-8-sig')))

out = []
for r in rows_src:
    sku = r['SKU']
    p = pmap.get(sku, {})
    cat = p.get('category', 'men_shirt')
    cen, case, sizes, hs, lead, imgt = META.get(cat, META['men_shirt'])
    w500 = float(r['批发价@500'])
    msrp = float(math.floor(w500 * 2.5) + 0.99)
    ratio = round(msrp / w500, 2)
    img = r['图片']
    sz = jpg_size(os.path.join(ROOT, 'public', 'images', img))
    ok800 = bool(sz and min(sz) >= 800)
    desc = (p.get('description_en') or '').split('【')[0].strip()
    out.append({
        'sku': sku, 'name': r['品名(英文)'], 'cat': cen, 'desc': desc,
        'w500': w500, 'w1000': float(r['批发价@1000']), 'w3000': float(r['批发价@3000']),
        'msrp': msrp, 'ratio': ratio,
        'case': case, 'sizes': sizes, 'material': r['材质'], 'weight': float(r['单件重量(kg)']),
        'origin': 'China', 'hs': hs, 'lead': lead,
        'moq_faire': '1 case (%d pcs)' % case, 'moq_bulk': r['MOQ(件/款/色)'],
        'image': img, 'img_w': sz[0] if sz else 0, 'img_h': sz[1] if sz else 0,
        'ok800': ok800, 'imgt': imgt,
    })

# CSV
cols = [('SKU','sku'),('Product Name','name'),('Category','cat'),('Description','desc'),
        ('Wholesale Price USD','w500'),('MSRP USD','msrp'),('Keystone Ratio','ratio'),
        ('Case Size pcs','case'),('Size Range','sizes'),('Material','material'),
        ('Unit Weight kg','weight'),('Country of Origin','origin'),('HS Code est','hs'),
        ('Lead Time days','lead'),('Faire Order Minimum','moq_faire'),('Bulk MOQ','moq_bulk'),
        ('Main Image','image'),('Image >=800px','ok800'),('Image Type','imgt')]
cp = os.path.join(FA, 'faire-line-sheet.csv')
with open(cp, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([c[0] for c in cols])
    for o in out:
        w.writerow([o[c[1]] for c in cols])
print('CSV ->', cp, len(out), 'rows')

json.dump(out, open(os.path.join(FA, 'faire-data.json'), 'w', encoding='utf-8'), ensure_ascii=False)

n800 = sum(1 for o in out if o['ok800'])
minratio = min(o['ratio'] for o in out)
print('主图>=800:', n800, '/', len(out), ' 最小keystone:', minratio)
