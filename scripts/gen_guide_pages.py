#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成三语田园图鉴 guide.html / zh-CN/guide.html / ja/guide.html。

数据源：scripts/guide_data.json（由 extract_guide_data.js 从游戏源码提取）
图片：assets/guide/<key>.png —— 游戏 3D 模型真实缩略图；作物用手绘 SVG。
改数值/加物品 → 改游戏源码后重跑 extract_guide_data.js，再跑本脚本。
"""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'scripts/guide_data.json').read_text(encoding='utf-8'))
ITEMS = DATA['items']
VERSION = '2026.12.24'

CROPS = {'carrot', 'wheat', 'cabbage', 'pumpkin'}
# 保留原有精写作物说明（游戏里作物无描述词条）
CROP_NOTES = {
    'zh': {
        'carrot': '种子最便宜、回本最快，开局滚动资金的主力。收割区域的伙伴补种时也默认选它。',
        'wheat': '比胡萝卜贵一点点，收益也高一点点，生长节奏略长。没有喷灌站时手动浇水的间隔更从容。',
        'cabbage': '中期主力：单位时间收益高于胡萝卜和小麦。配合喷灌站托管浇水时表现最好。',
        'pumpkin': '单位时间收益最高的作物，也是唯一需要解锁条件的品种。种子贵，钱紧时先别铺满。',
    },
    'en': {
        'carrot': 'Cheapest seed, fastest payback — the engine of your early economy. Helpers also replant it by default.',
        'wheat': 'A little pricier and a little more profitable than carrot, with a slower growth rhythm — gentler for hand-watering.',
        'cabbage': 'A mid-game staple with better returns per second than carrot or wheat. Best paired with a sprinkler.',
        'pumpkin': 'The highest yield per second, and the only crop with an unlock condition. Pricey seed — do not fill every plot early.',
    },
    'ja': {
        'carrot': '一番安い種で最も早く回収できる、序盤の資金稼ぎの主役。仲間が植え直すときも既定で選ばれます。',
        'wheat': 'ニンジンより少し高価で少し利益が高く、生育も少しゆっくり。手動散水の間隔が取りやすいです。',
        'cabbage': '時間あたりの収益が高い中盤の主力。スプリンクラーとの相性が最高です。',
        'pumpkin': '時間あたり収益が最高で、唯一解放条件のある作物。種が高いので序盤は敷き詰めないで。',
    },
}

# 三语文案
T = {
    'zh': {
        'lang': 'zh-CN', 'dir': '', 'title': 'SUPUZZ 田园图鉴 · 蔬菜 / 农田 / 建筑 / 树木 / 宠物 / 装饰',
        'desc': 'SUPUZZ 田园完整内容图鉴：4 种蔬菜、3 种菜田、18 种建筑、10 种树木、34 种宠物、10 种装饰与铁轨小火车，含造价、占地、解锁条件与实际收益。图片取自游戏 3D 模型。',
        'ogtitle': 'SUPUZZ 田园图鉴 · SUPUZZ GARDEN',
        'ogdesc': '作物、农田、建筑、树木、宠物、装饰一次查全：造价、解锁等级、效果与实际收益都在这里。',
        'h1': '田园图鉴',
        'lead': '从第一粒种子到自动化农庄，游戏里每一种作物、菜田、建筑、树木、宠物和庭院装饰，都在这里。造价、解锁等级、收益和作用一次看清，方便你提前规划这座小农场。',
        'meta': ('数据版本', '项内容', '图片来自游戏 3D 模型'),
        'filter_aria': '按分类筛选', 'all': '全部',
        'search_label': '搜索图鉴内容', 'search_ph': '搜索名称或关键词，例如「售价」「喷灌」',
        'empty': '没有找到匹配的内容，换个关键词试试。',
        'cats': {'crops': '蔬菜', 'fields': '农田', 'buildings': '建筑', 'trees': '树木',
                 'pets': '宠物', 'decor': '装饰', 'rails': '铁轨'},
        'sub': {'buildings_lv1': '起步三件套', 'fishery': '碧水渔场专属'},
        'stat': {'seed': '种子', 'price': '售价', 'duration': '有效生长', 'profit': '单块净收',
                 'cost': '造价', 'footprint': '占地', 'tier': '解锁', 'desc': '作用'},
        'g': ' G', 'sec': ' 秒', 'lv': 'Lv.', 'start': '起', 'free': '开局可用',
        'note_title': '关于数值的几个提醒',
        'note': [
            '「有效生长」指土壤湿润时才累计的时间。土壤干透后作物会停止生长，直到下雨或再次浇水。',
            '手动浇水一次消耗 1 份储水。初始储水 6 份，每口<b>水井</b>再加 6 份，去主农场的水井可以重新打满。',
            '收获后作物进入<b>菜篮</b>，在主农场的菜摊统一出售；仓库、物流中心与集团总部会提高售价。',
            '宠物会自己在农场里活动，<b>海洋宠物</b>只能放在水域；<b>小火车</b>要轨道接成闭环才会出发。',
        ],
        'inv_eyebrow': 'START YOUR OWN', 'inv_h': '看懂了，<br>就去种一片自己的田野。',
        'inv_p': '打开网页版，立刻开始种田。', 'inv_btn': '在线开始',
        'inv_foot': 'make room for slow days.', 'skip': '跳到正文',
        'imgalt': '{}的3D模型缩略图', 'logoalt': 'SUPUZZ 田园网站图标',
        'oglocale': 'zh_CN', 'ogalt': ['ja_JP', 'en_US'], 'jsonld_name': 'SUPUZZ 田园内容图鉴',
    },
    'en': {
        'lang': 'en', 'dir': 'en/', 'title': 'SUPUZZ Garden Field Guide · Crops / Fields / Buildings / Trees / Pets',
        'desc': 'Complete SUPUZZ Garden field guide: 4 crops, 3 field plots, 18 buildings, 10 trees, 34 pets, 10 decorations and the rail train — with costs, footprints, unlocks and returns. Images rendered from the game 3D models.',
        'ogtitle': 'SUPUZZ Garden Field Guide · SUPUZZ GARDEN',
        'ogdesc': 'Crops, fields, buildings, trees, pets and decorations in one place — costs, unlock levels, effects and returns.',
        'h1': 'Field Guide',
        'lead': 'From the first seed to a fully automated farm — every crop, field plot, building, tree, pet and garden decoration in the game. Costs, unlock levels, effects and returns in one place, so you can plan your little farm ahead of time.',
        'meta': ('Data version', 'entries', 'Images from the game 3D models'),
        'filter_aria': 'Filter by category', 'all': 'All',
        'search_label': 'Search the field guide', 'search_ph': 'Search by name or keyword, e.g. “price”, “sprinkler”',
        'empty': 'Nothing matched — try another keyword.',
        'cats': {'crops': 'Vegetables', 'fields': 'Fields', 'buildings': 'Buildings', 'trees': 'Trees',
                 'pets': 'Pets', 'decor': 'Decor', 'rails': 'Rails'},
        'sub': {'buildings_lv1': 'Starter trio', 'fishery': 'Bluewater Fishery only'},
        'stat': {'seed': 'Seed', 'price': 'Sell', 'duration': 'Growth', 'profit': 'Net / plot',
                 'cost': 'Cost', 'footprint': 'Size', 'tier': 'Unlock', 'desc': 'Effect'},
        'g': ' G', 'sec': ' s', 'lv': 'Lv.', 'start': '+', 'free': 'Available at start',
        'note_title': 'A few notes on the numbers',
        'note': [
            '“Growth” only counts while the soil is moist. Dry soil pauses growth until rain or another watering.',
            'Hand-watering uses 1 unit of stored water. You start with 6; each <b>well</b> adds 6, and you can refill at the main farm well.',
            'Harvested crops go into the <b>basket</b> and sell at the main farm stall; the warehouse, logistics hub and HQ raise the price.',
            'Pets roam the farm on their own; <b>marine pets</b> can only be placed in water; the <b>train</b> departs only when the rails form a closed loop.',
        ],
        'inv_eyebrow': 'START YOUR OWN', 'inv_h': 'Now go plant<br>a field of your own.',
        'inv_p': 'Open the web build and start farming.', 'inv_btn': 'Play now',
        'inv_foot': 'make room for slow days.', 'skip': 'Skip to content',
        'imgalt': '{} 3D model thumbnail', 'logoalt': 'SUPUZZ Garden site icon',
        'oglocale': 'en_US', 'ogalt': ['zh_CN', 'ja_JP'], 'jsonld_name': 'SUPUZZ Garden Field Guide',
    },
    'ja': {
        'lang': 'ja', 'dir': 'ja/', 'title': 'SUPUZZ ガーデン図鑑 · 作物 / 菜園 / 建物 / 樹木 / ペット',
        'desc': 'SUPUZZ ガーデンの完全図鑑：作物4種、菜園3種、建物18種、樹木10種、ペット34種、装飾10種と鉄道を掲載。費用、広さ、解放条件、収益つき。画像はゲームの3Dモデルから生成。',
        'ogtitle': 'SUPUZZ ガーデン図鑑 · SUPUZZ GARDEN',
        'ogdesc': '作物、菜園、建物、樹木、ペット、装飾を一か所で：費用、解放レベル、効果、収益を確認。',
        'h1': 'フィールド図鑑',
        'lead': '最初の種から完全自動化された農場まで。ゲーム内のすべての作物、菜園、建物、樹木、ペット、庭の装飾を掲載。費用、解放レベル、効果、収益を一か所で確認でき、自分の農場を前もって計画できます。',
        'meta': ('データ版', '項目', '画像はゲームの3Dモデルから生成'),
        'filter_aria': 'カテゴリーで絞り込む', 'all': 'すべて',
        'search_label': '図鑑を検索', 'search_ph': '名前やキーワードで検索（例：費用、スプリンクラー）',
        'empty': '一致する項目がありません。別のキーワードをお試しください。',
        'cats': {'crops': '野菜', 'fields': '菜園', 'buildings': '建物', 'trees': '樹木',
                 'pets': 'ペット', 'decor': '装飾', 'rails': '線路'},
        'sub': {'buildings_lv1': '序盤の三種', 'fishery': '碧水漁場のみ'},
        'stat': {'seed': '種', 'price': '売値', 'duration': '生育', 'profit': '1区画利益',
                 'cost': '費用', 'footprint': '広さ', 'tier': '解放', 'desc': '効果'},
        'g': ' G', 'sec': ' 秒', 'lv': 'Lv.', 'start': 'から', 'free': '最初から利用可',
        'note_title': '数値についての注意',
        'note': [
            '「生育」は土が湿っているときだけ進みます。乾くと雨か散水まで停止します。',
            '手動散水は貯水を1消費。初期貯水は6、<b>井戸</b>ごとに+6、本農場の井戸で refill できます。',
            '収穫物は<b>かご</b>に入り本農場の売店で販売。倉庫・物流センター・本社が売値を上げます。',
            'ペットは農場を自由に歩き回り、<b>海洋ペット</b>は水域にのみ配置可。<b>列車</b>は線路が閉じた輪のときだけ出発します。',
        ],
        'inv_eyebrow': 'START YOUR OWN', 'inv_h': '準備ができたら、<br>自分だけの畑を',
        'inv_p': 'Web版を開いて、すぐに農場を始めましょう。', 'inv_btn': '今すぐ遊ぶ',
        'inv_foot': 'make room for slow days.', 'skip': '本文へスキップ',
        'imgalt': '{}の3Dモデルサムネイル', 'logoalt': 'SUPUZZ ガーデンのサイトアイコン',
        'oglocale': 'ja_JP', 'ogalt': ['zh_CN', 'en_US'], 'jsonld_name': 'SUPUZZ ガーデン図鑑',
    },
}

CAT_ORDER = ['crops', 'fields', 'buildings', 'trees', 'pets', 'decor', 'rails']
PLAY_LANG = {'zh': 'zh-CN', 'en': 'en', 'ja': 'ja'}
# 无脚本时的兜底站内导航，与其余页面（components/toolbar.js 与 components/footer.js 挂载的 toolbar/footer）保持一致。
NOSCRIPT = {
    'zh': '<a href="/zh-CN/">首页</a><a href="/zh-CN/blog.html">博客</a><a href="/zh-CN/guide.html">田园图鉴</a><a href="/zh-CN/changelog.html">游戏更新日志</a><a href="/zh-CN/privacy.html">隐私说明</a>',
    'en': '<a href="/">Home</a><a href="/blog.html">Blog</a><a href="/guide.html">Field guide</a><a href="/changelog.html">Game changelog</a><a href="/privacy.html">Privacy</a>',
    'ja': '<a href="/ja/">ホーム</a><a href="/ja/blog.html">ブログ</a><a href="/ja/guide.html">フィールド図鑑</a><a href="/ja/changelog.html">ゲーム更新履歴</a><a href="/ja/privacy.html">プライバシー</a>',
}
CANON = {'zh': 'https://game.supuzz.com/zh-CN/guide.html', 'en': 'https://game.supuzz.com/guide.html', 'ja': 'https://game.supuzz.com/ja/guide.html'}
MANIFEST = {'zh': '/zh-CN/manifest.json', 'en': '/manifest.json', 'ja': '/ja/manifest.json'}


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def count(cat):
    return sum(1 for i in ITEMS if i['category'] == cat)


def tier_label(t, key, L):
    """解锁标签：用 tier 映射五阶段；宠物/装饰多为开局可用。"""
    if t is None:
        t = 0
    if t == 'fishery':
        return L['sub']['fishery']
    tiers = {
        'zh': ['Lv.1 起', 'Lv.2 起', 'Lv.3 起', 'Lv.4 起', 'Lv.5 起'],
        'en': ['Lv.1+', 'Lv.2+', 'Lv.3+', 'Lv.4+', 'Lv.5+'],
        'ja': ['Lv.1から', 'Lv.2から', 'Lv.3から', 'Lv.4から', 'Lv.5から'],
    }
    lv = min(int(t), 4)
    return tiers[L['tag']][lv]


def card(item, L):
    key = item['key']
    name = esc(item['name'][L['tag']])
    tag = tier_label(item.get('tier'), key, L)
    stats = []
    if item['category'] == 'crops':
        notes = CROP_NOTES[L['tag']].get(key, '')
        desc = esc(notes)
        stats = [
            (L['stat']['seed'], str(item['cost']) + L['g']),
            (L['stat']['price'], str(item['price']) + L['g']),
            (L['stat']['duration'], str(item['duration']) + L['sec']),
            (L['stat']['profit'], '+' + str(item['price'] - item['cost']) + L['g']),
        ]
        icon = f'<svg viewBox="0 0 48 48" aria-hidden="true"><use href="#i-{key}"/></svg>'
    else:
        desc = esc(item['desc'][L['tag']] or '')
        w, d = item.get('w', 1), item.get('d', 1)
        # 小数占地（宠物/树/装饰）用「N 格」表述更直观；菜田/建筑用 宽×深
        small = {'zh': ' 格', 'en': ' tile', 'ja': ' マス'}
        if w < 1 or d < 1:
            size = ('1' + small[L['tag']]) if w == d else (f'{w:g}×{d:g}')
        else:
            size = f'{w:g}×{d:g}'
        stats = [
            (L['stat']['cost'], str(item['cost']) + L['g']),
            (L['stat']['footprint'], size),
        ]
        alt = esc(L['imgalt'].format(item['name'][L['tag']]))
        icon = f'<img src="/assets/guide/{key}.png" alt="{alt}" width="40" height="40" loading="lazy" decoding="async">'
    s = L['stat']
    search = ' '.join([item['name'][L['tag']], item['name']['en'], item['name']['zh'], key, str(item['cost'])])
    html = f'''          <article class="gcard" data-search="{esc(search)}">
            <div class="gcard-top"><span class="gicon">{icon}</span><div><h3 class="gname">{name}</h3><span class="gtag">{esc(tag)}</span></div></div>
'''
    if desc:
        html += f'            <p class="gdesc">{desc}</p>\n'
    html += '            <div class="gstats">\n'
    for label, val in stats:
        html += f'              <div class="gstat">{label}<b>{val}</b></div>\n'
    html += '            </div>\n          </article>\n'
    return html


# 建筑分组标题（三语）
BUILDING_GROUPS = [
    (0, {'zh': 'Lv.1 小农田园 · 起步三件套', 'en': 'Lv.1 Little Farm · Starter Trio', 'ja': 'Lv.1 小農園 · 序盤の三種'}),
    (1, {'zh': 'Lv.2 家庭农场 · 照料自动化', 'en': 'Lv.2 Family Farm · Automated Care', 'ja': 'Lv.2 家族農場 · 自動世話'}),
    (2, {'zh': 'Lv.3 机械化农庄 · 机器下田', 'en': 'Lv.3 Mechanized Farm · Machines in the Field', 'ja': 'Lv.3 機械化農場 · 機械が畑へ'}),
    (3, {'zh': 'Lv.4 农业合作社 · 产销联动', 'en': 'Lv.4 Cooperative · Production & Sales', 'ja': 'Lv.4 農業組合 · 生産と販売'}),
    (4, {'zh': 'Lv.5 农业集团 · 终局版图', 'en': 'Lv.5 Agri-Group · The Final Empire', 'ja': 'Lv.5 農業グループ · 最終盤'}),
    ('fishery', {'zh': '碧水渔场专属', 'en': 'Bluewater Fishery Only', 'ja': '碧水漁場のみ'}),
]


def gsec_head(cat, L):
    c = count(cat)
    desc = {
        'zh': {'crops': '4 种蔬菜，种子价、售价、生长时间与净收益一览。',
               'fields': '3 种可自由布置的菜田，按占地和形状挑选。',
               'buildings': '18 种建筑按农场等级逐步解锁，从住宿、储水一路到全自动收割与销售。',
               'trees': '10 种树木，把农庄点成四季不同的风景。',
               'pets': '34 种宠物会自己在农场活动，海洋宠物只能放在水域。',
               'decor': '10 种庭院装饰，给田埂和院子添点细节。',
               'rails': '铺轨道、接闭环，小火车就会自己出发。'},
        'en': {'crops': 'Four crops with seed cost, sell price, growth time and net profit at a glance.',
               'fields': 'Three placeable field plots — pick by footprint and shape.',
               'buildings': 'Eighteen buildings unlock by farm level, from beds and water to full automation.',
               'trees': 'Ten trees to dress your farm in every season.',
               'pets': 'Thirty-four pets roam the farm; marine pets live only in water.',
               'decor': 'Ten garden decorations to add detail to fields and yards.',
               'rails': 'Lay rails into a closed loop and the little train departs on its own.'},
        'ja': {'crops': '作物4種。種の値段、売値、生育時間、純利益を一覧で。',
               'fields': '自由に配置できる菜園3種。広さと形で選べます。',
               'buildings': '建物18種は農場レベルで解放。住まいと水から完全自動化まで。',
               'trees': '樹木10種で、農場を四季の景色に。',
               'pets': 'ペット34種が農場を自由に歩き回ります。海洋ペットは水域のみ。',
               'decor': '庭の装飾10種で、畑や庭にディテールを。',
               'rails': '線路を閉じた輪にすると、列車が自動で出発します。'},
    }
    d = desc[L['tag']][cat]
    return (f'        <div class="gsection-head">\n'
            f'          <h2>{L["cats"][cat]}</h2>\n'
            f'          <p>{d}<span class="gcount-badge">{c}</span></p>\n'
            f'        </div>\n')


def section(cat, L):
    items = [i for i in ITEMS if i['category'] == cat]
    h = f'      <section class="gsection" id="{cat}" data-cat="{cat}">\n'
    h += gsec_head(cat, L)
    if cat == 'buildings':
        for tier, title in BUILDING_GROUPS:
            group = [i for i in items if i.get('tier') == tier]
            if not group:
                continue
            label = title[L['tag']]
            h += f'        <h3 class="gsub">{label}</h3>\n        <div class="ggrid">\n'
            for i in group:
                h += card(i, L)
            h += '        </div>\n'
    else:
        h += '        <div class="ggrid">\n'
        for i in items:
            h += card(i, L)
        h += '        </div>\n'
    h += '      </section>\n'
    return h


def head(L, tag):
    canon = CANON[tag]
    alts = ''.join(f'  <link rel="alternate" hreflang="{hl}" href="{CANON[tagc]}">\n'
                   for hl, tagc in (('ja', 'ja'), ('zh-CN', 'zh'), ('en', 'en')))
    ogalts = ''.join(f'  <meta property="og:locale:alternate" content="{a}">\n' for a in L['ogalt'])
    ld = {
        '@context': 'https://schema.org', '@type': 'ItemList',
        'name': L['jsonld_name'], 'description': L['desc'],
        'url': canon, 'numberOfItems': len(ITEMS),
        'itemListElement': [
            {'@type': 'ListItem', 'position': n, 'name': {c: i['name'][c] for c in ('zh', 'en', 'ja')}}
            for n, i in enumerate(ITEMS, 1)
        ],
    }
    return f'''<!doctype html>
<html lang="{L['lang']}">
<head>
  <meta charset="utf-8">
  <script src="/components/consent.js"></script>
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="max-image-preview:large">
  <meta name="theme-color" content="#fff8e8">
  <title>{esc(L['title'])}</title>
  <meta name="description" content="{esc(L['desc'])}">
  <link rel="canonical" href="{canon}">
{alts}  <link rel="alternate" hreflang="x-default" href="{CANON['en']}">
  <meta property="og:locale" content="{L['oglocale']}">
{ogalts}  <meta property="og:type" content="article">
  <meta property="og:site_name" content="SUPUZZ GARDEN">
  <meta property="og:title" content="{esc(L['ogtitle'])}">
  <meta property="og:description" content="{esc(L['ogdesc'])}">
  <meta property="og:url" content="{canon}">
  <meta property="og:image" content="https://game.supuzz.com/assets/farm-preview.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="SUPUZZ Garden farm">
  <link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="/assets/icon.svg" type="image/svg+xml" sizes="any">
  <link rel="icon" href="/assets/favicon-16x16.png" type="image/png" sizes="16x16">
  <link rel="icon" href="/assets/favicon-32x32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="icon" type="image/png" sizes="64x64" href="/assets/icon-light.png" media="(prefers-color-scheme: light)">
  <link rel="icon" type="image/png" sizes="64x64" href="/assets/icon-dark.png" media="(prefers-color-scheme: dark)">
  <link rel="manifest" href="{MANIFEST[tag]}">
  <link rel="preconnect" href="https://game.supuzz.cn" crossorigin>
  <link rel="stylesheet" href="/site.css">
  <script defer src="/analytics.js"></script>
  <script defer src="/components/toolbar.js"></script>
  <script defer src="/components/footer.js"></script>
  <script defer src="/components/feedback.js"></script>
  <script defer src="/site.js"></script>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <link rel="stylesheet" href="/comic.css">
</head>
'''


def sprite_defs():
    """作物手绘 SVG symbol（从原图鉴保留）。"""
    return '''  <svg class="sprite" aria-hidden="true" focusable="false"><defs>
    <symbol id="i-carrot" viewBox="0 0 48 48"><path d="M24 44c-2 0-3-1-3-3 0-8 4-19 9-27 1-2 4-2 5 0 1 7-1 19-8 27-1 2-2 3-3 3z" fill="#e99943"/><path d="M28 12c-5-1-9-4-11-9 5 0 9 2 12 6M31 11c0-5 2-9 6-11-1 5-3 9-6 11" stroke="#6b9e4e" stroke-width="3" fill="none" stroke-linecap="round"/></symbol>
    <symbol id="i-wheat" viewBox="0 0 48 48"><path d="M24 45V12" stroke="#b79b4a" stroke-width="3" stroke-linecap="round"/><g fill="#e6d08a"><ellipse cx="19" cy="16" rx="4" ry="7" transform="rotate(-30 19 16)"/><ellipse cx="29" cy="16" rx="4" ry="7" transform="rotate(30 29 16)"/><ellipse cx="19" cy="26" rx="4" ry="7" transform="rotate(-30 19 26)"/><ellipse cx="29" cy="26" rx="4" ry="7" transform="rotate(30 29 26)"/><ellipse cx="24" cy="10" rx="3.5" ry="6"/></g></symbol>
    <symbol id="i-cabbage" viewBox="0 0 48 48"><circle cx="24" cy="27" r="15" fill="#c7dd96"/><path d="M24 13c-6 5-6 22 0 28M24 13c6 5 6 22 0 28M12 25c8 2 16 2 24 0" stroke="#8fb564" stroke-width="2" fill="none"/></symbol>
    <symbol id="i-pumpkin" viewBox="0 0 48 48"><ellipse cx="24" cy="29" rx="17" ry="13" fill="#e8a13c"/><path d="M24 17c-6 0-9 5-9 12s3 12 9 12 9-5 9-12-3-12-9-12z" stroke="#c9822a" stroke-width="1.5" fill="none"/><path d="M24 17v-6M24 12c2-3 5-4 8-3" stroke="#6b9e4e" stroke-width="3" fill="none" stroke-linecap="round"/></symbol>
  </defs></svg>
'''


def page(tag):
    L = dict(T[tag]); L['tag'] = tag
    intro = f'''{head(L, tag)}<body>
  <a class="skip" href="#main">{L['skip']}</a>
  <div data-chrome="toolbar"><noscript>{NOSCRIPT[tag]}</noscript></div>
{sprite_defs()}
  <main id="main">
    <section class="guide-hero wrap">
      <p class="eyebrow"><span class="sun" aria-hidden="true">☀</span> FIELD GUIDE</p>
      <h1>{L['h1']}</h1>
      <p class="guide-lead">{L['lead']}</p>
      <p class="guide-meta">{L['meta'][0]} {VERSION} <span>·</span> {len(ITEMS)} {L['meta'][1]} <span>·</span> {L['meta'][2]}</p>
    </section>

    <div class="toolbar">
      <div class="wrap">
        <div class="chips" role="group" aria-label="{L['filter_aria']}">
          <button class="chip" type="button" data-filter="all" aria-pressed="true">{L['all']}</button>
'''
    for c in CAT_ORDER:
        intro += f'          <button class="chip" type="button" data-filter="{c}" aria-pressed="false">{L["cats"][c]} {count(c)}</button>\n'
    intro += f'''        </div>
        <div class="gsearch">
          <label class="sr-only" for="gsearch">{L['search_label']}</label>
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5 21 21"/></svg>
          <input id="gsearch" type="search" placeholder="{esc(L['search_ph'])}" autocomplete="off">
        </div>
        <p class="gcount" id="gcount" aria-live="polite">{len(ITEMS)}</p>
      </div>
    </div>

    <div class="wrap">
      <p class="gempty" id="gempty" hidden>{L['empty']}</p>
'''
    body = ''.join(section(c, L) for c in CAT_ORDER)
    notes = '\n'.join(f'            <li>{n}</li>' for n in L['note'])
    footer = f'''      <div class="gnote">
        <h4>{L['note_title']}</h4>
        <ul>
{notes}
        </ul>
      </div>
    </div>
    <section class="invitation wrap" id="start"><div class="invitation-copy"><p class="eyebrow">{L['inv_eyebrow']}</p><h2>{L['inv_h']}</h2><p>{L['inv_p']}</p><div class="actions"><a class="button primary" href="https://game.supuzz.cn/play/?lang={PLAY_LANG[tag]}" data-game-event="web_launch" aria-disabled="true" tabindex="-1">{L['inv_btn']}</a></div></div><div class="invitation-art" aria-hidden="true"><img src="/assets/icon.svg" alt="{esc(L['logoalt'])}" width="190" height="190"><span>{L['inv_foot']}</span></div></section>
  </main>
  <div data-chrome="footer"><noscript>{NOSCRIPT[tag]}</noscript></div>
  <script defer src="/guide.js"></script>
</body>
</html>
'''
    return intro + body + footer


for tag, path in [('zh', ROOT / 'zh-CN/guide.html'), ('en', ROOT / 'guide.html'), ('ja', ROOT / 'ja/guide.html')]:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page(tag), encoding='utf-8')
    print('生成', path.relative_to(ROOT), len(page(tag)), '字节')
