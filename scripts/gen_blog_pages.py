#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成三语博客专栏页、文章页与 Atom feed。

这是内容维护工具，**不是构建步骤**：站点本身是纯静态文件，改完刷新即可生效。
改博客文案后运行 `python3 scripts/gen_blog_pages.py`，产物直接写回仓库：

  blog.html / zh-CN/blog.html / ja/blog.html
  每篇文章的 <slug>.html / zh-CN/<slug>.html / ja/<slug>.html
  blog-feed.xml

新增文章时记得同步：栏目页卡片（由 ARTICLES 顺序自动生成）、sitemap（含 image 扩展）、
以及 site-chrome.js 的 PORTABLE；新文章若放在根目录或 en/、ja/ 下，stage.sh 的通配复制
会自动带进 dist。
"""
import json
import re
from pathlib import Path

GTM_HEAD = """  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-TP4GDHX4');</script>
  <!-- End Google Tag Manager -->"""
GTM_BODY = """  <!-- Google Tag Manager (noscript) -->
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TP4GDHX4" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <!-- End Google Tag Manager (noscript) -->"""

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://game.supuzz.com'
FEED_URL = SITE + '/blog-feed.xml'
LATEST_DATE = '2026-12-21'
LATEST_DATE_W3C = LATEST_DATE + 'T00:00:00Z'

# 语言级配置（站点名、导航文案、hreflang 等）
L = {
    'zh': {
        'dir': 'zh-CN', 'htmlLang': 'zh-CN', 'locale': 'zh_CN', 'site': 'SUPUZZ 田园',
        'brandSub': 'SUPUZZ GARDEN', 'home': '首页', 'blog': '博客',
        'breadcrumb': '面包屑导航', 'feedTitle': 'SUPUZZ 田园 · 博客',
        'feedSubtitle': '建造笔记与玩法文章：珊瑚海底世界、农场经营、渔场捕鱼的思路与细节。',
        'feedLink': '订阅博客更新（Atom）',
        'homePath': '/zh-CN/', 'blogPath': '/zh-CN/blog.html',
    },
    'en': {
        'dir': '', 'htmlLang': 'en', 'locale': 'en_US', 'site': 'SUPUZZ Garden',
        'brandSub': 'CREATE YOUR LITTLE WORLD', 'home': 'Home', 'blog': 'Blog',
        'breadcrumb': 'Breadcrumb', 'feedTitle': 'SUPUZZ Garden · Blog',
        'feedSubtitle': 'Build notes and gameplay articles about coral reefs, starting a farm, fishing and running a small farm.',
        'feedLink': 'Subscribe to the blog (Atom)',
        'homePath': '/', 'blogPath': '/blog.html',
    },
    'ja': {
        'dir': 'ja', 'htmlLang': 'ja', 'locale': 'ja_JP', 'site': 'SUPUZZ ガーデン',
        'brandSub': 'SUPUZZ GARDEN', 'home': 'ホーム', 'blog': 'ブログ',
        'breadcrumb': 'パンくずリスト', 'feedTitle': 'SUPUZZ ガーデン · ブログ',
        'feedSubtitle': 'サンゴ礁づくり、農場のはじめ方、漁場での魚釣りなど、実際に手を動かして見つけた建造ノート。',
        'feedLink': 'ブログの更新を購読（Atom）',
        'homePath': '/ja/', 'blogPath': '/ja/blog.html',
    },
}

# 栏目页文案（三语）
INDEX = {
    'zh': {
        'title': '博客 · 种田、珊瑚与渔场建造笔记 | SUPUZZ 田园',
        'desc': 'SUPUZZ 田园博客：种田新手怎么开局、珊瑚海底世界怎么搭、渔场怎么捕鱼，以及农场经营与建造的思路与细节。免费网页版农场游戏，边读边玩。',
        'keywords': 'SUPUZZ 田园,博客,种田游戏,农场经营,珊瑚海底世界,渔场捕鱼,免费网页游戏',
        'h1': '博客',
        'intro': '这里收集 SUPUZZ 田园的建造笔记与玩法文章。每一篇都从一次实际经营出发，讲清楚能做什么、怎么做，以及哪些细节值得留意。',
        'eyebrow': 'BLOG · 建造笔记',
        'cardLink': '读这篇建造笔记',
        'ogAlt': 'SUPUZZ 田园 · 农场与珊瑚礁与鱼群',
    },
    'en': {
        'title': 'Blog · Farming, Coral & Fishing Build Notes | SUPUZZ Garden',
        'desc': 'The SUPUZZ Garden blog: how to start a farm, build an undersea coral world, fish in the fishery, and the small decisions behind a working farm. A free browser farming game you can play while you read.',
        'keywords': 'SUPUZZ Garden,blog,farming game,coral reef guide,fishing game,farm guide,free browser game',
        'h1': 'Blog',
        'intro': 'Build notes and gameplay articles from SUPUZZ Garden. Each one starts with something actually built in the game and explains what you can do, how to do it, and which details are worth watching.',
        'eyebrow': 'BLOG · BUILD NOTES',
        'cardLink': 'Read the build note',
        'ogAlt': 'SUPUZZ Garden · a farm, a coral reef and fish',
    },
    'ja': {
        'title': 'ブログ · 農場づくりとサンゴ礁、漁場の建造ノート | SUPUZZ ガーデン',
        'desc': 'SUPUZZ ガーデンのブログ。農場のはじめ方、サンゴの海底世界のつくり方、漁場での魚釣り、農場経営の工夫を紹介します。無料のブラウザ農場ゲーム、読みながら遊べます。',
        'keywords': 'SUPUZZ ガーデン,ブログ,農場ゲーム,サンゴ礁,漁場,魚釣り,ブラウザゲーム',
        'h1': 'ブログ',
        'intro': 'SUPUZZ ガーデンの建造ノートと遊び方の記事を集めました。どんなことができるのか、どう作るのか、どこに気をつけるのかを、実際の景色づくりから書いています。',
        'eyebrow': 'BLOG · 建造ノート',
        'cardLink': 'この建造ノートを読む',
        'ogAlt': 'SUPUZZ ガーデン · 農場とサンゴ礁と魚の群れ',
    },
}

# 文章列表：slug / 路径 / 日期 / 封面 / 各语文案。顺序即栏目页卡片顺序。
ARTICLES = [
    {
        'slug': 'dinosaur-hatching',
        'date': '2026-12-21',
        'image': '/assets/dinosaur-hatching-cover.webp',
        'video': {'id': 'A_jRBvLEaxM', 'title': 'Build your own miniature farm world in SUPUZZ Garden!'},
        'paths': {'zh': 'zh-CN/blog-dinosaur-hatching.html', 'en': 'blog-dinosaur-hatching.html', 'ja': 'ja/blog-dinosaur-hatching.html'},
        'copy': {
            'zh': {
                'title': '恐龙蛋怎么孵化？孵化器、科学家与照料全攻略 | SUPUZZ 田园',
                'desc': '恐龙蛋放进孵化器才会孵化。这篇讲清 SUPUZZ 田园 2.00 恐龙研究院的完整孵化流程：建研究院与孵化器、雇科学家搬蛋、清洁保温保湿照料、3 分钟破壳与 60 G 奖励、蛋壳回收，以及 8 种恐龙蛋价格。免费网页农场游戏。',
                'keywords': '恐龙蛋怎么孵化,恐龙孵化器,恐龙研究院,养恐龙的农场游戏,恐龙蛋价格,破壳,科学家搬蛋,蛋壳回收,网页种田游戏,SUPUZZ 田园',
                'section': '玩法攻略',
                'h1': '恐龙蛋怎么孵化：从研究院到破壳的完整流程',
                'eyebrow': 'SUPUZZ GARDEN · 博客 / 玩法攻略',
                'intro': '2.00 更新后，恐龙蛋不再是买来就立刻站在农场里的宠物——它要经历一套真正的孵化流程。你得先建好恐龙研究院和孵化器，雇科学家把蛋搬进去，孵化器会自动完成清洁、保温、保湿，约 3 分钟后幼龙破壳、再长成成体。这篇按实际操作步骤讲清每一步的造价、时长和奖励，顺便给出 8 种恐龙蛋的价格，让你一次看懂恐龙蛋到底怎么孵。',
                'cardTitle': '恐龙蛋怎么孵化：从研究院到破壳的完整流程',
                'cardDesc': '蛋要进孵化器才会孵：建研究院、雇科学家、自动照料、3 分钟破壳、60 G 奖励与蛋壳回收，附 8 种蛋价。',
                'toc': '这篇聊什么',
                'imgAlt': 'SUPUZZ 田园实机截图，恐龙研究院与孵化器旁，科学家正在搬运恐龙蛋，地上摆着一排彩色恐龙蛋',
                'imgCaption': '2.00 更新实机画面：左边是孵化器，右边是恐龙研究院，科学家正把蛋搬进孵化器。',
                'tldrTitle': '要点速览',
                'tldr': [
                    '恐龙蛋放在地上不会孵化，必须先建恐龙研究院和孵化器（两者同为第 3 阶段解锁），再由科学家把蛋搬进孵化器。',
                    '最多雇 4 名科学家，招聘价依次 200、250、300、350 G；只有科学家能搬蛋，普通伙伴碰不得。孵化器初始 3 个孵化位，600 G 升级到 6 个。',
                    '清洁、保温、保湿由孵化器自动完成，照料到位约 3 分钟（180 秒）破壳，每枚蛋奖励 60 G 并计入累计经济。',
                    '破壳会留下带锯齿破口和物种斑点的蛋壳，破口造型每次都不同，清洁回收再得 10 G。',
                    '幼龙以约 35% 的体型破壳，再过约 3 分钟长成成体，之后就和「恐龙时代」里的 8 种恐龙一样在农场散步。',
                ],
                'faqTitle': '常见问题',
                'faq': [
                    ('为什么我的恐龙蛋放在地上不孵化？', '因为蛋必须进入孵化器才会累计孵化进度。放到地上的蛋进度会一直停在 0，无论等多久都不会破壳。雇一名科学家，他会自动把蛋搬进孵化器的空位；孵化器建好后才会开始计时。'),
                    ('恐龙蛋要多久才能孵出来？', '在孵化器里照料到位约 3 分钟（180 秒）破壳；破壳后的幼龙还要再过约 3 分钟才长成成体。这是 2.00 更新延长后的时长，比早期版本久。'),
                    ('最多能雇几名科学家，多少钱？', '最多 4 名，招聘价依次是 200、250、300、350 G。科学家不占普通伙伴的床位，而且只负责搬运恐龙蛋，普通伙伴不会去碰蛋。'),
                    ('孵化器能放几枚蛋？', '初始 3 个孵化位，花 600 G 可升级到 6 个。孵化器和恐龙研究院是同一阶段（第 3 阶段）解锁的，建议一起建。'),
                    ('清洁、保温、保湿要我自己做吗？', '不用。蛋一旦进入孵化器，清洁、保温、保湿三项照料由孵化器自动完成，你不需要手动给每枚蛋安排照料。'),
                    ('孵出恐龙有什么奖励？蛋壳怎么办？', '每孵出一枚蛋奖励 60 G，并计入累计经济（影响农场评级）。破壳后留下的蛋壳带锯齿破口和物种斑点，造型每次都不同，清洁回收还能再得 10 G。'),
                    ('恐龙蛋和直接买成年恐龙有什么区别？', '蛋价约为成年恐龙的 60%，但要多花约 6 分钟孵化加成长，还需要研究院、孵化器和科学家。适合想体验完整孵化过程、追求累计经济奖励的玩家；直接买成体则省事。'),
                ],
                'sections': [
                    ('s1', '第一步：先建研究院和孵化器', [
                        '恐龙孵化是一整套设施链，不是买一枚蛋就能开始。2.00 更新加入了「恐龙研究院」和「恐龙孵化器」两栋建筑，两者都在第 3 阶段解锁，建议同时建造——只建一个，蛋照样孵不了。',
                        '流程是这样的：在建造面板里放下恐龙研究院和孵化器，研究院用来容纳科学家，孵化器用来放蛋。孵化器初始有 3 个孵化位，如果想同时孵更多蛋，花 600 G 可以升级到 6 个。先确认这两栋建筑都建好，再去买蛋，否则蛋只会躺在地上。',
                    ]),
                    ('s2', '第二步：雇科学家，只有他们能搬蛋', [
                        '恐龙蛋不能瞬间放置，必须由工人搬到位，而能搬蛋的只有科学家。在恐龙研究院里招聘，最多 4 名，价格依次是 200、250、300、350 G。科学家不占普通伙伴的床位，工作也很专一：只搬运恐龙蛋，普通伙伴不会去碰蛋。',
                        '雇好科学家后，把恐龙蛋放在农场的地面上，科学家会双手捧起蛋，送进孵化器的空位。没有空位时他会先在研究院里等着，不会把蛋乱放。孵化完成后，他会把幼龙搬回原来的位置或附近的空地，放下后先退开几步，蛋才破壳——这是为了不让他挡在破壳现场。空闲时科学家会自己走回研究院休息，有蛋要搬再出来。',
                    ]),
                    ('s3', '第三步：孵化器自动照料，约 3 分钟破壳', [
                        '蛋必须进入孵化器才会孵化——这是 2.00 更新最关键的一条规则。放在地上的蛋，孵化进度始终为 0，等多久都不会有变化；只有进了孵化器才算开始。',
                        '照料分三项：清洁、保温、保湿。好消息是这三项都由孵化器自动完成，你不用手动给每枚蛋安排照料。照料到位后，孵化进度约 180 秒（3 分钟）走满，幼龙破壳。这个时长是 2.00 更新特意延长的，比早期版本久，为的是让搬运和照料的过程看得见。',
                    ]),
                    ('s4', '第四步：幼龙成长与 60 G 奖励', [
                        '每枚蛋破壳都会奖励 60 G，而且这笔收入会计入累计经济——不只是当天进账，还会推动农场评级阶段前进。想冲累计经营的玩家，孵蛋是一条稳定的收入来源。',
                        '刚破壳的幼龙只有约 35% 的体型，看得出是「幼年」状态。再过约 3 分钟，它会长成完全体，体型、步速和行为就和「恐龙时代」更新里的成年恐龙一致：会自己找路散步、绕开树和建筑，腕龙会去树边觅食，翼龙会飞出地图再绕回来。',
                    ]),
                    ('s5', '第五步：蛋壳别扔，回收再得 10 G', [
                        '破壳后地上会留下蛋壳，这是 2.00 更新特意做出来的细节。蛋壳有锯齿状的破口，壳面带对应物种的斑点，霸王龙蛋和甲龙蛋的斑点配色不一样。更细的是，破口的造型、壳高和碎片每次都不同，两枚蛋孵出来也不会留下一样的壳。',
                        '蛋壳不算占地，不会挡你摆放新建筑。清洁回收它还能再拿 10 G——孵一枚蛋的「蛋 + 壳」两段收益合起来是 70 G。留着当装饰也行，农场里散落几枚带斑点的蛋壳，反而更像真正养过恐龙的地方。',
                    ]),
                    ('s6', '8 种恐龙蛋价格一览', [
                        '恐龙蛋的价格约为成年恐龙的 60%，但孵化要花时间、还要有设施链，所以便宜的那部分是和时间成本交换。以成年恐龙价格为参照：迅猛龙蛋 120 G（成体 200 G）、副栉龙蛋 140 G（240 G）、翼龙蛋 160 G（260 G）、三角龙蛋 170 G（290 G）。',
                        '中高价一档：剑龙蛋 190 G（320 G）、甲龙蛋 210 G（350 G）、霸王龙蛋 250 G（420 G）、腕龙蛋 310 G（510 G）。都是开局 PET 分类里的蛋，但要先有研究院和孵化器才能孵。预算有限就从迅猛龙蛋开始，跑通一次完整流程，再考虑霸王龙和腕龙这种高价蛋。',
                    ]),
                ],
                'relatedTitle': '继续读',
                'related': [('/blog-dinosaur-age.html', '恐龙时代：8 种恐龙伙伴怎么养'), ('/guide.html', '田园图鉴'), ('/blog.html', '返回博客')],
                'galleryTitle': '实机画面', 'gallery': [{'src': '/assets/dinosaur-hatching-care.webp', 'alt': 'SUPUZZ 田园实机截图，两名科学家在孵化器旁，其中一人双手捧着恐龙蛋，旁边摆着一排等待搬运的蛋', 'caption': '科学家双手捧蛋送进孵化器，地上还排着等待搬运的恐龙蛋。'}], 'start': '先建好恐龙研究院和孵化器，再雇一名科学家放回第一枚蛋。',
                'play': '打开网页版', 'back': '返回博客',
            },
            'en': {
                'title': 'How to Hatch Dinosaur Eggs: Incubator, Scientists & Care | SUPUZZ Garden',
                'desc': 'How to hatch dinosaur eggs in SUPUZZ Garden: build the Dinosaur Research Institute and incubator, hire scientists to carry eggs, and let automatic cleaning, warming and moisturizing do the rest. Eggs hatch in about 3 minutes for a 60 G reward, with recyclable eggshells and 8 egg prices explained.',
                'keywords': 'how to hatch dinosaur eggs,dinosaur incubator,dinosaur research institute,dinosaur egg care,hatch dinosaur eggs game,scientists carry eggs,dinosaur eggshell,egg prices,farm game dinosaur,SUPUZZ Garden',
                'section': 'Gameplay guide',
                'h1': 'How to hatch dinosaur eggs: from the research institute to the shell',
                'eyebrow': 'SUPUZZ GARDEN · Blog / Gameplay guide',
                'intro': 'Since update 2.00, a dinosaur egg is no longer a pet that appears the moment you buy it — it goes through a real hatching process. You build a Dinosaur Research Institute and incubator, hire scientists to carry the egg in, and let the incubator handle cleaning, warming and moisturizing before a hatchling breaks out and grows up. This guide walks through every step with the actual costs, timings and rewards, plus all eight egg prices, so you can see exactly how dinosaur hatching works.',
                'cardTitle': 'How to hatch dinosaur eggs: from the research institute to the shell',
                'cardDesc': 'Eggs only hatch inside an incubator: build the institute, hire scientists, auto-care for 3 minutes, collect a 60 G reward and recycle the shell — with all 8 egg prices.',
                'toc': 'In this article',
                'imgAlt': 'In-game screenshot of SUPUZZ Garden showing the Dinosaur Research Institute and incubator, a scientist carrying an egg, and a row of coloured dinosaur eggs',
                'imgCaption': 'Update 2.00 in-game view: the incubator on the left, the Dinosaur Research Institute on the right, and a scientist carrying an egg inside.',
                'tldrTitle': 'Key takeaways',
                'tldr': [
                    'A dinosaur egg will not hatch on the ground. Build the Dinosaur Research Institute and incubator first (both unlock at stage 3), then have a scientist carry the egg inside.',
                    'Hire up to 4 scientists for 200, 250, 300 and 350 G. Only scientists can move eggs; regular helpers never touch them. The incubator starts with 3 slots and upgrades to 6 for 600 G.',
                    'Cleaning, warming and moisturizing are handled automatically by the incubator. A well-cared egg hatches in about 3 minutes (180 seconds) and pays a 60 G reward that counts toward cumulative income.',
                    'Hatching leaves an eggshell with a jagged rim and species markings; the break shape changes every time, and cleaning it up earns another 10 G.',
                    'Hatchlings start at about 35% size and reach full size in roughly 3 more minutes, then behave like the eight dinosaurs from the Age of Dinosaurs update.',
                ],
                'faqTitle': 'Frequently asked questions',
                'faq': [
                    ('Why is my dinosaur egg not hatching on the ground?', 'Because an egg only builds incubation progress inside a Dinosaur Incubator. An egg left on the ground stays at 0 progress no matter how long you wait. Hire a scientist — they will pick it up with both hands and carry it to a free incubator slot, where the timer starts.'),
                    ('How long does a dinosaur egg take to hatch?', 'About 3 minutes (180 seconds) of incubation once it is inside the incubator and cared for. The hatchling then needs roughly another 3 minutes to grow into a full-sized dinosaur. This is the longer timing introduced in update 2.00.'),
                    ('How many scientists can I hire and how much do they cost?', 'Up to 4 scientists, costing 200, 250, 300 and 350 G in that order. Scientists do not use regular helper beds and only handle dinosaur eggs — ordinary helpers will not touch them.'),
                    ('How many eggs can the incubator hold?', 'Three slots by default, upgradable to six for 600 G. The incubator unlocks at the same stage as the Dinosaur Research Institute (stage 3), so build the two together.'),
                    ('Do I need to clean, warm and moisturize the eggs myself?', 'No. Once an egg is inside the incubator, all three care tasks — cleaning, warming and moisturizing — are performed automatically, so you do not assign helpers to individual eggs.'),
                    ('What reward do I get for hatching, and what do I do with the eggshell?', 'Each hatch awards 60 G and counts toward cumulative income, which pushes farm progression. The leftover eggshell has a jagged rim and species markings that vary every time; clean it up for another 10 G.'),
                    ('Is an egg cheaper than buying an adult dinosaur?', 'Yes — an egg costs about 60% of the adult price, but it adds roughly six minutes of hatching and growing plus the facility chain. Eggs suit players who want the full hatching experience and the cumulative-income reward; buying the adult is the quicker route.'),
                ],
                'sections': [
                    ('s1', 'Step 1: build the institute and incubator first', [
                        'Dinosaur hatching is a chain of facilities, not a single purchase. Update 2.00 added two buildings: the Dinosaur Research Institute and the Dinosaur Incubator. Both unlock at stage 3, and you should build them together — with only one of the two, an egg still will not hatch.',
                        'The flow is simple: place the research institute and the incubator in the build panel. The institute houses your scientists; the incubator holds the eggs. The incubator starts with three slots, and spending 600 G upgrades it to six if you want to hatch more eggs at once. Get both buildings up before you buy an egg, otherwise it will just sit on the ground.',
                    ]),
                    ('s2', 'Step 2: hire scientists — only they can move eggs', [
                        'A dinosaur egg cannot be placed instantly; a worker has to carry it into position, and only scientists can do this. Recruit them at the Dinosaur Research Institute, up to four in total, for 200, 250, 300 and 350 G. Scientists do not take a regular helper bed and have one dedicated job: moving dinosaur eggs. Ordinary helpers never touch them.',
                        'Once you have a scientist, drop a dinosaur egg anywhere on the farm and they will carry it with both hands into a free incubator slot. If there is no free slot, they wait inside the institute rather than dumping the egg outside. After hatching, they carry the hatchling back to its original spot or nearby open ground, and step a few paces away before the shell breaks so they are not standing in the way. When idle, scientists walk back inside the institute to rest and come out again when an egg needs moving.',
                    ]),
                    ('s3', 'Step 3: automatic care and a roughly 3-minute hatch', [
                        'An egg must enter the incubator to hatch — this is the single most important rule in update 2.00. An egg on the ground keeps its incubation progress at zero, however long you wait; only an egg inside the incubator starts the timer.',
                        'Care comes in three parts: cleaning, warming and moisturizing. The good news is the incubator performs all three automatically, so you never assign care to individual eggs. With care kept up, incubation fills in about 180 seconds (3 minutes) and a hatchling breaks out. This duration was deliberately lengthened in update 2.00 so the carrying and care process is actually visible.',
                    ]),
                    ('s4', 'Step 4: growing up and the 60 G reward', [
                        'Every egg that hatches pays a 60 G reward, and that income counts toward cumulative income — it is not just a one-off payout, but progress toward the next farm stage. For players pushing cumulative earnings, hatching is a steady source of income.',
                        'A new hatchling starts at about 35% size, so it visibly reads as a juvenile. After roughly another 3 minutes it reaches full size and behaves exactly like the adult dinosaurs from the Age of Dinosaurs update: finding its own way around, steering past trees and buildings, with Brachiosaurus grazing at trees and Pteranodon flying out past the map before circling back.',
                    ]),
                    ('s5', 'Step 5: do not throw away the eggshell', [
                        'Breaking the shell leaves an eggshell on the ground, a detail added on purpose in update 2.00. It has a jagged broken rim and a species marking on the surface — T. rex and Ankylosaurus eggs use different spot colours. Better still, the break shape, shell height and fragments vary every time, so no two eggs leave the same shell.',
                        'Eggshells do not occupy space and will not block new placement. Cleaning one up earns another 10 G, so the egg-plus-shell chain returns 70 G per hatch. Leaving them as decoration works too: a few spotted shells scattered around make the farm look like a place where dinosaurs really were raised.',
                    ]),
                    ('s6', 'All eight dinosaur egg prices', [
                        'Eggs cost about 60% of the adult dinosaur price, but they take time and a full facility chain, so the saving is traded against time. Against the adult prices: Velociraptor egg 120 G (adult 200 G), Parasaurolophus egg 140 G (240 G), Pteranodon egg 160 G (260 G), Triceratops egg 170 G (290 G).',
                        'The higher tier: Stegosaurus egg 190 G (320 G), Ankylosaurus egg 210 G (350 G), T. rex egg 250 G (420 G) and Brachiosaurus egg 310 G (510 G). All eight are eggs in the starting Pets category, but you need the institute and incubator before you can hatch them. On a budget, start with a Velociraptor egg to run through the whole chain once, then work up to T. rex and Brachiosaurus.',
                    ]),
                ],
                'relatedTitle': 'Keep reading',
                'related': [('/blog-dinosaur-age.html', 'The Age of Dinosaurs: raising 8 prehistoric companions'), ('/guide.html', 'Field guide'), ('/blog.html', 'Back to the blog')],
                'galleryTitle': 'In-game screenshots', 'gallery': [{'src': '/assets/dinosaur-hatching-care.webp', 'alt': 'In-game screenshot of SUPUZZ Garden with two scientists beside the incubator, one carrying a dinosaur egg in both hands, with a row of eggs nearby', 'caption': 'A scientist carries an egg with both hands into the incubator, with more eggs waiting on the ground.'}], 'start': 'Build the Dinosaur Research Institute and incubator, hire a scientist, and set down your first egg.',
                'play': 'Play in browser', 'back': 'Back to the blog',
            },
            'ja': {
                'title': '恐竜の卵の孵化方法：孵化器・科学者・ケアの完全ガイド | SUPUZZ ガーデン',
                'desc': 'SUPUZZ ガーデンで恐竜の卵を孵化させる方法。恐竜研究所と孵化器を建て、科学者に卵を運ばせ、清掃・保温・保湿は自動で完了。約3分で孵化して60G報酬、卵の殻はリサイクル可能。8種の卵価格も解説する無料ブラウザ農場ゲーム。',
                'keywords': '恐竜の卵 孵化方法,恐竜孵化器,恐竜研究所,恐竜の卵 価格,科学者 卵 運搬,卵の殻 リサイクル,恐竜を育てるゲーム,ブラウザ農場ゲーム,SUPUZZ ガーデン',
                'section': 'ゲーム攻略',
                'h1': '恐竜の卵の孵化方法：研究所から孵化まで完全ガイド',
                'eyebrow': 'SUPUZZ GARDEN · ブログ / ゲーム攻略',
                'intro': '2.00 アップデート以降、恐竜の卵は買った瞬間にペットになるのではなく、実際の孵化プロセスを経るようになりました。恐竜研究所と孵化器を建て、科学者に卵を運ばせ、孵化器が清掃・保温・保湿を自動で行い、約3分で赤ちゃん恐竜が産まれて成長します。この記事では各手順の費用・時間・報酬を実機に沿って解説し、8種すべての卵価格も紹介します。恐竜の卵の孵化方法が一度で分かる内容です。',
                'cardTitle': '恐竜の卵の孵化方法：研究所から孵化まで完全ガイド',
                'cardDesc': '卵は孵化器の中でしか孵化しません。研究所、科学者の運搬、自動ケア、約3分の孵化、60G報酬と卵の殻のリサイクル、8種の卵価格つき。',
                'toc': 'この記事の内容',
                'imgAlt': 'SUPUZZ ガーデンの実機画像。恐竜研究所と孵化器のそばで科学者が卵を運び、地面には色とりどりの恐竜の卵が並んでいる',
                'imgCaption': '2.00 の実機画面。左が孵化器、右が恐竜研究所で、科学者が卵を中へ運んでいます。',
                'tldrTitle': 'この記事のポイント',
                'tldr': [
                    '恐竜の卵は地面に置いただけでは孵化しません。まず恐竜研究所と孵化器（どちらも第3ステージで解放）を建て、科学者に卵を中へ運ばせます。',
                    '科学者は最大4人、採用費は順に200、250、300、350G。卵を運べるのは科学者だけで、通常の仲間は触れません。孵化器は最初3スロット、600Gで6スロットに拡張できます。',
                    '清掃・保温・保湿は孵化器が自動で行い、ケアが行き届いた卵は約3分（180秒）で孵化し、60Gの報酬が累計経済に加算されます。',
                    '孵化後はギザギザの割れ口と種ごとの模様がある卵の殻が残り、割れ方は毎回違います。掃除してリサイクルするとさらに10G獲得できます。',
                    '赤ちゃん恐竜は約35%の大きさで産まれ、さらに約3分で成体に。以降は「恐竜時代」の8種と同じように農場を歩き回ります。',
                ],
                'faqTitle': 'よくある質問',
                'faq': [
                    ('なぜ恐竜の卵を地面に置いても孵化しないの？', '卵は孵化器の中でしか孵化進度が進まないからです。地面に置いた卵はいくら待っても進度が0のままです。科学者を雇えば、両手で卵を持ち上げて孵化器の空きスロットへ運び、そこで初めてタイマーが始まります。'),
                    ('恐竜の卵はどのくらいで孵りますか？', '孵化器の中に入りケアが行き届いていれば約3分（180秒）で孵化します。産まれた赤ちゃん恐竜が成体になるまでさらに約3分かかります。これは2.00で延長された時間です。'),
                    ('科学者は何人まで雇えますか？費用は？', '最大4人で、採用費は順に200、250、300、350Gです。科学者は通常の仲間のベッドを使わず、恐竜の卵の運搬だけを担当します。通常の仲間は卵に触れません。'),
                    ('孵化器には何個まで卵を入れられますか？', '最初は3スロットで、600Gかけて6スロットに拡張できます。孵化器は恐竜研究所と同じ第3ステージで解放されるので、2つ一緒に建てるのがおすすめです。'),
                    ('清掃・保温・保湿は自分でする必要がありますか？', 'いいえ。卵が孵化器に入ると、清掃・保温・保湿の3つのケアはすべて自動で行われます。卵ごとに仲間を割り当てる必要はありません。'),
                    ('孵化の報酬は？卵の殻はどうするの？', '孵化ごとに60Gの報酬が入り、累計経済に加算されて農場のステージ進行にもつながります。残った卵の殻は割れ口と種ごとの模様が毎回変わり、掃除するとさらに10Gになります。'),
                    ('卵は成体の恐竜より安いですか？', 'はい。卵は成体価格の約60%ですが、孵化と成長に約6分かかり、施設も必要です。孵化体験と累計経済の報酬を重視するなら卵、手早く増やしたいなら成体購入が向いています。'),
                ],
                'sections': [
                    ('s1', '手順1：まず研究所と孵化器を建てる', [
                        '恐竜の孵化は一つの施設チェーンです。卵を買っただけでは始まりません。2.00で追加された「恐竜研究所」と「恐竜孵化器」はどちらも第3ステージで解放され、2つを一緒に建てるのが基本です。片方だけでは卵は孵化しません。',
                        '流れは単純です。建造パネルで恐竜研究所と孵化器を配置します。研究所は科学者を迎える場所、孵化器は卵を入れる場所です。孵化器は最初3スロットで、一度に多く孵したいなら600Gで6スロットに拡張できます。卵を買う前に2つを完成させておきましょう。さもないと卵は地面に置いたままになります。',
                    ]),
                    ('s2', '手順2：科学者を雇う。卵を運べるのは彼らだけ', [
                        '恐竜の卵は瞬時に配置できず、運んで設置する必要があります。そして運べるのは科学者だけです。恐竜研究所で採用し、最大4人まで、費用は順に200、250、300、350G。科学者は通常の仲間のベッドを使わず、仕事は恐竜の卵の運搬一筋で、通常の仲間は卵に触れません。',
                        '科学者を雇ったら、卵を農場の好きな場所に置いてください。両手で持ち上げて孵化器の空きスロットへ運びます。空きがなければ外に置かず、研究所の中で待機します。孵化後は赤ちゃん恐竜を元の場所か近くの空き地へ運び、置いた後に数歩離れてから割れます。仕事がない科学者は研究所へ戻って休み、卵が出るとまた外へ来ます。',
                    ]),
                    ('s3', '手順3：自動ケアと約3分の孵化', [
                        '卵は孵化器の中でしか孵化しません。これが2.00で最も重要なルールです。地面の卵は孵化進度が0のままで、どれだけ待っても変化しません。タイマーが始まるのは孵化器に入ってからです。',
                        'ケアは清掃・保温・保湿の3種類。良い点は、これらを孵化器がすべて自動で行うことです。卵ごとにケアを割り当てる必要はありません。ケアが保たれた卵は約180秒（3分）で進度がいっぱいになり、赤ちゃん恐竜が産まれます。この時間は運搬とケアの様子が見えるよう、2.00で意図的に延長されました。',
                    ]),
                    ('s4', '手順4：成長と60Gの報酬', [
                        '卵が孵るたびに60Gの報酬が入ります。この収入は累計経済に加算され、単発の入金だけでなく農場の次のステージ進行にもつながります。累計収益を伸ばしたいなら、孵化は安定した収入源です。',
                        '産まれたばかりの赤ちゃん恐竜は約35%の大きさで、はっきり「幼体」と分かります。さらに約3分で成体になり、歩き方や行動は「恐竜時代」の成体と同じになります。自分で道を選んで歩き、木や建物を避け、腕竜は木の葉を食べに行き、翼竜は地図の外へ飛んでから戻ってきます。',
                    ]),
                    ('s5', '手順5：卵の殻は捨てない。リサイクルでさらに10G', [
                        '割れた後には卵の殻が地面に残ります。これは2.00で意図的に作られたディテールです。殻にはギザギザの割れ口と、種ごとの模様があります。ティラノサウルスとアンキロサウルスでは斑点の色が違います。さらに割れ口の形・殻の高さ・破片は毎回変わるので、2つの卵から同じ殻は出ません。',
                        '卵の殻は場所を占有せず、新しい配置の邪魔になりません。掃除するとさらに10G。卵と殻を合わせると1回の孵化で70Gになります。飾りとして残すのも良いでしょう。斑点のある殻が点在するだけで、恐竜を育てた場所らしくなります。',
                    ]),
                    ('s6', '8種の恐竜の卵価格', [
                        '恐竜の卵は成体価格の約60%ですが、時間と施設チェーンが必要なので、安さは時間と引き換えです。成体価格と並べると：ヴェロキラプトル卵120G（成体200G）、パラサウロロフス卵140G（240G）、プテラノドン卵160G（260G）、トリケラトプス卵170G（290G）。',
                        '少し高めの一群：ステゴサウルス卵190G（320G）、アンキロサウルス卵210G（350G）、ティラノサウルス卵250G（420G）、ブラキオサウルス卵310G（510G）。8種すべて初期のペット分類の卵ですが、孵化には研究所と孵化器が必要です。予算が限られていれば、まずヴェロキラプトル卵で一連の流れを体験し、その後ティラノサウルスやブラキオサウルスへ進みましょう。',
                    ]),
                ],
                'relatedTitle': 'あわせて読む',
                'related': [('/blog-dinosaur-age.html', '恐竜時代：8種の恐竜の育て方'), ('/guide.html', 'フィールド図鑑'), ('/blog.html', 'ブログに戻る')],
                'galleryTitle': '実機画像', 'gallery': [{'src': '/assets/dinosaur-hatching-care.webp', 'alt': 'SUPUZZ ガーデンの実機画像。孵化器のそばに2人の科学者が立ち、片方が恐竜の卵を両手で運んでいる。傍らには卵が並んでいる', 'caption': '科学者が卵を両手で孵化器へ運びます。地面には運ばれるのを待つ卵が並んでいます。'}], 'start': '恐竜研究所と孵化器を建て、科学者を雇って最初の卵を置きましょう。',
                'play': 'ブラウザで遊ぶ', 'back': 'ブログに戻る',
            },
        },
    },
    {'slug': 'dinosaur-age', 'date': '2026-12-15', 'image': '/assets/dinosaur-age-cover.jpg', 'paths': {'zh': 'zh-CN/blog-dinosaur-age.html', 'en': 'blog-dinosaur-age.html', 'ja': 'ja/blog-dinosaur-age.html'}, 'copy': {'zh': {'title': '恐龙时代来了：8 种恐龙伙伴怎么养 | SUPUZZ 田园', 'desc': '恐龙时代登陆 SUPUZZ 田园：霸王龙、三角龙、腕龙、剑龙、迅猛龙、甲龙、副栉龙、翼龙共 8 种史前伙伴。本文实机拆解每种恐龙的体型、走路速度与觅食动作，讲清放置位置、自由游走与翼龙跨地图飞行。现在恐龙是装饰宠物，经济模型后续加入。免费网页农场游戏。', 'keywords': '恐龙时代,恐龙农场游戏,养恐龙,网页种田游戏,霸王龙,腕龙,翼龙,三角龙,迅猛龙,史前宠物,农场游戏攻略,SUPUZZ 田园', 'section': '玩法介绍', 'h1': '恐龙时代来了：8 种恐龙伙伴怎么养', 'eyebrow': 'SUPUZZ GARDEN · 博客 / 玩法介绍', 'intro': '宠物栏里新开了「恐龙时代」分组，八种史前伙伴一次住进农场。它们不是站在原地摆好看的模型：每一种都有自己的体型和步速，会在田埂间散步，腕龙走到树边抬头吃叶子，翼龙飞出地图再绕回来。这篇用实机画面讲清它们怎么活动、放在哪里合适，以及现在能玩到什么。', 'cardTitle': '恐龙时代来了：8 种恐龙伙伴怎么养', 'cardDesc': '八种恐龙住进农场：谁走得最慢、谁跑得最快、谁能飞出地图。附实机截图，讲清放置与游走。', 'toc': '这篇聊什么', 'imgAlt': 'SUPUZZ 田园农场实机截图，南瓜田旁有霸王龙、三角龙、腕龙与绿恐龙在散步', 'imgCaption': '实机画面：八种恐龙就在这片农场里自由活动，田埂和水边都能走。', 'tldrTitle': '要点速览', 'tldr': ['宠物栏新增「恐龙时代」分组，共 8 种：霸王龙、三角龙、腕龙、剑龙、迅猛龙、甲龙、副栉龙、翼龙，造价 130～340 G，开局就能买。', '体型与步速按物种区分：腕龙最大最慢，迅猛龙最小最快；同种之间还有随机的大小差异，不会一眼看去全是复制品。', '恐龙会自己找路散步，能走过农田，绕开树和建筑；腕龙会走到树边觅食，翼龙在已开拓地块间巡航，还会飞出边界一圈再回来。', '目前恐龙是装饰性伙伴，不产出金币；经济模型计划在后续版本加入，先把牧场的位置留好。'], 'faqTitle': '常见问题', 'faq': [('恐龙现在能产金币吗？', '暂时不能。当前版本恐龙是装饰性伙伴，主要用来让农场更有生气；经济模型会在后续版本加入，届时本页会更新为完整攻略。'), ('八种恐龙分别要多少钱？', '迅猛龙 130 G、副栉龙 160 G、翼龙 170 G、三角龙 190 G、剑龙 210 G、甲龙 230 G、霸王龙 280 G、腕龙 340 G，都属于开局可解锁的宠物。'), ('恐龙会踩坏庄稼吗？', '不会。恐龙散步时可以走过农田，但不会收获或破坏作物；它们会绕开农舍、栅篱和树木。'), ('为什么我的恐龙看起来卡住不动？', '大型恐龙转向很慢，比如腕龙每秒只转一点点，看起来像停着，其实是在慢慢调整方向。给它几秒就会继续走；如果贴在树边，通常是它在觅食。'), ('翼龙要放在哪里？', '翼龙在空中飞，已开拓土地的任意位置都能放——田里、水面、屋顶上方都行。放下后它会在地块之间巡航，还会飞出开拓边界再折返。'), ('恐龙之间会互相碰撞吗？', '不会。恐龙之间不检查碰撞，所以不会挤在一起发抖；它们仍会避开树、建筑等地形障碍。')], 'sections': [('s1', '八种恐龙，一次住进农场', ['更新后在建造面板的宠物栏里找到「恐龙时代」分组，八种史前伙伴按价格和体型排开：迅猛龙 130 G、副栉龙 160 G、翼龙 170 G、三角龙 190 G、剑龙 210 G、甲龙 230 G、霸王龙 280 G、腕龙 340 G。都是开局可解锁的宠物，不用先攒等级。', '造型各有识别点：霸王龙是侏罗纪的霸主，迈着沉重步子巡视；三角龙头戴三只角和宽大颈盾；腕龙伸长脖子就能吃到树冠；剑龙背着两排骨板、尾尖带四根长刺；迅猛龙后肢藏着镰刀爪；甲龙披着骨甲、尾巴末端是骨锤；副栉龙头顶伸出一根向后弯的长管状头冠；翼龙张开双翼在农场上空盘旋。']), ('s2', '体型与步速：一眼就能分出谁是谁', ['恐龙的动作和位移是配对的：腕龙体型最大、转身最慢，走起来沉稳；霸王龙步子重、巡视范围大；迅猛龙个头最小，却是跑得最快的一只，轻轻一晃就穿过田埂。甲龙、剑龙低矮笨重，副栉龙不紧不慢。', '同种恐龙也不会长得一模一样。每只的体型按存档种子取一个固定倍率，有的偏大有的偏小，但同一只每次读档都保持原来的大小——既不会满场复制品，也不会读一次档换一个样。']), ('s3', '会自己找路的散步伙伴', ['恐龙放下后不是雕塑。它们会按自己的习性在农场里自由走动，沿弧线转弯，遇到树、建筑和栅篱会提前绕开，也能直接走过农田而不破坏庄稼。大型恐龙转身慢是正常的：腕龙每秒只转很小的角度，看着像定住，其实是在慢慢掉头。', '腕龙还会走到附近的树边抬头觅食，这是它独有的动作。其他恐龙按各自的步速巡视自己的地盘，彼此不再因为碰撞挤成一团发抖——想拍一张安静的牧场合影，比过去容易多了。']), ('s4', '翼龙：飞出地图再绕回来', ['翼龙是八种里唯一在空中活动的。建造时只要落在已开拓土地上，田里、水面、建筑上方都能放，不受地面占位限制。', '它会在你拥有的地块之间巡航，还会往开拓边界外再飞一圈才折返——所以镜头拉远时，能看到它从地图边缘飞出去，过一会儿又从另一侧回来。想去看看别的地块长什么样，跟着翼龙的飞行方向就行。']), ('s5', '现在能玩到什么，之后会加什么', ['说清楚边界：目前恐龙是装饰性伙伴，不参与金币结算。它们的价值在于让农场动起来——有大型恐龙慢慢走过田埂，有迅猛龙窜过菜地，有翼龙从天边绕回来。', '经济模型计划在后续版本加入。现在可以先按牧场的思路留出空间：把恐龙放在田边、水边和树旁，等产出系统上线时，布局不用推倒重来。本页会在更新后同步补上收益规则。']), ('s6', '布置上的几个小建议', ['大型恐龙给足转身空间，别塞在农舍和栅篱的夹角里；腕龙靠近树木，它觅食时会自己走过去。迅猛龙放在开阔处，跑起来的样子最好看。', '搭配同版本新增的可弯栅篱围出一片史前牧场：在装饰分类里按住拖动就能连续铺设，相邻的栅篱自动接成直线、拐角、三通和十字，拐角只占一格。翼龙则随意放在地块中间，让它承担「巡逻天际线」的角色。'])], 'relatedTitle': '继续读', 'related': [('/guide.html', '田园图鉴'), ('/blog.html', '返回博客'), ('/', '回到首页')], 'start': '打开宠物栏的「恐龙时代」，先领一只迅猛龙看看它跑起来。', 'play': '打开网页版', 'back': '返回博客', 'galleryTitle': '实机画面', 'gallery': [{'src': '/assets/dinosaur-age-herd.jpg', 'alt': 'SUPUZZ 田园实机截图，绿色恐龙群在水边与树旁散步', 'caption': '水边和树旁是恐龙最爱走的两条路线，同种恐龙会自然地走成一串。'}, {'src': '/assets/dinosaur-age-fence.jpg', 'alt': 'SUPUZZ 田园实机截图，农田旁的可弯栅篱与恐龙群', 'caption': '同版本新增的可弯栅篱，沿田边拖出一段史前牧场。'}]}, 'en': {'title': 'The Age of Dinosaurs: How to Raise 8 Prehistoric Companions | SUPUZZ Garden', 'desc': 'The Age of Dinosaurs is live in SUPUZZ Garden: T. rex, Triceratops, Brachiosaurus, Stegosaurus, Velociraptor, Ankylosaurus, Parasaurolophus and Pteranodon. This guide covers each dinosaur’s size, walking speed and grazing behaviour, where to place them, free roaming and how pteranodons fly beyond the map. Dinosaurs are decorative pets for now; an economy model is planned. Free browser farming game.', 'keywords': 'dinosaur farming game,raise dinosaurs,free browser farming,age of dinosaurs,T rex,brachiosaurus,pteranodon,triceratops,velociraptor,prehistoric pets,farming game guide,SUPUZZ Garden', 'section': 'Gameplay', 'h1': 'The Age of Dinosaurs: how to raise 8 prehistoric companions', 'eyebrow': 'SUPUZZ GARDEN · Blog / Gameplay', 'intro': 'A new Dinosaurs group has opened in the pet palette, and eight prehistoric companions have moved into the farm at once. They are not static models: each has its own size and walking speed, they stroll between the field rows, Brachiosaurus walks to a tree to graze, and Pteranodon flies out past the map before circling back. This guide uses real in-game screenshots to show how they move, where to place them, and what you can do with them today.', 'cardTitle': 'The Age of Dinosaurs: how to raise 8 prehistoric companions', 'cardDesc': 'Eight dinosaurs move into the farm: which walks slowest, which runs fastest, which flies off the map. In-game screenshots and placement tips included.', 'toc': 'In this article', 'imgAlt': 'In-game screenshot of SUPUZZ Garden with T. rex, Triceratops, Brachiosaurus and green dinosaurs strolling beside a pumpkin field', 'imgCaption': 'In-game view: all eight dinosaurs roam this farm freely, across field paths and along the water.', 'tldrTitle': 'Key takeaways', 'tldr': ['A new Dinosaurs group adds eight pets: T. rex, Triceratops, Brachiosaurus, Stegosaurus, Velociraptor, Ankylosaurus, Parasaurolophus and Pteranodon, costing 130–340 G and available from the start.', 'Size and speed are matched to the species: Brachiosaurus is the largest and slowest, Velociraptor the smallest and fastest. Individuals also vary in size, so a herd never looks cloned.', 'Dinosaurs find their own way around, walk across fields, avoid trees and buildings, and turn in gentle arcs. Brachiosaurus grazes at trees; Pteranodon cruises between owned plots and flies one ring beyond the border before returning.', 'Dinosaurs are decorative companions right now and earn no coins. An economy model is planned for a later update — leave room in your farm for one.'], 'faqTitle': 'Frequently asked questions', 'faq': [('Do dinosaurs earn coins yet?', 'Not yet. In the current version dinosaurs are decorative companions that make the farm feel alive. An economy model is planned for a later update, and this page will be updated into a full guide when it arrives.'), ('How much do the eight dinosaurs cost?', 'Velociraptor 130 G, Parasaurolophus 160 G, Pteranodon 170 G, Triceratops 190 G, Stegosaurus 210 G, Ankylosaurus 230 G, T. rex 280 G and Brachiosaurus 340 G. All are unlocked from the start.'), ('Do dinosaurs damage crops?', 'No. They can walk across fields without harvesting or destroying crops, and they steer around farmhouses, fences and trees.'), ('Why does my dinosaur look stuck?', 'Large dinosaurs turn very slowly — Brachiosaurus rotates only a little each second, so it can look stopped while it is slowly changing direction. Give it a few seconds. If it is beside a tree, it is probably grazing.'), ('Where should I place a Pteranodon?', 'Pteranodons fly, so any spot on owned land works — fields, water or above a building. Once placed they cruise between your plots and fly out past the opened boundary before turning back.'), ('Do dinosaurs collide with each other?', 'No. Dinosaurs do not check collisions against one another, so a group never jitters when crowded. They still avoid terrain obstacles such as trees and buildings.')], 'sections': [('s1', 'Eight dinosaurs move in at once', ['Open the new Dinosaurs group in the pet section of the build panel. It lines up eight prehistoric companions by price and size: Velociraptor 130 G, Parasaurolophus 160 G, Pteranodon 170 G, Triceratops 190 G, Stegosaurus 210 G, Ankylosaurus 230 G, T. rex 280 G and Brachiosaurus 340 G. All are available from the first day, with no level gate.', 'Each has a clear silhouette. T. rex patrols with heavy steps; Triceratops carries three horns and a wide frill; Brachiosaurus stretches its neck to the treetops; Stegosaurus wears two rows of plates and four tail spikes; Velociraptor hides sickle claws on its hind feet; Ankylosaurus is armoured with a bone club at the tail; Parasaurolophus sports a long backward-curving crest; Pteranodon glides above the farm on spread wings.']), ('s2', 'Size and pace: easy to tell apart', ['Motion is matched to body size. Brachiosaurus is the largest and slowest, moving with weight; T. rex takes heavy, deliberate steps over a wide patrol area; Velociraptor is the smallest and by far the quickest, darting across a field path in a blink. Ankylosaurus and Stegosaurus are low and bulky, while Parasaurolophus keeps an unhurried pace.', 'Same-species dinosaurs are not identical either. Each individual gets a fixed scale factor from the save seed, so some are a little larger and some smaller — but the same individual keeps its size on every reload. You get a varied herd without a size that flickers between sessions.']), ('s3', 'Companions that find their own way', ['Once placed, dinosaurs are not statues. They stroll around the farm according to their own habits, turn in gentle arcs, steer around trees, buildings and fences in advance, and can walk straight across fields without damaging crops. Slow turns on big dinosaurs are normal: Brachiosaurus rotates only a tiny angle per second and can look stationary while it is gradually changing heading.', 'Brachiosaurus also walks to a nearby tree and raises its head to graze — a behaviour unique to it. The rest patrol their own patch at their own pace, and they no longer crowd into a jittering pile trying to avoid each other, which makes a quiet herd photo much easier to get.']), ('s4', 'Pteranodon: fly out, then circle back', ['Pteranodon is the only one of the eight that lives in the air. When building, any spot on owned land works — a field, the water, or above a building — because it ignores ground occupancy.', 'It cruises between the plots you own, then flies one extra ring beyond the opened border before turning back. Zoom out and you can watch it leave the map edge and return from the other side a while later. To get a sense of a neighbouring plot, just follow the direction the pteranodon flies.']), ('s5', 'What is here now, and what comes next', ['To be clear: dinosaurs are decorative companions today and do not take part in coin settlement. Their value is motion — a big dinosaur crossing the field paths, a velociraptor darting through the vegetables, a pteranodon circling in from the horizon.', 'An economy model is planned for a later update. In the meantime, lay out your farm like a ranch: put dinosaurs near fields, water and trees so that when production arrives you will not have to rebuild. This page will be updated with the earnings rules when it ships.']), ('s6', 'A few layout tips', ['Give large dinosaurs room to turn instead of tucking them into a corner between a farmhouse and a fence; put Brachiosaurus near trees so it can walk over to graze. Place Velociraptor in the open — that is where its running reads best.', 'Use the new bendable fence from the same update to mark out a prehistoric paddock: pick it in Decor and drag to lay a continuous run. Neighbouring sections join into straight lines, corners, T-junctions and crossings, with a corner taking a single square. Put Pteranodon anywhere in the middle of your plots and let it patrol the skyline.'])], 'relatedTitle': 'Keep reading', 'related': [('/guide.html', 'Field guide'), ('/blog.html', 'Back to the blog'), ('/', 'Back to home')], 'start': 'Open the Dinosaurs group in the pet palette and adopt a Velociraptor to watch it run.', 'play': 'Play in browser', 'back': 'Back to blog', 'galleryTitle': 'In-game screenshots', 'gallery': [{'src': '/assets/dinosaur-age-herd.jpg', 'alt': 'In-game screenshot of green dinosaurs walking beside water and trees in SUPUZZ Garden', 'caption': 'Water edges and tree lines are the two routes dinosaurs favour; same-species individuals naturally walk in a line.'}, {'src': '/assets/dinosaur-age-fence.jpg', 'alt': 'In-game screenshot of bendable fences beside a field with a dinosaur herd in SUPUZZ Garden', 'caption': 'The bendable fence added in the same update lays out a prehistoric paddock along the field edge.'}]}, 'ja': {'title': '恐竜時代がやってきた：8 種の恐竜の育て方 | SUPUZZ ガーデン', 'desc': 'SUPUZZ ガーデンに「恐竜時代」が登場。ティラノサウルス、トリケラトプス、ブラキオサウルス、ステゴサウルス、ヴェロキラプトル、アンキロサウルス、パラサウロロフス、プテラノドンの 8 種を実機画像で紹介。体型や歩く速さ、採食、配置場所、自由な散歩、翼竜のマップ外飛行まで解説。現在は装飾ペットで、経済モデルは今後追加予定。無料ブラウザ農場ゲーム。', 'keywords': '恐竜時代,恐竜 農場ゲーム,恐竜を育てる,ブラウザ農場ゲーム,ティラノサウルス,ブラキオサウルス,プテラノドン,トリケラトプス,ヴェロキラプトル,古代ペット,農場ゲーム攻略,SUPUZZ ガーデン', 'section': '遊び方', 'h1': '恐竜時代がやってきた：8 種の恐竜の育て方', 'eyebrow': 'SUPUZZ GARDEN · ブログ / 遊び方', 'intro': 'ペット欄に「恐竜時代」が増え、8 種の古代生物が一気に農場へやってきました。置きっぱなしの模型ではありません。それぞれ体格と歩く速さが違い、畝の間を散歩し、ブラキオサウルスは木のそばへ行って葉を食べ、プテラノドンはマップの外まで飛んで戻ってきます。この記事では実機の画像を使って、どう動くのか、どこに置くとよいのか、今何ができるのかをまとめます。', 'cardTitle': '恐竜時代がやってきた：8 種の恐竜の育て方', 'cardDesc': '8 種の恐竜が農場へ。いちばん遅いのは誰で、いちばん速いのは誰、マップの外へ飛ぶのは誰？実機画像つきで解説。', 'toc': 'この記事でわかること', 'imgAlt': 'SUPUZZ ガーデンの実機画像。かぼちゃ畑のそばをティラノサウルス、トリケラトプス、ブラキオサウルス、緑の恐竜が散歩している', 'imgCaption': '実機画面：8 種の恐竜がこの農場を自由に歩き回ります。畑の畝や水辺も通ります。', 'tldrTitle': '要点早見', 'tldr': ['ペット欄に「恐竜時代」が追加。ティラノサウルス、トリケラトプス、ブラキオサウルス、ステゴサウルス、ヴェロキラプトル、アンキロサウルス、パラサウロロフス、プテラノドンの 8 種。価格は 130〜340 G で、最初から購入できます。', '体格と歩く速さは種ごとに違います。ブラキオサウルスが最大で最遅、ヴェロキラプトルが最小で最速。同種でも個体によって大きさが違い、同じ個体はセーブごとに同じ大きさを保ちます。', '恐竜は自分で道を選んで散歩し、畑を歩いて渡り、木や建物を避けます。ブラキオサウルスは木のそばで採食し、プテラノドンは開拓地の間を巡航して境界の外まで飛んで戻ります。', '現在の恐竜は装飾的なペットで、コインは生みません。経済モデルは今後のアップデートで追加予定です。牧場のスペースを先に確保しておきましょう。'], 'faqTitle': 'よくある質問', 'faq': [('恐竜はコインを生みますか？', 'まだ生みません。現在のバージョンでは恐竜は農場に活気を加える装飾ペットです。経済モデルは今後のアップデートで追加予定で、実装時にこのページを完全な攻略に更新します。'), ('8 種の恐竜の値段は？', 'ヴェロキラプトル 130 G、パラサウロロフス 160 G、プテラノドン 170 G、トリケラトプス 190 G、ステゴサウルス 210 G、アンキロサウルス 230 G、ティラノサウルス 280 G、ブラキオサウルス 340 G。すべて最初から解放されています。'), ('恐竜は作物を踏み荒らしますか？', 'いいえ。畑を歩いて渡っても作物を収穫したり壊したりしません。農家、柵、木は事前に避けて通ります。'), ('恐竜が動かないように見えるのはなぜ？', '大型の恐竜はとてもゆっくり向きを変えます。ブラキオサウルスは 1 秒にほんの少ししか回らないため、止まって見えても実際は向きを変えている最中です。数秒待ってみてください。木のそばなら採食している可能性が高いです。'), ('プテラノドンはどこに置けますか？', '空を飛ぶので、開拓済みの土地ならどこでも置けます。畑、水面、建物の上でも構いません。置くと開拓地の間を行き来し、境界の外まで飛んでから引き返します。'), ('恐竜同士はぶつかりますか？', 'ぶつかりません。恐竜同士は衝突判定を行わないため、集まっても震えたりしません。木や建物などの地形障害は避け続けます。')], 'sections': [('s1', '8 種の恐竜が一気に農場へ', ['建造パネルのペット欄にある新しい「恐竜時代」グループを開くと、価格と体格順に 8 種が並びます。ヴェロキラプトル 130 G、パラサウロロフス 160 G、プテラノドン 170 G、トリケラトプス 190 G、ステゴサウルス 210 G、アンキロサウルス 230 G、ティラノサウルス 280 G、ブラキオサウルス 340 G。すべて初日から購入でき、レベル制限はありません。', '姿つきもはっきり違います。ティラノサウルスは重い足取りで見回り、トリケラトプスは三本の角と広い襟、ブラキオサウルスは木のてっぺんに届く首、ステゴサウルスは二列の板と四本の尾のとげ、ヴェロキラプトルは後ろ足にかぎ爪、アンキロサウルスは骨の鎧と尾のハンマー、パラサウロロフスは後ろに反った長い冠、プテラノドンは広げた翼で農場の上を滑空します。']), ('s2', '体格と歩み：ひと目で見分けられる', ['動きは体格に合わせて作られています。ブラキオサウルスは最大で最も遅く、重々しく歩きます。ティラノサウルスは重い一歩で広い範囲を見回り、ヴェロキラプトルは最小ながらずっと速く、畝の間を一瞬で駆け抜けます。アンキロサウルスとステゴサウルスは低くどっしり、パラサウロロフスはマイペースに歩きます。', '同种の恐竜も完全に同じではありません。個体ごとにセーブのシードから固定の倍率が決まり、少し大きい個体、少し小さい個体が混ざります。ただし同じ個体は読み込み直しても同じ大きさのまま。群れに変化がありつつ、セーブごとに大きさが変わることはありません。']), ('s3', '自分で道を選ぶ散歩仲間', ['置いた恐竜は置物ではありません。それぞれの習性で農場を歩き、滑らかな弧で向きを変え、木や建物、柵を前もって避け、畑をまっすぐ歩いて渡っても作物を傷つけません。大型恐竜の旋回が遅いのは仕様です。ブラキオサウルスは 1 秒にごく小さな角度しか回らず、止まって見えても実はゆっくり向きを変えているところです。', 'ブラキオサウルスは近くの木まで歩いて頭を上げて食べる動作をします。ほかの恐竜も自分のペースで縄張りを巡回し、互いに避け合って震えることもなくなりました。静かな群れの写真が以前よりずっと撮りやすくなっています。']), ('s4', 'プテラノドン：マップの外へ飛んで戻る', ['プテラノドンは 8 種の中で唯一空を飛びます。建造時は開拓済みの土地ならどこでも置けます。畑でも水面でも建物の上でも構いません。地面の占有判定を受けないためです。', '持っている区画の間を巡航し、さらに開拓境界の外に 1 周多く飛んでから戻ってきます。ズームを引くと、マップの縁から出て行って、しばらくして反対側から戻ってくるのが見えます。隣の区画がどんな様子か知りたいときは、プテラノドンの飛ぶ方向について行くのが早いです。']), ('s5', '今できること、これから加わること', ['はっきりさせておくと、恐竜は現在装飾的な仲間で、コインの計算には参加しません。価値は動きそのものです。大きな恐竜が畝を横切り、ヴェロキラプトルが野菜の間を駆け、プテラノドンが地平線の向こうから旋回して戻ってきます。', '経済モデルは今後のアップデートで追加予定です。そのときに配置を組み直さなくて済むよう、今のうちに牧場のような余白を作っておきましょう。恐竜を畑の端、水辺、木のそばに置いておくのがおすすめです。実装時にはこのページに収益ルールを追記します。']), ('s6', '配置のちょっとしたコツ', ['大型恐竜には向きを変える余裕を。農家と柵の角に押し込まないでください。ブラキオサウルスは木の近くに置くと、自分で歩いて採食に行きます。ヴェロキラプトルは開けた場所が走り映えします。', '同じアップデートで追加された曲がる柵で史前の牧場を囲むのもいいでしょう。装飾カテゴリで選んでドラッグすると連続して敷け、隣り合う柵は直線・角・T 字・十字に自動でつながります。角は 1 マスだけ使用します。プテラノドンは区画の真ん中に置いて、空の見回り役にするのがおすすめです。'])], 'relatedTitle': 'あわせて読む', 'related': [('/guide.html', 'フィールド図鑑'), ('/blog.html', 'ブログに戻る'), ('/', 'ホームへ戻る')], 'start': 'ペット欄の「恐竜時代」を開いて、まずはヴェロキラプトルを迎えて走りを見てください。', 'play': 'ブラウザで遊ぶ', 'back': 'ブログに戻る', 'galleryTitle': '実機画像', 'gallery': [{'src': '/assets/dinosaur-age-herd.jpg', 'alt': 'SUPUZZ ガーデンの実機画像。水辺と木のそばを緑の恐竜の群れが歩いている', 'caption': '水辺と木のそばは恐竜がよく通る 2 本のルート。同種は自然に一列に並んで歩きます。'}, {'src': '/assets/dinosaur-age-fence.jpg', 'alt': 'SUPUZZ ガーデンの実機画像。畑のそばの曲がる柵と恐竜の群れ', 'caption': '同じアップデートで追加された曲がる柵で、畑の縁に史前の牧場を区切りました。'}]}}},
    {
        'slug': 'crab-secret',
        'date': '2026-12-12',
        'image': '/assets/crab-secret-cover.jpg',
        'paths': {'zh': 'zh-CN/blog-crab-secret.html', 'en': 'blog-crab-secret.html', 'ja': 'ja/blog-crab-secret.html'},
        'copy': {
            'zh': {
                'title': '红蟹的秘密：它说「我有一个秘密」，海底世界的入口藏在哪里？| SUPUZZ 田园',
                'desc': '红蟹为什么总说「我有一个秘密」？它和传送门、海底世界有什么关系？这篇拆解 SUPUZZ 田园里红蟹的隐藏彩蛋：从已上线的海底珊瑚群与海洋宠物，到后续版本预告的「红蟹+传送门进入海底世界」。哪些现在能玩、哪些还在开发，一次说清。',
                'keywords': '红蟹的秘密,红蟹,隐藏彩蛋,传送门,海底世界怎么进,珊瑚海底世界,农场游戏彩蛋,SUPUZZ 田园,网页种田游戏',
                'section': '彩蛋解析',
                'h1': '红蟹的秘密：「我有一个秘密」，海底世界要从哪里进？',
                'eyebrow': 'SUPUZZ GARDEN · 博客 / 彩蛋解析',
                'intro': '在农场里放一只红蟹，过一会儿它会冒出一个气泡：「我有一个秘密！」这句话不是随便写的——它指向一片还没完全展开的海底世界。这篇把红蟹身上已经上线的彩蛋、现在就能搭的海底珊瑚群，以及后续版本要开发的「红蟹 + 传送门」玩法放在一起讲清楚，哪些能玩、哪些还在路上，不混淆。',
                'cardTitle': '红蟹的秘密：它说「我有一个秘密」，海底世界要从哪里进？',
                'cardDesc': '红蟹冒出的那句「我有一个秘密」到底指什么？从现在就能种的珊瑚海底世界，到后续版本的红蟹＋传送门入口，把已上线和开发中分开讲。',
                'toc': '这篇聊什么',
                'imgAlt': 'SUPUZZ 田园里的红色螃蟹在池塘水面散步，水陆之间来回走动',
                'imgCaption': '红蟹在水面和陆地之间自由走动——它的那句「秘密」，正是从这片水引向海底。',
                'tldrTitle': '要点速览',
                'tldr': [
                    '红蟹会在农场里冒出「我有一个秘密！」的气泡，这是 v1.77 就已经上线的隐藏彩蛋，第一只红蟹就会说。',
                    '海底世界现在就能搭：v1.14 加入的海底珊瑚群约 10 分钟长成 4×4 礁盘，海洋宠物可以住进珊瑚礁附近的水域。',
                    '「红蟹 + 传送门进入海底世界」是后续版本要开发的玩法，目前尚未上线——这篇是前瞻，不是已实现攻略。',
                    '现在先把珊瑚和海洋宠物布置好，等传送门玩法上线，你的海底世界就是现成的落点。',
                ],
                'faqTitle': '常见问题',
                'faq': [
                    ('红蟹的「我有一个秘密」是什么意思？', '这是 v1.77 上线的彩蛋：放下的第一只红蟹会时不时冒出气泡说「我有一个秘密！」。它是在给后续的海底玩法埋线索，目前是一个彩蛋提示，不是可点击的功能。'),
                    ('现在能进入海底世界吗？', '目前不能通过红蟹传送进入海底。你现在能做的是用「海底珊瑚群」在水域里种出一片会生长的珊瑚礁，再把小丑鱼、魔鬼鱼、水母等海洋宠物放进去，搭出海底世界。'),
                    ('传送门玩法什么时候上线？', '官方已把它列为后续版本要开发的内容，具体时间还没有确定。本页会在玩法上线后更新为完整攻略。'),
                    ('海底珊瑚群怎么获得？', '在建造面板的「树木」分类里选择「海底珊瑚群」，造价 1288 G，水里和岸上都能种。种下后约 10 分钟长成 4×4 的礁盘。'),
                    ('哪些宠物算海洋宠物？', '小丑鱼、苏梅鱼、白鲳鱼、章鱼、河豚、魔鬼鱼和水母，都收在宠物栏的「海洋生物」分组里。红蟹比较特别，水面和陆地都能放。'),
                    ('红蟹和外部其他螃蟹有关联吗？', '游戏里的红蟹是宠物分类中的一只散步伙伴，会自己在水陆之间走动。它的秘密气泡专门指向海底方向，和其他生物没有数值上的关联。'),
                ],
                'sections': [
                    ('s1', '先说清楚：哪部分是已经上线的', [
                        '红蟹的彩蛋是真的。从 v1.77 开始，你放在农场里的第一只红蟹会时不时冒出一个气泡，说「我有一个秘密！」；v1.78 又把它改成跟随当前视野里的第一只可见红蟹。也就是说，只要你的画面里有一只红蟹，就有机会看到这句话。',
                        '这句话不是随机生成的装饰文字，它是在给海底方向埋线索。但要强调：此刻它只是一个彩蛋气泡，点它不会触发传送，也不能直接进海底。把它当成一句预告就好。',
                    ]),
                    ('s2', '海底世界现在就能搭，只是不用传送门', [
                        '虽然传送门还没做，海底世界本身已经是能玩的内容。v1.14 加入的「海底珊瑚群」是树木分类里的一件特殊设施：它不是一棵树，而是一小片会生长的珊瑚礁，由鹿角珊瑚、海扇、管状海绵、脑珊瑚和海葵组成。',
                        '在水域里种下一片，约 10 分钟就会长成 4×4 的礁盘，颜色与珊瑚构成每一群都不一样。附近树木、水面、装饰和菜田越多，环境分越高，它还会持续结出金币——所以哪怕等传送门上线前，珊瑚海底也值得先搭起来。',
                    ]),
                    ('s3', '把海洋宠物请进珊瑚礁', [
                        '有了成熟的珊瑚礁，海洋宠物才有去处。小丑鱼、苏梅鱼、白鲳鱼、章鱼、河豚、魔鬼鱼和水母都收在宠物栏的「海洋生物」分组里，只能放在珊瑚礁附近的水域；红蟹不一样，水面和陆地都能放，也正因如此，它成了连接岸上与海底的那只「信使」。',
                        '布置时按活动高度分层：白鲳鱼贴水面，魔鬼鱼在中层，小丑鱼和苏梅鱼绕着礁石上方，章鱼贴边缘，水母慢慢浮着。留出一片开阔水域，比把鱼塞满每个角落更好看。',
                    ]),
                    ('s4', '「红蟹 + 传送门」到底是什么', [
                        '这就是红蟹那句秘密指向的下一步：后续版本计划让红蟹和一种传送门设施联动，把玩家从岸上的农场送进一片真正的海底世界。按照目前的设想，红蟹会是触发入口的关键——它本就穿梭在水陆之间，天然适合当这个引路的角色。',
                        '需要说清楚：这部分还在开发中，尚未上线，具体操作和解锁条件以正式版本为准。这篇不是已经能照着做的攻略，而是一次提前解读——先把能确定的彩蛋和已上线的海底内容讲明白，等玩法落地再补全步骤。',
                    ]),
                    ('s5', '现在可以先做的准备', [
                        '想让那一天到来时立刻有地方可去，今天就先划出一片水面，种下两三片珊瑚群，把海洋宠物按层次放好。等传送门玩法上线，这片已经长成的礁盘就是现成的落点，不用从头再来。',
                        '顺带留意红蟹气泡：它出现的位置和时机在 v1.78 之后会跟随当前视野，多留意画面里的第一只红蟹，也许后续版本还会在这句台词上继续加东西。',
                    ]),
                ],
                'relatedTitle': '继续读',
                'related': [('/blog-coral-reef.html', '珊瑚海底世界搭建攻略'), ('/guide.html', '田园图鉴'), ('/blog.html', '返回博客')],
                'start': '先种一片珊瑚，等红蟹把那句秘密兑现成入口。',
                'play': '打开网页版', 'back': '返回博客',
            },
            'en': {
                'title': 'The Red Crab’s Secret: What Is It Hinting At? | SUPUZZ Garden',
                'desc': 'Why does the red crab keep saying “I have a secret!”? What does it have to do with a portal and the undersea world? This article unpacks the red crab easter egg in SUPUZZ Garden — from the coral reef and marine pets already in the game to the “red crab + portal” undersea entry planned for a future release.',
                'keywords': 'red crab secret,red crab,easter egg,portal,how to enter undersea world,coral reef,farming game secret,SUPUZZ Garden,browser farming game',
                'section': 'Secrets & easter eggs',
                'h1': 'The red crab’s secret: where does the undersea world begin?',
                'eyebrow': 'SUPUZZ GARDEN · Blog / Secrets',
                'intro': 'Place a red crab on your farm and, after a while, a speech bubble appears: “I have a secret!” That line is not random — it points toward an undersea world that has not fully unfolded yet. This article puts together the crab easter egg that is already live, the coral world you can build today, and the “red crab + portal” idea planned for a future update — keeping what is playable separate from what is still coming.',
                'cardTitle': 'The red crab’s secret: where does the undersea world begin?',
                'cardDesc': 'What does the red crab’s “I have a secret!” actually mean? From the coral world you can build today to the planned crab-and-portal entrance, here is what is live and what is still in development.',
                'toc': 'In this article',
                'imgAlt': 'A red crab in SUPUZZ Garden walking across a pond surface, moving between water and land',
                'imgCaption': 'The red crab walks between water and land — its little secret starts from this shoreline.',
                'tldrTitle': 'Key takeaways',
                'tldr': [
                    'The red crab says “I have a secret!” — an easter egg live since v1.77, spoken by the first crab on screen.',
                    'You can already build an undersea world: the v1.14 undersea coral cluster grows into a 4x4 reef in about 10 minutes, and marine pets live around the reef.',
                    '“Red crab + portal to the undersea world” is planned for a future release and is not in the game yet — this is a preview, not a walkthrough of a live feature.',
                    'Set up coral and marine pets now, so your reef is ready as the landing point when the portal arrives.',
                ],
                'faqTitle': 'Frequently asked questions',
                'faq': [
                    ('What does the red crab’s “I have a secret!” mean?', 'It is an easter egg added in v1.77: the first red crab you place occasionally pops up a bubble saying “I have a secret!” It hints at the undersea gameplay to come; right now it is just a fun line, not a clickable action.'),
                    ('Can I enter the undersea world now?', 'Not through the crab yet. What you can do today is plant an undersea coral cluster in water and grow a living reef, then place clownfish, manta rays, jellyfish and other marine pets around it.'),
                    ('When does the portal arrive?', 'It is on the roadmap for a future update, with no confirmed date yet. This page will be updated into a full guide once the feature ships.'),
                    ('How do I get an undersea coral cluster?', 'Open the Trees category in the build panel and pick Undersea Coral Cluster. It costs 1,288 G and can be planted in water or on land, growing into a 4x4 reef in about 10 minutes.'),
                    ('Which pets count as marine pets?', 'Clownfish, sumei fish, pomfret, octopuses, pufferfish, manta rays and jellyfish — all in the “Marine life” group. The red crab is special: it can be placed both in water and on land.'),
                    ('Is the crab secret linked to anything else?', 'The red crab is a wandering pet in the Pets category. Its secret bubble is specifically a hint toward the sea, with no stat link to other creatures.'),
                ],
                'sections': [
                    ('s1', 'First, what is actually live', [
                        'The crab easter egg is real. Since v1.77, the first red crab you place occasionally shows a speech bubble saying “I have a secret!”; v1.78 changed it to follow the first visible crab in your current view. So as long as a red crab is on screen, you may catch the line.',
                        'It is not random filler text — it is a clue pointing toward the sea. But to be clear: right now it is only a bubble. Clicking it does not teleport you anywhere and does not open the undersea world. Treat it as a teaser.',
                    ]),
                    ('s2', 'The undersea world is already buildable — just not via a portal', [
                        'The portal may not exist yet, but the undersea world is very much playable. Added in v1.14, the Undersea Coral Cluster is a special item in the Trees category: not a single tree, but a small living reef made of staghorn coral, sea fans, tube sponges, brain coral and anemones.',
                        'Plant one in water and in about 10 minutes it grows into a 4x4 reef, with a different palette and coral mix each time. More nearby trees, water, decorations and crops raise the environment score, and the reef keeps paying out coins — so the coral world is worth building even before any portal arrives.',
                    ]),
                    ('s3', 'Move the marine pets in', [
                        'Once you have a mature reef, the marine pets have somewhere to live. Clownfish, sumei fish, pomfret, octopuses, pufferfish, manta rays and jellyfish all sit in the “Marine life” group and can only be placed in water near a reef. The red crab is different: it can go on land or in water, which is exactly why it fits the role of a messenger between shore and sea.',
                        'Layer them by depth: pomfret near the surface, rays in the middle, clownfish and sumei just above the reef, octopuses along the edge, jellyfish drifting slowly. A patch of open water reads better than crowding every corner.',
                    ]),
                    ('s4', 'What “red crab + portal” really means', [
                        'This is the next step the secret points to: a future update plans to link the red crab with a portal structure that carries you from the farm on shore into a real undersea world. The current idea puts the crab at the centre of the trigger — it already moves between water and land, making it a natural guide for the crossing.',
                        'To be clear, this part is still in development and is not in the game yet. Exact actions and unlock conditions will follow the official release. This is a preview rather than a step-by-step guide for a live feature: the confirmed easter egg and the undersea content you can build today are the parts worth knowing now.',
                    ]),
                    ('s5', 'What you can prepare right now', [
                        'If you want somewhere to go the moment the portal lands, set aside a stretch of water today, plant two or three coral clusters, and arrange the marine pets by depth. By then your grown reef will already be a ready-made landing point.',
                        'Keep an eye on the crab bubble, too. Since v1.78 it follows the first visible crab in view, and future updates may add more to that little line.',
                    ]),
                ],
                'relatedTitle': 'Keep reading',
                'related': [('/en/blog-coral-reef.html', 'Building a coral reef'), ('/en/guide.html', 'Field guide'), ('/en/blog.html', 'Back to the blog')],
                'start': 'Plant some coral first — let the crab turn that secret into a doorway.',
                'play': 'Play now', 'back': 'Back to the blog',
            },
            'ja': {
                'title': '赤いカニの秘密：あの一言は何を指している？ | SUPUZZ ガーデン',
                'desc': '赤いカニが「私には秘密があるんだ！」と言うのはなぜ？ポータルや海底世界とどう関係するのか。SUPUZZ ガーデンの赤いカニの隠しネタを、すでに実装されたサンゴ礁と海洋ペットから、今後実装予定の「赤いカニ＋ポータル」まで整理して解説します。',
                'keywords': '赤いカニの秘密,赤いカニ,隠しネタ,ポータル,海底世界,サンゴ礁,農場ゲーム 秘密,SUPUZZ ガーデン,ブラウザゲーム',
                'section': '秘密とイースターエッグ',
                'h1': '赤いカニの秘密：海底世界はどこから始まる？',
                'eyebrow': 'SUPUZZ GARDEN · ブログ / 秘密',
                'intro': '農場に赤いカニを置くと、しばらくして吹き出しが出ます。「私には秘密があるんだ！」この一言は適当な台詞ではありません。まだ完全には広がっていない海底への手がかりです。この記事では、すでに実装されたカニのイースターエッグ、今すぐ作れるサンゴの海底、そして今後のバージョンで予定されている「赤いカニ＋ポータル」を分けて説明します。',
                'cardTitle': '赤いカニの秘密：海底世界はどこから始まる？',
                'cardDesc': '「私には秘密があるんだ！」は何を指すのか。今つくれるサンゴの海底から、今後実装予定のカニとポータルの入口まで、実装済みと開発中を分けて紹介。',
                'toc': 'この記事の内容',
                'imgAlt': 'SUPUZZ ガーデンの赤いカニが池の水面を歩き、水と陸の間を行き来している様子',
                'imgCaption': '水と陸を行き来する赤いカニ。その秘密は、この水辺から海へと続いています。',
                'tldrTitle': 'この記事のポイント',
                'tldr': [
                    '赤いカニは「私には秘密があるんだ！」と言います。これは v1.77 からあるイースターエッグで、最初のカニが話します。',
                    '海底世界は今すぐ作れます。v1.14 の海底サンゴ群は約 10 分で 4×4 の礁に育ち、海洋ペットが礁の近くに住めます。',
                    '「赤いカニ＋ポータルで海底へ」は今後のバージョンで開発予定の内容で、まだ実装されていません。ここでは予告として紹介します。',
                    '今のうちにサンゴと海洋ペットを整えておけば、ポータルが来たときにその礁がそのまま入口になります。',
                ],
                'faqTitle': 'よくある質問',
                'faq': [
                    ('カニの「私には秘密があるんだ！」はどういう意味？', 'v1.77 で追加されたイースターエッグです。置いた最初の赤いカニが時々吹き出しでこの台詞を言います。今後の海底への伏線で、現時点ではクリックできる機能ではありません。'),
                    ('今すぐ海底世界に入れますか？', 'カニ経由ではまだ入れません。今できるのは、水中に海底サンゴ群を植えて育て、クマノミやマンタ、クラゲなどの海洋ペットを配置して海底を組み立てることです。'),
                    ('ポータルはいつ実装されますか？', '今後のアップデートで開発予定ですが、時期はまだ決まっていません。実装されたらこのページを完全な攻略に更新します。'),
                    ('海底サンゴ群はどう手に入れる？', '建造パネルの「樹木」から「海底のサンゴ群」を選びます。費用は 1288 G で、水中でも岸でも植えられ、約 10 分で 4×4 の礁に育ちます。'),
                    ('どのペットが海洋ペット？', 'クマノミ、スメイフィッシュ、白鯧、タコ、フグ、マンタ、クラゲで、ペット欄の「海洋生物」グループにあります。赤いカニは特別で、水中と陸の両方に置けます。'),
                    ('カニの秘密はほかの生き物と関係ありますか？', '赤いカニはペット分類の散歩仲間です。秘密の吹き出しは海へ向けた伏線で、他の生物と数値上のつながりはありません。'),
                ],
                'sections': [
                    ('s1', 'まず、すでに実装されている部分', [
                        'カニのイースターエッグは本物です。v1.77 から、置いた最初の赤いカニが時々「私には秘密があるんだ！」と吹き出しを出します。v1.78 では、現在の視界にいる最初のカニに追随するように変わりました。画面に赤いカニがいれば、この台詞を見られる可能性があります。',
                        'これはランダムな飾り文字ではなく、海へ向けた手がかりです。ただしはっきり言うと、今は吹き出しだけです。クリックしても転送されず、海底にも入れません。予告として受け取ってください。',
                    ]),
                    ('s2', '海底はもう作れる。ポータルを使わずに', [
                        'ポータルはまだありませんが、海底そのものは遊べるコンテンツです。v1.14 で追加された「海底のサンゴ群」は樹木分類の特別な物体で、一本の木ではなく、ミドリイシ、ウミウチワ、管状スポンジ、脳サンゴ、イソギンチャクからなる小さな生きた礁です。',
                        '水中に植えると約 10 分で 4×4 の礁に育ち、群れごとに色や構成が違います。近くの木、水面、装飾、畑が多いほど環境スコアが上がり、コインも入り続けます。ポータルを待つ間も、サンゴの海底は作る価値があります。',
                    ]),
                    ('s3', '海洋ペットを礁へ迎える', [
                        '成熟した礁があれば、海洋ペットにも居場所ができます。クマノミ、スメイフィッシュ、白鯧、タコ、フグ、マンタ、クラゲはペット欄の「海洋生物」グループにあり、礁の近くの水域にだけ置けます。赤いカニは違い、水にも陸にも置けるからこそ、岸と海をつなぐ「使い」として似合います。',
                        '高さで層に分けましょう。白鯧は水面近く、マンタは中段、クマノミとスメイフィッシュは礁の上、タコは縁、クラゲはゆっくり浮かせます。隅々まで埋めるより、開けた水面を残すときれいです。',
                    ]),
                    ('s4', '「赤いカニ＋ポータル」とは何か', [
                        '秘密が指す次の step は、今後のバージョンで赤いカニとポータル施設を連動させ、岸の農場から本格的な海底世界へ運ぶという構想です。カニが中心的な役割に想定されているのは、もともと水と陸を行き来するからこそ、渡りの案内役にぴったりだからです。',
                        'ただし、この部分はまだ開発中で実装されていません。具体的な操作や解放条件は正式版に従います。ここは実装済みの攻略ではなく予告です。今わかっているカニのネタと、今すぐ作れる海底だけを先に整理しました。',
                    ]),
                    ('s5', '今からできる準備', [
                        'ポータルが来た瞬間にすぐ行ける場所を用意したいなら、今日水面を少し空け、サンゴを二三群植え、海洋ペットを層に分けて配置しておきましょう。そのころには育った礁が、そのまま入口になっています。',
                        'カニの吹き出しにも注目してください。v1.78 以降は視界の最初のカニに追随するので、画面の最初の赤いカニを見逃さないで。今後の更新でこの台詞に何かが加わるかもしれません。',
                    ]),
                ],
                'relatedTitle': 'あわせて読む',
                'related': [('/ja/blog-coral-reef.html', 'サンゴ礁のつくり方'), ('/ja/guide.html', 'フィールド図鑑'), ('/ja/blog.html', 'ブログに戻る')],
                'start': 'まずサンゴを植えて、カニが秘密を入口に変えるのを待ちましょう。',
                'play': 'ブラウザ版を開く', 'back': 'ブログに戻る',
            },
        },
    },
    {
        'slug': 'farming-start',
        'date': '2026-12-11',
        'image': '/assets/farming-start-cover.jpg',
        'paths': {'zh': 'zh-CN/blog-farming-start.html', 'en': 'blog-farming-start.html', 'ja': 'ja/blog-farming-start.html'},
        'copy': {
            'zh': {
                'title': '种田游戏新手怎么开局：从两块菜田到稳定农场的路线 | SUPUZZ 田园',
                'desc': '种田游戏新手怎么玩？从领取 300 G 建设补助、安排第一块菜田，到招募伙伴、建仓库水井、解锁五个发展阶段，一篇讲清 SUPUZZ 田园的开局顺序与每种作物的收益。免费网页版，边读边玩。',
                'keywords': '种田游戏,种菜游戏,农场经营游戏,种田游戏推荐,免费农场游戏,网页种田,新手攻略,SUPUZZ 田园',
                'section': '玩法入门',
                'h1': '种田游戏新手怎么开局：从两块菜田到稳定农场',
                'eyebrow': 'SUPUZZ GARDEN · 博客 / 玩法入门',
                'intro': '刚进入农场时，画面上只有一座农舍和两块菜田，手里的钱也不多。这篇按实际经营顺序写：先领补助、把田种起来，再一步步招人、扩建、解锁设施。每一步都说明能做什么、花多少钱、什么时候做最划算。',
                'cardTitle': '种田游戏新手怎么开局：从两块菜田到稳定农场',
                'cardDesc': '领 300 G 补助、种下第一批胡萝卜、招募伙伴自动照料，再到仓库水井和五个发展阶段。照着这条路线，新手也能稳稳把农场开起来。',
                'toc': '这篇聊什么',
                'imgAlt': 'SUPUZZ 田园里整齐排列的菜田，伙伴在田间照料作物',
                'imgCaption': '从两块菜田开始，农场的每一块地都能安排作物与工作。',
                'tldrTitle': '要点速览',
                'tldr': [
                    '先点主农舍领取一次性 300 G 建设补助，加上初始 90 G，就是开局的全部启动资金。',
                    '胡萝卜 35 秒成熟、种子 5 G 售价 16 G，是最稳的第一茬；累计收获 3 次解锁南瓜。',
                    '第一位伙伴 60 G，每多招一位加 30 G，开启自动照料后就不用逐块点水。',
                    '仓库每座让菜价 +15%（最多 +60%），水井每座 +6 份储水，是中前期性价比最高的两处建筑。',
                ],
                'faqTitle': '常见问题',
                'faq': [
                    ('种田游戏开局先做什么？', '先点主农舍领取一次性 300 G 建设补助，再用初始的两块 4×4 菜田种胡萝卜。胡萝卜 35 秒成熟，回款快，适合开局。'),
                    ('哪种作物最赚钱？', '南瓜售价 48 G、种子 16 G，差价最大，但要累计收获 3 次才解锁。开局先用胡萝卜和 wheat，等南瓜解锁后再换种。'),
                    ('能不能自动种田？', '可以。招募伙伴后点开某位农民，打开「自动照料」，他就会收获、浇水、轮种、打水和卖菜。阿禾初始是手动，需要单独打开。'),
                    ('水不够了怎么办？', '建一座水井（90 G）能多 6 份共享储水，并安排伙伴就近打水。初始储水约可浇 6 次，浇水一次能维持约 143 秒。'),
                    ('这游戏要花钱下载吗？', '不用。SUPUZZ 田园是免费网页游戏，浏览器打开就能玩，进度存在本机；离线期间作物最多补算 10 分钟生长。'),
                ],
                'sections': [
                    ('s1', '先领补助，把第一茬种下去', [
                        '进农场第一件事是点主农舍，领一笔一次性 300 G 建设补助。加上初始的 90 G，这就是你开局的全部启动资金。地图上已经有两块 4×4 菜田，不用先花钱建田。',
                        '点空田选种子，再点生长中的菜浇水，成熟后收获，点田边菜摊出售。胡萝卜种子 5 G、售价 16 G、35 秒成熟，回款最快，适合做第一茬；小麦 45 秒、白菜 50 秒，可以按时间错开安排。南瓜利润最高（种子 16 G、售价 48 G），但要累计收获 3 次才解锁。',
                    ]),
                    ('s2', '招伙伴，让农场自己转起来', [
                        '在快捷栏选工人小屋（120 G），拖到地图上确认，伙伴会走到现场施工，完工后每间提供 2 个床位。点小屋或主农舍就能招募伙伴：第一位 60 G，之后每多一位加 30 G，最多 16 人。主农舍自带阿禾的 1 个床位。',
                        '招募后点开农民，打开「自动照料」，他就会收获、浇水、轮种、开垦、打水和卖菜，播种时优先补足田里较少的作物。阿禾初始是手动，想让他自动干活要单独开一次。手点的活会交给空闲且路程近的伙伴，大家都忙时排队，最多 20 项。',
                    ]),
                    ('s3', '仓库和水井：中前期最值的两处建筑', [
                        '仓库（160 G）每座让蔬菜售价 +15%，最多叠加到 +60%；水井（90 G）每座增加 6 份共享储水，并提供就近打水的位置。这两处直接改善收入和浇水效率，比盲目多开田更划算。',
                        '注意自动设备要建好才会运行，费用先预留、完工才结算。金币和用水同样先预留，伙伴到达现场并完成动作后才真正扣费，不用担心多人花掉同一笔钱。',
                    ]),
                    ('s4', '沿着五个阶段往前走', [
                        '农场有五条发展路线：小农田园 → 家庭农场 → 机械化农庄 → 农业合作社 → 农业集团。满足条件后由伙伴回农舍完成升级，费用预留、完工结算。每升一级都会解锁新设施，比如喷灌站、温室、收割机库、物流中心，直到后期的总部与研究院。',
                        '不用急着冲级。先把产量和水稳住，再按发展面板里的条件一项项凑，升级带来的自动设备会替你省下大量重复操作。',
                    ]),
                    ('s5', '天气、季节和几个容易忽略的细节', [
                        '游戏里每 120 秒算一天，30 天一个季节，春夏秋冬轮转，每季都有自己的晴雨雪。雨天和融雪会自动补水，冬天会积雪、春天化得最快，顶栏能看到当前季节和天气。',
                        '拆除有返还：建筑 40%、菜田 35%、自己种下的树木与装饰 40%，但反复拆建始终亏钱，所以布局前先想好位置。页面切到后台时作物、天气和设备仍按规则推进，回来最多补算 10 分钟生长；进度自动保存，主档损坏还有备用档可以恢复。',
                    ]),
                ],
                'relatedTitle': '继续读',
                'related': [('/guide.html', '田园图鉴'), ('/blog.html', '返回博客'), ('/', '回到首页')],
                'start': '从两块菜田和一笔补助开始，把农场慢慢开起来。',
                'play': '打开网页版', 'back': '返回博客',
            },
            'en': {
                'title': 'How to Start a Farming Game: From Two Plots to a Steady Farm | SUPUZZ Garden',
                'desc': 'How to start a farming game? From the 300 G grant and your first crop, to hiring helpers, building a barn and well, and unlocking five development stages — a clear opening route for SUPUZZ Garden. Free in your browser.',
                'keywords': 'farming game,how to start a farm,farm game guide,farming game beginner,free browser game,SUPUZZ Garden,start farming',
                'section': 'Getting started',
                'h1': 'How to start a farming game: from two plots to a steady farm',
                'eyebrow': 'SUPUZZ GARDEN · Blog / Getting started',
                'intro': 'You begin with one farmhouse, two plots and not much coin. This guide follows the real order of play: claim the grant, plant the first crop, then hire helpers, expand and unlock facilities. Every step says what you can do, what it costs and when it pays off.',
                'cardTitle': 'How to start a farming game: from two plots to a steady farm',
                'cardDesc': 'Claim the 300 G grant, plant the first carrots, switch on auto-care for helpers, then add a barn and well and work through the five stages.',
                'toc': 'In this article',
                'imgAlt': 'Neat rows of crop fields in SUPUZZ Garden with a helper tending the plants',
                'imgCaption': 'Starting from two plots, every tile can be planted and assigned work.',
                'tldrTitle': 'Key takeaways',
                'tldr': [
                    'Claim the one-time 300 G grant from the farmhouse first; with the starting 90 G, that is your whole opening budget.',
                    'Carrots mature in 35 seconds, cost 5 G and sell for 16 G — the safest first crop; pumpkins unlock after three harvests.',
                    'The first helper costs 60 G and each extra one adds 30 G; switch on auto-care and you stop watering every plot by hand.',
                    'Each barn raises crop prices by 15% (up to 60%) and each well adds 6 units of shared water — the best value in the early game.',
                ],
                'faqTitle': 'Frequently asked questions',
                'faq': [
                    ('What should I do first in a farming game?', 'Click the farmhouse to claim the one-time 300 G grant, then plant carrots in the two starting 4x4 plots. Carrots mature in 35 seconds and pay back quickly.'),
                    ('Which crop earns the most?', 'Pumpkins sell for 48 G against a 16 G seed, the biggest margin, but unlock after three harvests. Start with carrots and wheat, then switch once pumpkins unlock.'),
                    ('Can farming be automated?', 'Yes. Hire a helper, open that farmer and turn on auto-care. They harvest, water, rotate crops, fetch water and sell produce. Ahe starts on manual and needs to be switched on separately.'),
                    ('What if I run out of water?', 'Build a well (90 G) for 6 more units of shared water and assign a helper to fetch it. Starting water covers about six waterings; one watering lasts roughly 143 seconds.'),
                    ('Does this game cost anything?', 'No. SUPUZZ Garden is a free browser game — just open it in a browser. Progress is saved locally, and offline growth is caught up for up to 10 minutes.'),
                ],
                'sections': [
                    ('s1', 'Claim the grant and plant the first crop', [
                        'The first thing to do is click the farmhouse and claim the one-time 300 G building grant. Together with the starting 90 G, that is your entire opening budget. The map already has two 4x4 plots, so you do not need to build fields yet.',
                        'Click an empty plot to choose a seed, click a growing crop to water it, harvest when ripe, and sell from the stall by the field. Carrot seeds cost 5 G, sell for 16 G and mature in 35 seconds — the quickest return. Wheat takes 45 seconds and cabbage 50, so you can stagger them. Pumpkins have the best margin (16 G seed, 48 G sale) but unlock after three harvests.',
                    ]),
                    ('s2', 'Hire helpers and let the farm run itself', [
                        'Pick the worker cottage (120 G) in the quick bar, drag it onto the map and confirm; a helper walks over and builds it, and each cottage provides two beds. Click a cottage or the farmhouse to recruit: the first helper costs 60 G, each additional one adds 30 G, up to 16 people. The farmhouse includes one bed for Ahe.',
                        'Open a farmer and switch on auto-care and they will harvest, water, rotate crops, clear fields, fetch water and sell produce, prioritising whichever crop is running low. Ahe starts on manual, so turn it on once if you want him automated. Manual jobs go to an idle, nearby helper; when everyone is busy, jobs queue up to 20.',
                    ]),
                    ('s3', 'The barn and well: best value in the mid game', [
                        'Each barn (160 G) raises crop prices by 15%, stacking up to 60%. Each well (90 G) adds 6 units of shared water and a nearby place to fetch it. Both directly improve income and watering efficiency, and beat blindly adding more fields.',
                        'Automatic facilities only run once built, and costs are reserved up front and settled on completion. Coin and water are reserved the same way — helpers only actually spend them after arriving and finishing the action, so several people cannot spend the same coin.',
                    ]),
                    ('s4', 'Work through the five stages', [
                        'The farm follows five stages: Smallholding → Family Farm → Mechanised Farm → Agricultural Co-op → Agricultural Group. Once conditions are met, a helper upgrades the farmhouse, with costs reserved and settled on completion. Each stage unlocks new facilities, from sprinklers and greenhouses to harvester sheds, logistics centres and finally the headquarters and research institute.',
                        'There is no rush. Stabilise output and water first, then tick off the conditions in the development panel one by one. The automatic facilities you unlock remove a lot of repetitive work.',
                    ]),
                    ('s5', 'Weather, seasons and easy-to-miss details', [
                        'Every 120 seconds is a day and every 30 days a season, cycling through spring, summer, autumn and winter, each with its own rain, snow or shine. Rain and melting snow water fields automatically; winter brings snow and spring melts it fastest. The top bar shows the current season and weather.',
                        'Demolition returns part of the cost: 40% for buildings, 35% for fields, 40% for trees and decorations you planted — but rebuilding always loses coin, so plan layouts first. When the page is in the background, crops, weather and facilities still advance, catching up to 10 minutes on return. Progress saves automatically, with a backup save if the main one is damaged.',
                    ]),
                ],
                'relatedTitle': 'Keep reading',
                'related': [('/en/guide.html', 'Field guide'), ('/en/blog.html', 'Back to the blog'), ('/en/', 'Back to home')],
                'start': 'Start with two plots and a grant, and grow the farm little by little.',
                'play': 'Play now', 'back': 'Back to the blog',
            },
            'ja': {
                'title': '農場ゲームのはじめ方：二枚の畑から安定した農場へ | SUPUZZ ガーデン',
                'desc': '農場ゲームのはじめ方を解説。300 G の補助金受け取り、最初の畑、仲間採用、納屋と井戸、五段階の発展まで、SUPUZZ ガーデンの開業順番と作物の収益を一記事で。無料ブラウザゲーム、読みながら遊べます。',
                'keywords': '農場ゲーム,農場のはじめ方,畑づくり,農場経営,ブラウザゲーム,無料農場ゲーム,SUPUZZ ガーデン,初心者',
                'section': '遊び方入門',
                'h1': '農場ゲームのはじめ方：二枚の畑から安定した農場へ',
                'eyebrow': 'SUPUZZ GARDEN · ブログ / 遊び方入門',
                'intro': '最初にあるのは農家と二枚の畑、そして少しの銅貨だけ。この記事は実際の経営順に沿って書きます。補助金をもらい、最初の作物を育て、仲間を雇い、設備を建てて段階を進める。各手順でできること、費用、いつやると得かを説明します。',
                'cardTitle': '農場ゲームのはじめ方：二枚の畑から安定した農場へ',
                'cardDesc': '300 G の補助金、最初のニンジン、仲間の自動世話、納屋と井戸、そして五段階の発展。この順番で初心者でも農場を軌道に乗せられます。',
                'toc': 'この記事の内容',
                'imgAlt': 'SUPUZZ ガーデンで整然と並ぶ畑と、作物を世話する仲間',
                'imgCaption': '二枚の畑から始め、すべてのマスに作物と仕事を割り当てられます。',
                'tldrTitle': 'この記事のポイント',
                'tldr': [
                    'まず農家をクリックして一度だけの 300 G 建設補助金をもらう。初期の 90 G と合わせて開業資金のすべてです。',
                    'ニンジンは 35 秒で育ち、種 5 G・売値 16 G。最初の作物に最適で、3 回収穫するとカボチャが解放されます。',
                    '最初の仲間は 60 G、以降は一人ずつ 30 G ずつ増加。自動世話をオン にすれば畑ごとに水やりしなくて済みます。',
                    '納屋は一座ごとに売値 +15%（最大 +60%）、井戸は一座ごとに共有水 +6。中盤までで最も費用対効果が高い建物です。',
                ],
                'faqTitle': 'よくある質問',
                'faq': [
                    ('農場ゲームで最初に何をしますか？', 'まず農家をクリックして一度だけの 300 G 建設補助金をもらい、初期の 4×4 の畑二枚にニンジンを植えます。ニンジンは 35 秒で育ち、すぐ回収できます。'),
                    ('いちばん稼げる作物は？', 'カボチャは種 16 G・売値 48 G で利益が最大ですが、3 回収穫しないと解放されません。最初はニンジンと小麦で始め、解放後に切り替えましょう。'),
                    ('自動で畑を世話できますか？', 'できます。仲間を雇い、農民をクリックして「自動世話」をオン にすると、収穫・水やり・輪作・水汲み・出荷をしてくれます。アーは最初は手動なので別途オンにしてください。'),
                    ('水が足りなくなったら？', '井戸（90 G）を建てると共有水が 6 増え、近くで水を汲めます。初期の水は約 6 回分、水やり一回は約 143 秒もちます。'),
                    ('このゲームは有料ですか？', 'いいえ。SUPUZZ ガーデンは無料のブラウザゲームで、ブラウザを開くだけで遊べます。進行状況は端末に保存され、オフライン中の生育は最大 10 分まで遡って反映されます。'),
                ],
                'sections': [
                    ('s1', '補助金をもらい、最初の作物を植える', [
                        'まず農家をクリックして、一度だけの 300 G 建設補助金をもらいます。初期の 90 G と合わせて、これが開業資金のすべてです。地図にはすでに 4×4 の畑が二枚あるので、最初に畑を作る必要はありません。',
                        '空き畑をクリックして種を選び、育っている作物をクリックして水やり、熟したら収穫し、畑端の露台で売ります。ニンジンは種 5 G・売値 16 G・35 秒で育ち、最も早く回収できます。小麦は 45 秒、白菜は 50 秒なので、ずらして配置できます。カボチャは利益が最大（種 16 G・売値 48 G）ですが、3 回収穫すると解放されます。',
                    ]),
                    ('s2', '仲間を雇い、農場を自動で回す', [
                        'クイックバーで労働者の小屋（120 G）を選び、地図にドラッグして確認すると、仲間が歩いて施工し、完成後に一棟につき 2 つのベッドを提供します。小屋や農家をクリックすると仲間を採用できます。最初は 60 G、以降は一人増えるごとに 30 G ずつ増え、最大 16 人。農家にはアーのベッドが一つ最初からあります。',
                        '農民をクリックして「自動世話」をオン にすると、収穫・水やり・輪作・開墾・水汲み・出荷をしてくれます。少ない作物を優先して種をまきます。アーは最初が手動なので、自動にしたい場合は一度切り替えてください。手動の仕事は近くて空いている仲間に割り当てられ、全員が忙しい場合は最大 20 件まで待ちます。',
                    ]),
                    ('s3', '納屋と井戸：中盤いちばんの投資', [
                        '納屋（160 G）は一座ごとに作物の売値を 15% 上げ、最大 60% まで重なります。井戸（90 G）は一座ごとに共有水を 6 増やし、近くで水を汲める場所を提供します。どちらも収入と水やり効率を直接良くするので、闇雲に畑を増やすより得です。',
                        '自動設備は建って初めて動き、費用は先に確保して完成時に精算されます。銅貨と水も同じように確保され、仲間が現場に到着して作業を終えてから実際に消費されるので、複数人が同じ銅貨を使う心配はありません。',
                    ]),
                    ('s4', '五つの段階を進める', [
                        '農場は小農園 → 家庭農場 → 機械化農庄 → 農業協同組合 → 農業集団の五段階で進みます。条件を満たすと仲間が農家に戻ってアップグレードし、費用は確保して完工時に精算されます。段階が上がるたびに新しい設備が解放され、散水設備や温室、収穫機庫、物流センター、そして最終的に本部と研究所まで揃います。',
                        '急いで段階を上げる必要はありません。まず収量と水を安定させ、発展パネルの条件を一つずつ満たしていきましょう。解放される自動設備が繰り返し作業を大幅に減らしてくれます。',
                    ]),
                    ('s5', '天気、季節、見落としがちな細節', [
                        'ゲーム内では 120 秒で一日、30 日で一季節となり、春夏秋冬が巡ります。季節ごとに晴れ雨雪があり、雨と融雪は自動で畑に水をやります。冬は雪が積もり、春に一番早く溶けます。上部バーに現在の季節と天気が表示されます。',
                        '撤去では費用の一部が返ります（建物 40%、畑 35%、自分で植えた樹木と装飾 40%）が、作り直しは必ず損なので配置は事前に考えましょう。ページがバックグラウンドでも作物・天気・設備は進み、戻ったときに最大 10 分まで遡って反映されます。進行状況は自動保存され、メインセーブが壊れてもバックアップから復元できます。',
                    ]),
                ],
                'relatedTitle': 'あわせて読む',
                'related': [('/ja/guide.html', 'フィールド図鑑'), ('/ja/blog.html', 'ブログに戻る'), ('/ja/', 'ホームに戻る')],
                'start': '二枚の畑と補助金から、少しずつ農場を育てていきましょう。',
                'play': 'ブラウザ版を開く', 'back': 'ブログに戻る',
            },
        },
    },
    {
        'slug': 'fishing',
        'date': '2026-12-11',
        'image': '/assets/fishing-cover.jpg',
        'paths': {'zh': 'zh-CN/blog-fishing.html', 'en': 'blog-fishing.html', 'ja': 'ja/blog-fishing.html'},
        'copy': {
            'zh': {
                'title': '农场里的捕鱼玩法：渔船码头、鱼肉市场与鱼群恢复 | SUPUZZ 田园',
                'desc': 'SUPUZZ 田园渔场捕鱼怎么玩？从开拓新区发现渔场、建 180 G 渔船码头、每航次带回 2 份鱼肉，到 140 G 鱼肉市场按 18 G/份出售，讲清鱼群恢复、自动捕鱼与加成规则。免费网页游戏，边读边玩。',
                'keywords': '捕鱼游戏,钓鱼游戏,农场捕鱼,渔船码头,鱼肉市场,网页捕鱼游戏,农场经营游戏,SUPUZZ 田园',
                'section': '玩法入门',
                'h1': '农场里的捕鱼玩法：渔船码头、鱼肉市场与鱼群恢复',
                'eyebrow': 'SUPUZZ GARDEN · 博客 / 玩法入门',
                'intro': '农场开拓到新的地方，有时会发现一片碧水渔场。水面不能种菜，但可以放船捕鱼，把鱼肉送到市场卖钱。这篇按真实流程写：怎么找到渔场、怎么建码头和市场、一趟能带回多少鱼、鱼群怎么恢复。',
                'cardTitle': '农场里的捕鱼玩法：渔船码头、鱼肉市场与鱼群恢复',
                'cardDesc': '开拓新区发现渔场，建码头派船出航，再把鱼肉送进市场。每航次 2 份、鱼群 20 秒恢复一尾，这套规则一次讲清。',
                'toc': '这篇聊什么',
                'imgAlt': 'SUPUZZ 田园渔场的湖面、岸边码头与停靠的渔船',
                'imgCaption': '渔场的水面不能种菜，但可以建码头、派船出航捕鱼。',
                'tldrTitle': '要点速览',
                'tldr': [
                    '渔场在开拓新区时随机出现，迷雾散开后才看得见，地貌由世界种子固定，不会因读档改变。',
                    '建渔船码头（180 G）后才能捕鱼，每片渔场一艘船，同一时间只安排一位伙伴出航。',
                    '每航次捕鱼动作 6 秒，另计往返路程，最多带回 2 份鱼肉；鱼群上限 12 尾，每 20 秒恢复 1 尾。',
                    '鱼肉市场（140 G）基础售价 18 G/份，仓库、物流与总部的全场加成同样适用于鱼肉。',
                ],
                'faqTitle': '常见问题',
                'faq': [
                    ('渔场在哪里找？', '新开拓的地区有机会出现碧水渔场，开拓完成、迷雾散开后才会看见。地貌由世界种子固定，刷新和读档都不会重抽。'),
                    ('怎么开始捕鱼？', '先在渔场岸边建渔船码头（180 G），才能安排伙伴下水捕鱼。每片渔场配一艘船，同一时间只用一位伙伴。'),
                    ('一趟能捕多少鱼？', '每航次捕鱼动作 6 秒，另计往返路程，最多带回 2 份鱼肉，返航抵达码头后才入库。'),
                    ('鱼肉怎么卖、多少钱？', '在岸边另建鱼肉市场（140 G），伙伴送到后出售全场鱼肉，基础售价 18 G/份；仓库、物流、总部的加成同样适用。'),
                    ('鱼会被捕光吗？', '鱼群上限 12 尾，每 20 秒恢复 1 尾；耗尽时等补充即可，离线最多补算 10 分钟。鱼肉库存和菜篮是分开的。'),
                ],
                'sections': [
                    ('s1', '先找到渔场，再把码头建起来', [
                        '渔场不是一开始就有，而是在开拓新区时有机会出现。开拓完成、迷雾散开后，你才会看见一片碧水渔场；它的地貌由世界种子固定，刷新和读档都不会变。渔场的水面不能开垦种菜，普通伙伴可以沿岸通行。',
                        '点击湖面、岸上空地或渔船码头，建造渔船码头（180 G）后才能安排下水捕鱼。每片渔场配一艘船，同一时间只用一位伙伴，出航、抄网捕鱼、返航卸货都由伙伴真实执行。',
                    ]),
                    ('s2', '一趟带回两份鱼肉', [
                        '每航次的捕鱼动作需要 6 秒，外加往返路程，最多带回 2 份鱼肉。鱼肉在返航抵达码头后才入库，不会提前结算。鱼群上限 12 尾，每 20 秒恢复 1 尾；耗尽时等它补充，离线最多补算 10 分钟。',
                        '出航、捕鱼、返航、出售任务和全部渔业库存都写进双存档，刷新后接着执行，每份鱼肉只结算一次。自动照料的伙伴会使用已有的船和市场捕鱼、出售，但不会自己花钱建码头或市场——这两处要你先建好。',
                    ]),
                    ('s3', '鱼肉市场：把鱼变成金币', [
                        '在渔场另一处岸上空地建鱼肉市场（140 G），伙伴送到后出售全场鱼肉，基础售价 18 G/份。仓库、物流与总部的全场销售加成同样适用于鱼肉，收入计入发展阶段的累计销售条件。鱼肉库存独立于菜篮，两边互不占用。',
                        '邻近渔场的伙伴在自动照料时会优先捕鱼；还没卖出的鱼肉攒到 12 份时，自动捕捞会暂停，避免库存无限堆积。想多赚一笔，记得先把仓库和后续的销售加成建起来。',
                    ]),
                    ('s4', '渔场和农场经营怎么配合', [
                        '捕鱼不替代种菜，而是多一条稳定的收入线。前期靠菜田回款，等开拓出渔场再补上码头和市场，两条线一起供发展升级的条件。鱼肉出售计入累计销售额，对推进五个发展阶段同样有用。',
                        '别把伙伴全调去捕鱼：菜田、浇水和施工也需要人。让自动照料的伙伴就近捕鱼，自己保留调度空间，农场和渔场才能一起往前走。',
                    ]),
                ],
                'relatedTitle': '继续读',
                'related': [('/blog-farming-start.html', '种田新手怎么开局'), ('/guide.html', '田园图鉴'), ('/blog.html', '返回博客')],
                'start': '开拓到一片渔场，建好码头，让伙伴把第一船鱼带回来。',
                'play': '打开网页版', 'back': '返回博客',
            },
            'en': {
                'title': 'Fishing in a Farm Game: Boat Dock, Fish Market and Stock Recovery | SUPUZZ Garden',
                'desc': 'How does fishing work in SUPUZZ Garden? Find a fishery, build the 180 G boat dock, bring back 2 fish per trip and sell at 18 G each from a 140 G fish market — including stock recovery and auto-fishing. Free browser game.',
                'keywords': 'fishing game,farming and fishing,boat dock,fish market,fishery,free browser game,SUPUZZ Garden,how to fish',
                'section': 'Getting started',
                'h1': 'Fishing in a farm game: boat dock, fish market and stock recovery',
                'eyebrow': 'SUPUZZ GARDEN · Blog / Getting started',
                'intro': 'Expand the farm far enough and you may find a clear-water fishery. You cannot plant on the water, but you can launch a boat and sell the catch. This guide follows the real flow: finding the fishery, building the dock and market, how much a trip brings back and how the stock recovers.',
                'cardTitle': 'Fishing in a farm game: boat dock, fish market and stock recovery',
                'cardDesc': 'Find a fishery, build a dock and send the boat out, then sell the catch at the market. Two fish per trip and a new fish every 20 seconds, explained.',
                'toc': 'In this article',
                'imgAlt': 'The lake, shoreline dock and moored boat at a SUPUZZ Garden fishery',
                'imgCaption': 'A fishery cannot be planted, but you can build a dock and send a boat out to fish.',
                'tldrTitle': 'Key takeaways',
                'tldr': [
                    'Fisheries appear while expanding to new land and only show once the fog lifts; terrain is fixed by the world seed and survives reloads.',
                    'Build a boat dock (180 G) before you can fish; each fishery has one boat and only one helper at a time.',
                    'Each trip takes 6 seconds of fishing plus travel and brings back at most 2 fish; stock caps at 12 and recovers one every 20 seconds.',
                    'A fish market (140 G) sells fish at 18 G each, and barn, logistics and headquarters bonuses apply to fish too.',
                ],
                'faqTitle': 'Frequently asked questions',
                'faq': [
                    ('Where do I find a fishery?', 'Newly expanded areas may contain a clear-water fishery, visible only after the fog lifts. The terrain is fixed by the world seed, so refreshing or reloading will not reroll it.'),
                    ('How do I start fishing?', 'Build a boat dock (180 G) on the shore first, then assign a helper to fish. Each fishery has one boat and one helper at a time.'),
                    ('How much does a trip bring back?', 'Each trip takes 6 seconds of fishing plus travel and brings back at most 2 fish, added to storage only after the boat returns to the dock.'),
                    ('How do I sell fish and for how much?', 'Build a fish market (140 G) elsewhere on the shore; a helper sells the fish at 18 G each. Barn, logistics and headquarters bonuses apply as well.'),
                    ('Can I run out of fish?', 'Stock caps at 12 and recovers one every 20 seconds; wait when it empties, with up to 10 minutes of offline catch-up. Fish storage is separate from the crop basket.'),
                ],
                'sections': [
                    ('s1', 'Find the fishery and build the dock', [
                        'A fishery is not there from the start. It can appear when you expand to a new area, and only becomes visible after the fog lifts as a stretch of clear water. Its terrain is fixed by the world seed, so it stays the same across refreshes and reloads. You cannot farm the water, but helpers can walk along the shore.',
                        'Click the lake, an empty shore tile or the boat dock to build a boat dock (180 G), which unlocks fishing. Each fishery has one boat and one helper at a time. Casting off, netting fish, returning and unloading are all carried out by the helper.',
                    ]),
                    ('s2', 'Two fish per trip', [
                        'Each trip takes 6 seconds of fishing plus travel time and brings back at most 2 fish. Fish enter storage only after the boat reaches the dock, never in advance. Stock caps at 12 and recovers one every 20 seconds; when it runs out, wait for it to replenish, with up to 10 minutes of offline catch-up.',
                        'Trips, fishing, returns, selling and all fish stock are saved in the double save, so a refresh continues where you left off and each fish is counted once. Auto-care helpers will use an existing boat and market to fish and sell, but they will not spend coin building a dock or market — build those first.',
                    ]),
                    ('s3', 'The fish market: turning fish into coin', [
                        'Build a fish market (140 G) on another shore tile; a helper sells all fish there at a base 18 G each. Barn, logistics and headquarters sales bonuses apply to fish as well, and the income counts toward cumulative sales for development stages. Fish storage is independent of the crop basket.',
                        'Helpers with auto-care near a fishery prioritise fishing; when unsold fish reaches 12, auto-fishing pauses to avoid endless stockpiling. To earn more, build the barn and later sales bonuses first.',
                    ]),
                    ('s4', 'How fishing fits with the farm', [
                        'Fishing does not replace farming; it adds a steady second income. Early on the fields pay the bills, and once you expand into a fishery you add the dock and market for a second line feeding the same upgrade conditions. Selling fish counts toward cumulative sales, helping push through the five stages.',
                        'Do not send every helper fishing: fields, watering and construction need people too. Let auto-care helpers fish nearby and keep some room to direct them yourself, so the farm and fishery grow together.',
                    ]),
                ],
                'relatedTitle': 'Keep reading',
                'related': [('/en/blog-farming-start.html', 'How to start a farm'), ('/en/guide.html', 'Field guide'), ('/en/blog.html', 'Back to the blog')],
                'start': 'Expand into a fishery, build the dock and bring back the first boatload.',
                'play': 'Play now', 'back': 'Back to the blog',
            },
            'ja': {
                'title': '農場ゲームの魚釣り：船小屋、魚市場、魚群の回復 | SUPUZZ ガーデン',
                'desc': 'SUPUZZ ガーデンの漁場での魚釣りを解説。新区画で漁場を見つけ、180 G の船小屋を建て、一回 2 匹を持ち帰り、140 G の魚市場で 18 G/匹で売る。魚群の回復と自動漁労のルールまで。無料ブラウザゲーム。',
                'keywords': '魚釣りゲーム,農場 魚釣り,船小屋,魚市場,漁場,ブラウザゲーム,SUPUZZ ガーデン,釣り',
                'section': '遊び方入門',
                'h1': '農場ゲームの魚釣り：船小屋、魚市場、魚群の回復',
                'eyebrow': 'SUPUZZ GARDEN · ブログ / 遊び方入門',
                'intro': '農場を広げていくと、澄んだ水の漁場に出会うことがあります。水面には畑を作れませんが、船を出して魚を売れます。この記事は実際の流れに沿って、漁場の見つけ方、船小屋と魚市場の建て方、一回の漁獲量、魚群の回復を説明します。',
                'cardTitle': '農場ゲームの魚釣り：船小屋、魚市場、魚群の回復',
                'cardDesc': '漁場を見つけ、船小屋を建てて出航し、魚市場で売る。一回 2 匹、20 秒ごとに一匹回復するルールをまとめました。',
                'toc': 'この記事の内容',
                'imgAlt': 'SUPUZZ ガーデンの漁場、岸の船小屋と停泊した漁船',
                'imgCaption': '漁場の水面には畑を作れませんが、船小屋を建てて漁に出られます。',
                'tldrTitle': 'この記事のポイント',
                'tldr': [
                    '漁場は新区画の開拓時に現れ、霧が晴れて初めて見えます。地形はワールドシードで固定され、読み込みでも変わりません。',
                    '船小屋（180 G）を建てて初めて漁ができます。漁場ごとに船は一艘、同時に出る仲間は一人だけです。',
                    '一回の漁労は 6 秒と往復時間で、最大 2 匹を持ち帰ります。魚群は上限 12 匹、20 秒ごとに一匹回復します。',
                    '魚市場（140 G）では一匹 18 G で売却。納屋・物流・本部の全場ボーナスも魚に適用されます。',
                ],
                'faqTitle': 'よくある質問',
                'faq': [
                    ('漁場はどこで見つかりますか？', '新しく開拓した地域に澄んだ水の漁場が現れることがあり、開拓完了と霧が晴れて初めて見えます。地形はワールドシードで固定され、更新や読み込みでも作り直されません。'),
                    ('漁を始めるには？', 'まず岸に船小屋（180 G）を建て、仲間に漁を割り当てます。漁場ごとに船は一艘、同時に出る仲間は一人だけです。'),
                    ('一回で何匹とれますか？', '一回の漁労は 6 秒と往復時間で、最大 2 匹を持ち帰ります。船が小屋に戻って初めて在庫に入ります。'),
                    ('魚はどう売りますか？いくらですか？', '岸の別の場所に魚市場（140 G）を建てると、仲間が魚を一匹 18 G で売ります。納屋・物流・本部のボーナスも適用されます。'),
                    ('魚がいなくなりますか？', '魚群は上限 12 匹で 20 秒ごとに一匹回復します。空になったら回復を待ち、オフラインは最大 10 分まで遡ります。魚の在庫は菜籠とは別です。'),
                ],
                'sections': [
                    ('s1', '漁場を見つけ、船小屋を建てる', [
                        '漁場は最初からあるわけではありません。新しい地域を開拓したときに現れることがあり、霧が晴れて初めて澄んだ水面として見えます。地形はワールドシードで固定され、更新や読み込みでも変わりません。水面には畑を作れず、仲間は岸沿いに歩けます。',
                        '湖面、岸の空き地、船小屋をクリックして船小屋（180 G）を建てると漁ができるようになります。漁場ごとに船は一艘、同時に出る仲間は一人だけ。出航、網での漁、帰航、荷下ろしはすべて仲間が実際に行います。',
                    ]),
                    ('s2', '一回に二匹を持ち帰る', [
                        '一回の漁労は 6 秒と往復時間がかかり、最大 2 匹を持ち帰ります。魚は船が小屋に戻って初めて在庫に入り、それ以前に精算されることはありません。魚群は上限 12 匹、20 秒ごとに一匹回復し、尽きたら回復を待ちます。オフラインは最大 10 分まで遡って反映されます。',
                        '出航・漁労・帰航・販売と魚の在庫はすべてセーブに書き込まれ、更新後も続きから再開でき、一匹ずつ一度だけ精算されます。自動世話の仲間は既存の船と市場を使って漁と販売をしますが、船小屋や魚市場を自分で建てることはありません。先に建てておきましょう。',
                    ]),
                    ('s3', '魚市場：魚を銅貨に変える', [
                        '岸の別の空き地に魚市場（140 G）を建てると、仲間がそこで魚を一匹 18 G で売ります。納屋・物流・本部の販売ボーナスも魚に適用され、収入は段階解放の累計販売条件に数えられます。魚の在庫は菜籠とは独立しており、互いに影響しません。',
                        '漁場の近くの仲間は自動世話で漁を優先します。未販売の魚が 12 匹たまると自動漁労は一旦止まり、在庫が際限なく増えるのを防ぎます。もっと稼ぐなら、先に納屋とその後の販売ボーナスを揃えましょう。',
                    ]),
                    ('s4', '漁場と農場経営の両立', [
                        '漁は畑の代わりではなく、もう一つの安定した収入です。序盤は畑で回収し、漁場が見つかったら船小屋と市場を足して、二本の収入で段階解放の条件を満たします。魚の売却も累計販売に数えられるので、五段階を進めるのに役立ちます。',
                        '仲間を全員漁に回さないでください。畑の世話や水やり、施工にも人手が必要です。自動世話の仲間に近くの漁を任せ、自分は割り当ての余裕を残すと、農場と漁場が一緒に育ちます。',
                    ]),
                ],
                'relatedTitle': 'あわせて読む',
                'related': [('/ja/blog-farming-start.html', '農場のはじめ方'), ('/ja/guide.html', 'フィールド図鑑'), ('/ja/blog.html', 'ブログに戻る')],
                'start': '漁場を開拓し、船小屋を建てて、最初の漁を迎えましょう。',
                'play': 'ブラウザ版を開く', 'back': 'ブログに戻る',
            },
        },
    },
    {
        'slug': 'coral-reef',
        'date': '2026-12-09',
        'image': '/assets/coral-reef-cover.jpg',
        'paths': {'zh': 'zh-CN/blog-coral-reef.html', 'en': 'blog-coral-reef.html', 'ja': 'ja/blog-coral-reef.html'},
        'copy': {
            'zh': {
                'title': '珊瑚海底世界搭建攻略：珊瑚种植与各种鱼的放置 | SUPUZZ 田园',
                'desc': '珊瑚海底世界怎么搭？从珊瑚种植、约 10 分钟长成 4×4 礁盘、四个生长阶段，到小丑鱼、河豚、魔鬼鱼、水母的放置规则与环境分金币产出，一篇讲清 SUPUZZ 田园的海底建造顺序。',
                'keywords': '珊瑚海底世界,珊瑚礁搭建,珊瑚种植,小丑鱼放置,魔鬼鱼,水母,农场游戏攻略,SUPUZZ 田园,免费网页游戏',
                'section': '建造笔记',
                'h1': '如何搭建珊瑚海底世界，还有各种鱼',
                'eyebrow': 'SUPUZZ GARDEN · 博客 / 建造笔记',
                'intro': '海底最热闹的时候，往往是珊瑚先长起来，鱼才慢慢有了去处。这篇按实际搭建顺序写：先选水域、种珊瑚，再把各种海洋生物放进它们该待的位置。',
                'cardTitle': '如何搭建珊瑚海底世界，还有各种鱼',
                'cardDesc': '从第一片珊瑚群开始，摆好鹿角珊瑚、海扇和管状海绵，再让小丑鱼、魔鬼鱼、水母各就各位。照着这套顺序，在农场里搭出一片会生长的海底世界。',
                'toc': '这篇聊什么',
                'imgAlt': 'SUPUZZ 田园里长成的白色与淡紫色珊瑚礁，小丑鱼与黄尾鱼在礁石上方游动',
                'imgCaption': '长成后的珊瑚礁与鱼群：先有礁，鱼才有去处。',
                'tldrTitle': '要点速览',
                'tldr': [
                    '珊瑚群水里和岸上都能种，约 10 分钟长成 4×4 的礁盘；想让鱼住进来，先留出一片水面。',
                    '四个生长阶段是微光、涌动、繁茂、璀璨；珊瑚只长自己这一片，不会自行繁殖，想要更多就再种一片。',
                    '海洋生物只能放在珊瑚礁附近水域，按活动高度分层，留出开阔水面比塞满每个角落更好看。',
                    '附近的树木、水面、装饰和菜田抬高环境分，每几秒结算一次金币收入。',
                ],
                'faqTitle': '常见问题',
                'faq': [
                    ('珊瑚要多久才能长成礁？', '刚种下时只是一小丛，约 10 分钟长成 4×4 的珊瑚礁，中间会依次经过微光、涌动、繁茂、璀璨四个阶段。'),
                    ('珊瑚会自己长出新的一片吗？', '不会。珊瑚群只在原地长大，想要更多就在旁边自己再种；旧存档里此前长出来的珊瑚群会保留。'),
                    ('鱼放不进去怎么办？', '海洋生物只能放在珊瑚礁附近的水域，最常见的原因是附近还没有成熟的珊瑚礁；陆地宠物也不能放进珊瑚影响的浅海。'),
                    ('有哪些海洋生物可以放？', '小丑鱼、苏梅鱼、白鲳鱼、章鱼、河豚、魔鬼鱼和水母，都收在宠物栏的「海洋生物」分组里，按类别挑最快。'),
                    ('珊瑚除了好看还有什么用？', '附近的树木、水面、装饰和菜田越多，环境分越高，每几秒会结算一次金币收入；先在旁边补树和水面收益最明显。'),
                ],
                'sections': [
                    ('s1', '先选一片水域，把珊瑚种下去', [
                        '海底珊瑚群水里和岸上都能种，但如果你想让鱼群也住进来，就要先把一片水面留出来。珊瑚群由鹿角珊瑚、海扇、管状海绵、脑珊瑚和海葵组成；每一群的配色和构成都不太一样，刚种下时只是一小丛，约 10 分钟长成 4×4 的珊瑚礁。',
                        '先种两三片，观察它们各自长成什么样子，再决定哪里补、哪里留空。比一上来就铺满更容易看出层次。',
                    ]),
                    ('s2', '让珊瑚长成礁：四个生长阶段', [
                        '珊瑚会依次经过微光、涌动、繁茂、璀璨四个阶段。它只在原地长大，不会向附近繁殖出新的珊瑚群，所以礁盘能铺多大，取决于你自己种了几片。',
                        '想铺满一片海就自己多插几片，注意留出间距。间距留得好，成熟的礁盘之间才有层次，也不会挤成一团。',
                    ]),
                    ('s3', '环境越好，金币越多', [
                        '珊瑚不是纯摆设。附近的树木、水面、装饰和菜田越多，环境分越高，每几秒就会结算一次金币收入。想提高产出，先补树和水面，再添装饰与菜田；右侧面板能看到环境分、生长进度和累计产出。',
                        '同一片海域的珊瑚使用邻近色、底座是海水蓝，不需要刻意混搭，整体反而更像真实的礁盘。',
                    ]),
                    ('s4', '把鱼请进来：谁住珊瑚礁、谁在浅海', [
                        '海洋生物只能放在珊瑚礁附近的水域，陆地宠物不能放进珊瑚影响的浅海。小丑鱼在礁石上方来回游，苏梅鱼拖着黄色长背鳍缓慢巡游，白鲳鱼贴着水面成群移动；章鱼沿礁石边缘浮游，河豚带着短刺在浅海里慢慢摆鳍，魔鬼鱼像水下风筝一样扇动胸鳍滑翔，水母则半透明地漂着、轻轻收缩触手。',
                        '这些海洋生物都收在宠物栏的「海洋生物」分组里，按类别挑比逐个翻找快得多。',
                    ]),
                    ('s5', '按层次布置，留出鱼游动的空间', [
                        '把长成的大珊瑚群当作骨架，高低错落摆开；海扇和管状海绵填在空隙里，让礁盘看起来密而不乱。鱼按活动高度分层：白鲳鱼贴近水面，魔鬼鱼在中层，小丑鱼和苏梅鱼绕着礁石上方，章鱼贴边缘，水母慢慢浮着。',
                        '同种海洋生物会成群游动，所以留出一片开阔水域，比把鱼塞满每个角落更好看。',
                    ]),
                    ('s6', '几个容易踩的坑', [
                        '鱼放不进去，通常是附近还没有成熟的珊瑚礁；珊瑚不会自己变多，想扩大礁盘就自己再种；金币产出偏低，就回头补环境分。',
                        '手机上如果掉帧，画面会自动逐级降低分辨率，流畅后再慢慢提回来。缩放太小会被自动抬高，不用担心视角卡在过近的位置。',
                    ]),
                ],
                'relatedTitle': '继续读',
                'related': [('/guide.html', '田园图鉴'), ('/blog.html', '返回博客'), ('/', '回到首页')],
                'start': '从第一片珊瑚群开始，让鱼群自己搬进来。',
                'play': '打开网页版', 'back': '返回博客',
            },
            'en': {
                'title': 'How to Build a Coral Reef & Place Fish: A Farming Game Guide | SUPUZZ Garden',
                'desc': 'How to build an undersea coral world in SUPUZZ Garden: plant coral, grow a 4x4 reef in about 10 minutes, understand the four growth stages, then place clownfish, pufferfish, manta rays and jellyfish.',
                'keywords': 'coral reef guide,how to build a coral reef,undersea world,clownfish,manta ray,jellyfish,farming game,SUPUZZ Garden,free browser game',
                'section': 'Build notes',
                'h1': 'How to build an undersea coral world — and fill it with fish',
                'eyebrow': 'SUPUZZ GARDEN · Blog / Build notes',
                'intro': 'The liveliest part of the sea is usually the part where the coral grows first and the fish arrive later. This guide follows that same order: pick the water, plant the reef, then place each marine creature where it belongs.',
                'cardTitle': 'How to build an undersea coral world — and fill it with fish',
                'cardDesc': 'Start with one coral cluster, place staghorn coral, sea fans and tube sponges, then give clownfish, manta rays and jellyfish somewhere to swim. Follow this order to grow a reef in your farm.',
                'toc': 'In this article',
                'imgAlt': 'A grown coral reef in SUPUZZ Garden with white and pale purple coral and fish swimming above it',
                'imgCaption': 'A grown reef with fish: the coral comes first, then the fish arrive.',
                'tldrTitle': 'Key takeaways',
                'tldr': [
                    'Coral clusters can be planted in water or on land, and grow into a 4x4 reef in about 10 minutes. Leave open water first if you want fish to move in.',
                    'Four growth stages — Glimmer, Surge, Lush and Radiant. Coral only grows in place and never spreads on its own, so plant another cluster for a wider reef.',
                    'Marine creatures only go in water near a reef. Layer them by depth and keep some open water instead of filling every corner.',
                    'Nearby trees, water, decorations and crops raise the environment score, which pays out coins every few seconds.',
                ],
                'faqTitle': 'Frequently asked questions',
                'faq': [
                    ('How long does coral take to grow into a reef?', 'It starts as a small clump and grows into a 4x4 reef in about 10 minutes, passing through four stages: Glimmer, Surge, Lush and Radiant.'),
                    ('Does coral spread on its own?', 'No. A cluster just grows in place; plant another one nearby if you want a wider reef. Clusters that grew from older saves stay where they are.'),
                    ('Why can’t I place a fish?', 'Marine creatures can only be placed in water near a coral reef — most often there is no mature reef nearby yet. Land pets cannot go into shallows affected by coral either.'),
                    ('Which marine creatures can I place?', 'Clownfish, sumei fish, pomfret, octopuses, pufferfish, manta rays and jellyfish. All of them live in the “Marine life” group of the pet panel.'),
                    ('Does coral do anything besides look nice?', 'The more trees, water, decorations and crops nearby, the higher the environment score, and coins are paid out every few seconds. Adding trees and water first gives the clearest boost.'),
                ],
                'sections': [
                    ('s1', 'Pick a stretch of water, then plant the coral', [
                        'Undersea coral clusters can be planted both in water and on land, but if you want fish to move in, leave a stretch of water free first. Each cluster is made of staghorn coral, sea fans, tube sponges, brain coral and anemones. Every one has a slightly different palette and mix; it starts as a small clump and grows into a 4×4 reef in about 10 minutes.',
                        'Plant two or three clusters first and see how each one turns out before deciding where to add more and where to leave open water. It makes the final layout much easier to read.',
                    ]),
                    ('s2', 'From glimmer to radiant: four growth stages', [
                        'Coral moves through four stages: Glimmer, Surge, Lush and Radiant. It only grows in place — it never spreads into new clusters, so how wide your reef gets depends on how many you plant.',
                        'If you want a wide reef, plant more clusters yourself and leave a gap between them. Spacing is what makes a grown reef read as layers instead of one crowded patch.',
                    ]),
                    ('s3', 'Better surroundings, more coins', [
                        'Coral is more than decoration. Trees, water, decorations and crops nearby all raise the environment score, and coins are paid out every few seconds. To improve income, add trees and water first, then decorations and fields. The side panel shows the environment score, growth progress and total earnings.',
                        'Coral in the same area uses neighbouring colours and a deep sea-blue base. You do not need to mix colours on purpose; the reef looks more natural when it stays in one family.',
                    ]),
                    ('s4', 'Move the fish in: reef dwellers and shallow-water roamers', [
                        'Marine creatures can only be placed in water near a coral reef, and land pets cannot go into shallows affected by coral. Clownfish swim back and forth above the reef, sumei fish drift slowly with long yellow dorsal fins, and pomfret travel in silver groups near the surface. Octopuses float along the reef edge, pufferfish patrol the shallows with short spines, manta rays glide on wide wings, and jellyfish pulse gently as they drift.',
                        'All of them live in the “Marine life” group of the pet panel, so pick from that group instead of scrolling through every pet.',
                    ]),
                    ('s5', 'Layer the scene and leave room to swim', [
                        'Treat the grown coral clusters as a skeleton with uneven heights, and fill the gaps with sea fans and tube sponges so the reef looks dense without turning messy. Layer the fish by depth: pomfret near the surface, manta rays in the middle, clownfish and sumei just above the reef, octopuses along the edge, jellyfish drifting slowly.',
                        'Fish of the same species swim together, so a patch of open water looks better than crowding every corner with fish.',
                    ]),
                    ('s6', 'A few snags worth knowing', [
                        'If a fish cannot be placed, there is probably no mature reef nearby. Coral does not multiply by itself, so plant another cluster if you want a wider reef. Low coin income usually means the environment score needs another boost.',
                        'On a phone, the view steps down in resolution when frames drop and climbs back when things settle. If the zoom becomes too small, the game lifts it automatically.',
                    ]),
                ],
                'relatedTitle': 'Keep reading',
                'related': [('/en/guide.html', 'Field guide'), ('/en/blog.html', 'Back to the blog'), ('/en/', 'Back to home')],
                'start': 'Plant the first coral cluster and let the fish find their way in.',
                'play': 'Play now', 'back': 'Back to the blog',
            },
            'ja': {
                'title': 'サンゴ礁の海底世界のつくり方：サンゴの植え方と魚の配置ガイド | SUPUZZ ガーデン',
                'desc': 'SUPUZZ ガーデンでサンゴの海底世界をつくる方法。サンゴの植え方、約 10 分で育つ 4×4 の礁、四段階の成長、クマノミやフグ、マンタ、クラゲの配置ルールと環境スコアを順に解説します。',
                'keywords': 'サンゴ礁,海底世界,サンゴ 育て方,サンゴ 植え方,クマノミ,マンタ,クラゲ,農場ゲーム,SUPUZZ ガーデン,ブラウザゲーム',
                'section': '建造ノート',
                'h1': 'サンゴの海底世界をつくる：サンゴとさまざまな魚の配置',
                'eyebrow': 'SUPUZZ GARDEN · ブログ / 建造ノート',
                'intro': '海底がいちばん賑やかになるのは、サンゴが先に育ち、あとから魚が集まってきたときです。この記事も同じ順番で書きます。水面を選び、サンゴを植え、それから海洋生物をそれぞれの場所へ配置します。',
                'cardTitle': 'サンゴの海底世界をつくる：サンゴとさまざまな魚の配置',
                'cardDesc': '最初のサンゴ群から始めて、鹿角サンゴやウチワサンゴ、管状スポンジを並べ、クマノミやマンタ、クラゲの居場所を決める。その順番で、育つ海底世界を農場につくれます。',
                'toc': 'この記事の内容',
                'imgAlt': 'SUPUZZ ガーデンで育った白と淡い紫のサンゴ礁と、その上を泳ぐ魚たち',
                'imgCaption': '育ったサンゴ礁と魚の群れ。まず礁があり、あとから魚が集まる。',
                'tldrTitle': 'この記事のポイント',
                'tldr': [
                    'サンゴ群は水中にも岸にも植えられ、約 10 分で 4×4 の礁に育ちます。魚にも住んでもらうなら、先に水面を空けておきましょう。',
                    '成長は「きらめき」「うねり」「繁茂」「燦然」の四段階。サンゴはその場で育つだけで、勝手に増えることはありません。増やしたいときは自分でもう一群植えましょう。',
                    '海洋生物はサンゴ礁の近くの水域にだけ置けます。高さで層に分け、隅々まで埋めるより開けた水面を残すときれいです。',
                    '近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。',
                ],
                'faqTitle': 'よくある質問',
                'faq': [
                    ('サンゴが礁に育つまでどのくらい？', '植えたばかりは小さな塊で、約 10 分で 4×4 のサンゴ礁になります。「きらめき」「うねり」「繁茂」「燦然」の四段階を順にたどります。'),
                    ('サンゴは勝手に増えますか？', 'いいえ。その場で育つだけで、新しい群れはできません。広げたいときは近くにもう一群植えてください。以前のセーブで増えていたサンゴはそのまま残ります。'),
                    ('魚が置けないときは？', '海洋生物はサンゴ礁の近くの水域にだけ置けます。多くは近くに成熟した礁がないためです。陸のペットはサンゴの影響がある浅海には入れません。'),
                    ('どんな海洋生物が置けますか？', 'クマノミ、スメイフィッシュ、白鯧、タコ、フグ、マンタ、クラゲです。いずれもペット欄の「海洋生物」グループに入っています。'),
                    ('サンゴは見た目以外に役に立ちますか？', '近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。まず木と水面を補うと効果がはっきりします。'),
                ],
                'sections': [
                    ('s1', '水面を選び、サンゴを植える', [
                        '海底のサンゴ群は水中にも岸にも植えられますが、魚にも住んでもらうなら、まず水面を少し空けておきましょう。サンゴ群は鹿角サンゴ、ウチワサンゴ、管状スポンジ、脳サンゴ、イソギンチャクで構成され、群れごとに色や組み合わせが違います。植えたばかりの小さな塊が、約 10 分で 4×4 のサンゴ礁に育ちます。',
                        '最初は二三群だけ植えて、それぞれどう育つか見てから、足す場所と空ける場所を決めると、層がつくりやすくなります。',
                    ]),
                    ('s2', 'きらめきから燦然へ：四段階の成長', [
                        'サンゴは「きらめき」「うねり」「繁茂」「燦然」の四段階をたどります。育つのはその場だけで、周囲に新しいサンゴ群を殖やすことはありません。礁の広さは、自分で何群植えたかで決まります。',
                        '広い礁にしたいときは、間隔を空けながら自分で追加で植えましょう。間隔があるほうが、育ったときに層として見えます。',
                    ]),
                    ('s3', '環境がよいほどコインが増える', [
                        'サンゴは観賞用だけではありません。近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。収入を上げたいなら、まず木と水面を補い、その次に装飾と畑を足します。右側のパネルで環境スコア、成長度、累計収入を確認できます。',
                        '同じ海域のサンゴは近い色合いと深い青色の土台でまとまっています。無理に色を混ぜなくても、礁らしい落ち着いた見た目になります。',
                    ]),
                    ('s4', '魚を迎える：礁に住む者、浅海を巡る者', [
                        '海洋生物はサンゴ礁の近くの水域にだけ置けます。陸のペットはサンゴの影響がある浅海には入れません。クマノミは礁の上を往復し、スメイフィッシュは黄色い長い背びれでゆっくり巡り、白鯧は銀白色の群れで水面近くを移動します。タコは礁の縁を漂い、フグは短い棘をもって浅海を泳ぎ、マンタは広い翼で滑るように泳ぎ、クラゲは半透明の傘を軽く収縮させながら浮かびます。',
                        'いずれもペット欄の「海洋生物」グループに入っているので、そこから選ぶと探す時間を減らせます。',
                    ]),
                    ('s5', '層にして配置し、泳ぐ余白をつくる', [
                        '育った大きなサンゴ群を高さの違う骨格として並べ、隙間にウチワサンゴや管状スポンジを入れると、密でもごちゃつかない礁になります。魚は高さで分けましょう。白鯧は水面近く、マンタは中段、クマノミとスメイフィッシュは礁の上、タコは縁、クラゲはゆっくり浮かせます。',
                        '同じ種類の海洋生物は群れで泳ぐので、隅々まで魚で埋めるより、開けた水域を残したほうが絵になります。',
                    ]),
                    ('s6', 'つまずきやすいポイント', [
                        '魚が置けないときは、近くに成熟したサンゴ礁がないことが多いです。サンゴは勝手に増えないので、礁を広げたいときは自分でもう一群植えましょう。コインが増えないときは環境スコアを見直しましょう。',
                        'スマホでフレームが落ちると解像度が段階的に下がり、安定すると徐々に戻ります。ズームが小さくなりすぎても、ゲーム側が自動で引き上げます。',
                    ]),
                ],
                'relatedTitle': 'あわせて読む',
                'related': [('/ja/guide.html', 'フィールド図鑑'), ('/ja/blog.html', 'ブログに戻る'), ('/ja/', 'ホームに戻る')],
                'start': '最初のサンゴ群を植えて、魚が集まるのを待ってみましょう。',
                'play': 'ブラウザ版を開く', 'back': 'ブログに戻る',
            },
        },
    },
]

ALT = {'zh-CN': ['ja', 'en'], 'en': ['zh-CN', 'ja'], 'ja': ['zh-CN', 'en']}
ALT_LOCALE = {'zh-CN': 'zh_CN', 'en': 'en_US', 'ja': 'ja_JP'}
PLAY_LANG = {'zh': 'zh-CN', 'en': 'en', 'ja': 'ja'}
LANG_CODE = {'zh': 'zh-CN', 'en': 'en', 'ja': 'ja'}


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;')
             .replace('>', '&gt;').replace('"', '&quot;'))


def word_count(a):
    text = a['intro'] + ''.join(p for _, _, ps in a['sections'] for p in ps)
    text += ''.join(a['tldr']) + ''.join(q + ans for q, ans in a['faq'])
    if re.search(r'[A-Za-z]', text[:200]):
        return len(re.findall(r"[A-Za-z0-9']+", text))
    return len(re.sub(r'\s+', '', text))


def article_url(art, key):
    return SITE + '/' + art['paths'][key]


def localize_related(key, links):
    prefix = {'zh': '/zh-CN', 'en': '', 'ja': '/ja'}[key]
    localized = []
    for href, label in links:
        if href.startswith('/'):
            for old in ('/en', '/ja', '/zh-CN'):
                if href == old or href.startswith(old + '/'):
                    href = href[len(old):] or '/'
                    break
            if href == '/':
                href = prefix + '/' if prefix else '/'
            elif prefix:
                href = prefix + href
        localized.append((href, label))
    return localized


def head(cfg, key, page, url, title, desc, art=None):
    lang = cfg['htmlLang']
    d = INDEX[key] if page == 'index' else art['copy'][key]
    keywords = d['keywords']
    img = (SITE + art['image']) if art else (SITE + INDEX.get('image', '/assets/farming-start-cover.jpg'))
    img_alt = (art['copy'][key]['imgAlt'] if art else INDEX[key]['ogAlt'])
    image_path = art['image'] if art else INDEX.get('image', '/assets/farming-start-cover.jpg')
    date = art['date'] if art else LATEST_DATE

    alternates = ''.join(
        f'  <link rel="alternate" hreflang="{LANG_CODE[c]}" href="{SITE}/{art["paths"][c]}">\n'
        for c in ('zh', 'en', 'ja')
    ) if art else ''.join(
        f'  <link rel="alternate" hreflang="{LANG_CODE[c]}" href="{SITE}/{L[c]["blogPath"].lstrip("/")}">\n'
        for c in ('zh', 'en', 'ja')
    )
    og_alts = ''.join(f'  <meta property="og:locale:alternate" content="{ALT_LOCALE[c]}">\n'
                      for c in ALT[lang])
    xdefault = (art['paths']['en'] if art else 'blog.html')
    og_type = 'article' if page == 'article' else 'website'
    tags = ''.join(f'  <meta property="article:tag" content="{esc(t.strip())}">\n'
                   for t in keywords.split(','))
    article_meta = (
        f'  <meta property="article:published_time" content="{date}T00:00:00Z">\n'
        f'  <meta property="article:modified_time" content="{date}T00:00:00Z">\n'
        f'  <meta property="article:section" content="{esc(d["section"])}">\n' + tags
    ) if page == 'article' else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
{GTM_HEAD}
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="max-image-preview:large">
  <meta name="theme-color" content="#fff8e8">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="author" content="SUPUZZ">
  <meta name="keywords" content="{esc(keywords)}">
  <link rel="canonical" href="{url}">
{alternates}  <link rel="alternate" hreflang="x-default" href="{SITE}/{xdefault}">
  <link rel="alternate" type="application/atom+xml" href="{FEED_URL}" title="{esc(cfg['feedTitle'])}">
  <meta property="og:locale" content="{cfg['locale']}">
{og_alts}  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="{esc(cfg['site'])}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{esc(img_alt)}">
{article_meta}  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{img}">
  <meta name="twitter:image:alt" content="{esc(img_alt)}">
  <link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="/assets/icon.svg" type="image/svg+xml" sizes="any">
  <link rel="icon" href="/assets/favicon-16x16.png" type="image/png" sizes="16x16">
  <link rel="icon" href="/assets/favicon-32x32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="icon" type="image/png" sizes="64x64" href="/assets/icon-light.png" media="(prefers-color-scheme: light)">
  <link rel="icon" type="image/png" sizes="64x64" href="/assets/icon-dark.png" media="(prefers-color-scheme: dark)">
  <link rel="manifest" href="{cfg['homePath'].rstrip('/')}/manifest.json">
  <link rel="preconnect" href="https://game.supuzz.cn" crossorigin>
  <link rel="stylesheet" href="/site.css">
  <link rel="stylesheet" href="/stories.css">
  <script defer src="/analytics.js"></script>
  <script defer src="/site-chrome.js"></script>
  <script defer src="/site.js"></script>
  <script type="application/ld+json">{json.dumps(ld_graph(cfg, key, page, url, title, desc, art, image_path), ensure_ascii=False)}</script>
  <link rel="stylesheet" href="/comic.css">
</head>
<body>
{GTM_BODY}
  <a class="skip" href="#main">{'Skip to content' if lang == 'en' else '本文へスキップ' if lang == 'ja' else '跳到正文'}</a>
'''


def chrome_cfg(cfg):
    return {
        '首页': '<a href="/zh-CN/">首页</a><a href="/zh-CN/blog.html">博客</a><a href="/zh-CN/guide.html">田园图鉴</a><a href="/zh-CN/changelog.html">游戏更新日志</a><a href="/zh-CN/privacy.html">隐私说明</a>',
        'Home': '<a href="/">Home</a><a href="/blog.html">Blog</a><a href="/guide.html">Field guide</a><a href="/changelog.html">Game changelog</a><a href="/privacy.html">Privacy</a>',
        'ホーム': '<a href="/ja/">ホーム</a><a href="/ja/blog.html">ブログ</a><a href="/ja/guide.html">フィールド図鑑</a><a href="/ja/changelog.html">ゲーム更新履歴</a><a href="/ja/privacy.html">プライバシー</a>',
    }[cfg['home']]


def ld_graph(cfg, key, page, url, title, desc, art, image_path):
    lang = cfg['htmlLang']
    publisher = {
        '@type': 'Organization', 'name': 'SUPUZZ',
        'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/favicon-512.png',
                 'width': 512, 'height': 512},
    }
    a = art['copy'][key] if art else None
    image = {'@type': 'ImageObject', 'url': SITE + image_path, 'width': 1200, 'height': 630,
             'caption': a['imgCaption'] if art else INDEX[key]['ogAlt']}
    website = {'@type': 'WebSite', '@id': SITE + cfg['homePath'] + '#website',
               'name': cfg['site'], 'inLanguage': lang}
    blog_id = SITE + cfg['blogPath'] + '#blog'

    if page == 'article':
        node = {
            '@type': 'Article', '@id': url + '#article',
            'headline': a['h1'], 'alternativeHeadline': title,
            'description': desc, 'inLanguage': lang,
            'isPartOf': {'@type': 'Blog', '@id': blog_id, 'name': cfg['blog']},
            'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
            'image': image, 'datePublished': art['date'], 'dateModified': art['date'],
            'author': {'@type': 'Organization', 'name': 'SUPUZZ'}, 'publisher': publisher,
            'articleSection': a['section'], 'keywords': a['keywords'],
            'wordCount': word_count(a),
            'about': {'@type': 'VideoGame', 'name': cfg['site'],
                      'url': SITE + '/' + cfg['dir']},
        }
        graph_extra = [
            {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
                {'@type': 'Question', 'name': q,
                 'acceptedAnswer': {'@type': 'Answer', 'text': ans}} for q, ans in a['faq']
            ]},
        ]
        crumbs = [
            {'@type': 'ListItem', 'position': 1, 'name': cfg['site'],
             'item': SITE + cfg['homePath']},
            {'@type': 'ListItem', 'position': 2, 'name': cfg['blog'],
             'item': SITE + cfg['blogPath']},
            {'@type': 'ListItem', 'position': 3, 'name': a['h1'], 'item': url},
        ]
    else:
        posts = [
            {'@type': 'BlogPosting', 'headline': art['copy'][key]['h1'],
             'url': article_url(art, key), 'datePublished': art['date'],
             'image': SITE + art['image'], 'description': art['copy'][key]['cardDesc']}
            for art in ARTICLES
        ]
        node = {
            '@type': 'Blog', '@id': blog_id, 'name': INDEX[key]['h1'],
            'description': desc, 'inLanguage': lang, 'url': url,
            'image': image, 'publisher': publisher, 'isPartOf': website,
            'blogPost': posts,
        }
        graph_extra = [
            {'@type': 'ItemList', 'name': INDEX[key]['h1'], 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'name': art['copy'][key]['h1'],
                 'url': article_url(art, key), 'image': SITE + art['image'],
                 'datePublished': art['date']}
                for i, art in enumerate(ARTICLES)
            ]},
        ]
        crumbs = [
            {'@type': 'ListItem', 'position': 1, 'name': cfg['site'],
             'item': SITE + cfg['homePath']},
            {'@type': 'ListItem', 'position': 2, 'name': cfg['blog'], 'item': url},
        ]

    return {'@context': 'https://schema.org', '@graph': [
        node,
        {'@type': 'BreadcrumbList', 'itemListElement': crumbs},
    ] + graph_extra}


def render_index(cfg, key):
    page, d = 'index', INDEX[key]
    url = SITE + cfg['blogPath']
    ns = chrome_cfg(cfg)
    crumb = (f'<a href="{cfg["homePath"]}">{cfg["home"]}</a><span aria-hidden="true"> / </span>'
             f'<span aria-current="page">{cfg["blog"]}</span>')
    cards = '\n'.join(
        f'        <article><p class="eyebrow">{esc(d["eyebrow"])}</p><h3><a href="/{art["paths"][key]}">{esc(art["copy"][key]["cardTitle"])}</a></h3><p>{esc(art["copy"][key]["cardDesc"])}</p><a class="story-card-link" href="/{art["paths"][key]}">{esc(d["cardLink"])} <span aria-hidden="true">→</span></a></article>'
        for art in ARTICLES
    )
    body = f'''  <div data-chrome="toolbar"><noscript>{ns}</noscript></div>
  <main id="main" class="stories wrap">
    <nav class="breadcrumbs" aria-label="{cfg['breadcrumb']}">{crumb}</nav>
    <div class="section-heading"><div><p class="eyebrow">{esc(d['eyebrow'])}</p><h1>{esc(d['h1'])}</h1></div><p>{esc(d['intro'])}</p></div>
    <div class="story-cards">
{cards}</div>
    <p class="story-feed"><a href="/blog-feed.xml" type="application/atom+xml">{esc(cfg['feedLink'])}</a></p>
  </main>
  <div data-chrome="footer"><noscript>{ns}</noscript></div>
</body>
</html>
'''
    return head(cfg, key, page, url, d['title'], d['desc']) + body


def render_article(cfg, key, art):
    page, d = 'article', art['copy'][key]
    url = article_url(art, key)
    ns = chrome_cfg(cfg)
    crumb = (f'<a href="{cfg["homePath"]}">{cfg["home"]}</a><span aria-hidden="true"> / </span>'
             f'<a href="{cfg["blogPath"]}">{cfg["blog"]}</a><span aria-hidden="true"> / </span>'
             f'<span aria-current="page">{esc(d["h1"])}</span>')
    toc = ''.join(f'<li><a href="#{sid}">{esc(h)}</a></li>' for sid, h, _ in d['sections'])
    sections = '\n'.join(
        f'      <section id="{sid}"><h2>{esc(h)}</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in ps) + '</section>'
        for sid, h, ps in d['sections']
    )
    # 可选正文配图：每篇可挂多张，插在正文段落之后、FAQ 之前，不影响没有配图的旧文章。
    gallery = '\n'.join(
        f'      <figure class="story-gallery"><img src="{esc(g["src"])}" alt="{esc(g["alt"])}" loading="lazy" decoding="async"><figcaption>{esc(g["caption"])}</figcaption></figure>'
        for g in d.get('gallery', [])
    )
    if gallery:
        gallery = f'      <section class="story-gallery-wrap"><h2>{esc(d.get("galleryTitle", ""))}</h2>\n{gallery}\n      </section>\n'
    # 可选正文视频：YouTube 嵌入，放在封面图之前（标题之后），三语共用同一视频。
    video = art.get('video')
    video_html = (
        f'      <figure class="story-video"><div class="story-video-frame">'
        f'<iframe src="https://www.youtube.com/embed/{esc(video["id"])}" title="{esc(video["title"])}" '
        f'loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
        f'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></figure>\n'
        if video else ''
    )
    tldr = ''.join(f'<li>{esc(t)}</li>' for t in d['tldr'])
    faq = ''.join(f'<div class="story-faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in d['faq'])
    related = ''.join(f'<li><a href="{u}">{esc(t)} →</a></li>' for u, t in localize_related(key, d['related']))
    play_lang = PLAY_LANG[key]
    published = {'zh': f'{art["date"][:4]} 年 {int(art["date"][5:7])} 月 {int(art["date"][8:10])} 日',
                 'en': f'{art["date"][8:10]} / {art["date"][5:7]} / {art["date"][:4]}',
                 'ja': f'{art["date"][:4]} 年 {int(art["date"][5:7])} 月 {int(art["date"][8:10])} 日'}[key]
    body = f'''  <div data-chrome="toolbar"><noscript>{ns}</noscript></div>
  <main id="main" class="story wrap">
    <nav class="breadcrumbs" aria-label="{cfg['breadcrumb']}">{crumb}</nav>
    <article>
      <header class="story-heading"><p class="eyebrow">{esc(d['eyebrow'])}</p><h1>{esc(d['h1'])}</h1><p class="story-intro">{esc(d['intro'])}</p><p class="story-dates">{published}</p></header>
{video_html}      <figure class="story-cover"><img src="{art['image']}" alt="{esc(d['imgAlt'])}" width="1200" height="630" decoding="async"><figcaption>{esc(d['imgCaption'])}</figcaption></figure>
      <nav class="story-toc" aria-label="{esc(d['toc'])}"><strong>{esc(d['toc'])}</strong><ol>{toc}</ol></nav>
      <section class="story-takeaways" aria-label="{esc(d['tldrTitle'])}"><h2>{esc(d['tldrTitle'])}</h2><ul>{tldr}</ul></section>
{sections}
{gallery}      <section class="story-faq" aria-label="{esc(d['faqTitle'])}"><h2>{esc(d['faqTitle'])}</h2>{faq}</section>
    </article>
    <aside class="story-related" aria-label="{esc(d['relatedTitle'])}"><h2>{esc(d['relatedTitle'])}</h2><ul>{related}</ul></aside>
    <div class="story-start"><p>{esc(d['start'])}</p><a class="button primary" href="https://game.supuzz.cn/play/?lang={play_lang}" data-game-event="web_launch" aria-disabled="true" tabindex="-1">{esc(d['play'])} ↗</a><a class="button secondary" href="{cfg['blogPath']}">{esc(d['back'])}</a></div>
  </main>
  <div data-chrome="footer"><noscript>{ns}</noscript></div>
</body>
</html>
'''
    return head(cfg, key, page, url, d['title'], d['desc'], art) + body


def write_feed():
    zh = L['zh']
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:xml="http://www.w3.org/XML/1998/namespace">',
        f'  <title>{esc(zh["feedTitle"])}</title>',
        f'  <subtitle>{esc(zh["feedSubtitle"])}</subtitle>',
        f'  <id>{FEED_URL}</id>',
        f'  <link rel="self" type="application/atom+xml" href="{FEED_URL}"/>',
        '  <link rel="alternate" type="text/html" hreflang="en" href="https://game.supuzz.com/blog.html"/>',
        f'  <updated>{LATEST_DATE_W3C}</updated>',
        '  <author><name>SUPUZZ</name><uri>https://game.supuzz.com/</uri></author>',
        '  <rights>© 2026 SUPUZZ</rights>',
    ]
    for art in ARTICLES:
        for key, cfg in L.items():
            a = art['copy'][key]
            url = article_url(art, key)
            parts += [
                f'  <entry xml:lang="{cfg["htmlLang"]}">',
                f'    <title>{esc(a["h1"])}</title>',
                f'    <id>{url}</id>',
                f'    <link rel="alternate" type="text/html" href="{url}" hreflang="{cfg["htmlLang"]}"/>',
            ]
            for other in ('zh', 'en', 'ja'):
                if other == key:
                    continue
                alt_url = article_url(art, other)
                parts.append(f'    <link rel="alternate" type="text/html" href="{alt_url}" hreflang="{LANG_CODE[other]}"/>')
            parts += [
                f'    <published>{art["date"]}T00:00:00Z</published>',
                f'    <updated>{art["date"]}T00:00:00Z</updated>',
                f'    <summary type="text">{esc(a["desc"])}</summary>',
                f'    <category term="{esc(a["section"])}"/>',
                '  </entry>',
            ]
    parts.append('</feed>')
    out = ROOT / 'blog-feed.xml'
    out.write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print('已生成', out.relative_to(ROOT))


# 栏目页（三语）
for key, cfg in L.items():
    path = ROOT / cfg['blogPath'].lstrip('/')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_index(cfg, key), encoding='utf-8')
    print('已生成', path.relative_to(ROOT))

# 文章页（每篇 × 三语）
for art in ARTICLES:
    for key, cfg in L.items():
        path = ROOT / art['paths'][key]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_article(cfg, key, art), encoding='utf-8')
        print('已生成', path.relative_to(ROOT))

write_feed()
