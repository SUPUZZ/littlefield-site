#!/usr/bin/env python3
"""生成三语博客专栏页、文章页与 Atom feed。

这是内容维护工具，**不是构建步骤**：站点本身是纯静态文件，改完刷新即可生效。
改博客文案后运行 `python3 scripts/gen_blog_pages.py`，产物直接写回仓库：

  blog.html / en/blog.html / ja/blog.html
  blog-coral-reef.html / en/blog-coral-reef.html / ja/blog-coral-reef.html
  blog-feed.xml

新增文章时记得同步：栏目页卡片、sitemap（含 image 扩展）、feed 的 entry，
以及 scripts/stage.sh 的白名单（新增上线文件时）。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-12-09'
DATE_W3C = DATE + 'T00:00:00Z'
IMG_PATH = '/assets/coral-reef-cover.jpg'
IMG = 'https://game.supuzz.com' + IMG_PATH
FEED_URL = 'https://game.supuzz.com/blog-feed.xml'

L = {
    'zh': {
        'dir': '', 'htmlLang': 'zh-CN', 'locale': 'zh_CN', 'site': 'SUPUZZ 田园',
        'brandSub': 'SUPUZZ GARDEN', 'home': '首页', 'blog': '博客', 'ogAlt': 'SUPUZZ 田园 · 珊瑚礁与鱼群',
        'homePath': '/', 'blogPath': '/blog.html', 'articlePath': '/blog-coral-reef.html',
        'breadcrumb': '面包屑导航', 'published': '2026 年 12 月 9 日',
        'feedTitle': 'SUPUZZ 田园 · 博客',
        'feedSubtitle': '建造笔记与玩法文章：珊瑚海底世界、农场经营的思路与细节。',
        'feedLink': '订阅博客更新（Atom）',
        'index': {
            'title': '博客 · 珊瑚海底世界搭建与农场建造笔记 | SUPUZZ 田园',
            'desc': 'SUPUZZ 田园博客：珊瑚海底世界怎么搭、珊瑚怎么繁殖、各种鱼怎么放，以及农场经营与建造的思路与细节。免费网页版农场游戏，边读边玩。',
            'keywords': 'SUPUZZ 田园,博客,珊瑚海底世界,珊瑚搭建攻略,农场游戏,建造笔记,免费网页游戏',
            'h1': '博客',
            'intro': '这里收集 SUPUZZ 田园的建造笔记与玩法文章。每一篇都从一次实际搭建出发，讲清楚能做什么、怎么做，以及哪些细节值得留意。',
            'eyebrow': 'BLOG · 建造笔记',
            'cardTitle': '如何搭建珊瑚海底世界，还有各种鱼',
            'cardDesc': '从第一片珊瑚群开始，摆好鹿角珊瑚、海扇和管状海绵，再让小丑鱼、魔鬼鱼、水母各就各位。照着这套顺序，在农场里搭出一片会生长的海底世界。',
            'cardLink': '读这篇建造笔记',
        },
        'article': {
            'title': '珊瑚海底世界搭建攻略：珊瑚繁殖与各种鱼的放置 | SUPUZZ 田园',
            'desc': '珊瑚海底世界怎么搭？从珊瑚种植、约 10 分钟长成 4×4 礁盘、四个生长阶段与最多 2 片繁殖，到小丑鱼、河豚、魔鬼鱼、水母的放置规则与环境分金币产出，一篇讲清 SUPUZZ 田园的海底建造顺序。',
            'keywords': '珊瑚海底世界,珊瑚礁搭建,珊瑚繁殖,小丑鱼放置,魔鬼鱼,水母,农场游戏攻略,SUPUZZ 田园,免费网页游戏',
            'section': '建造笔记',
            'h1': '如何搭建珊瑚海底世界，还有各种鱼',
            'eyebrow': 'SUPUZZ GARDEN · 博客 / 建造笔记',
            'intro': '海底最热闹的时候，往往是珊瑚先长起来，鱼才慢慢有了去处。这篇按实际搭建顺序写：先选水域、种珊瑚，再把各种海洋生物放进它们该待的位置。',
            'toc': '这篇聊什么',
            'imgAlt': 'SUPUZZ 田园里长成的白色与淡紫色珊瑚礁，小丑鱼与黄尾鱼在礁石上方游动',
            'imgCaption': '长成后的珊瑚礁与鱼群：先有礁，鱼才有去处。',
            'tldrTitle': '要点速览',
            'tldr': [
                '珊瑚群水里和岸上都能种，约 10 分钟长成 4×4 的礁盘；想让鱼住进来，先留出一片水面。',
                '四个生长阶段是微光、涌动、繁茂、璀璨；每片母珊瑚最多繁殖 2 片，树木容量满了会暂停。',
                '海洋生物只能放在珊瑚礁附近水域，按活动高度分层，留出开阔水面比塞满每个角落更好看。',
                '附近的树木、水面、装饰和菜田抬高环境分，每几秒结算一次金币收入。',
            ],
            'faqTitle': '常见问题',
            'faq': [
                ('珊瑚要多久才能长成礁？', '刚种下时只是一小丛，约 10 分钟长成 4×4 的珊瑚礁，中间会依次经过微光、涌动、繁茂、璀璨四个阶段。'),
                ('珊瑚为什么不再繁殖了？', '每片母珊瑚最多分出 2 片；另外地图上树木容量已满时，繁殖会暂时停下，先清出空间就好。'),
                ('鱼放不进去怎么办？', '海洋生物只能放在珊瑚礁附近的水域，最常见的原因是附近还没有成熟的珊瑚礁；陆地宠物也不能放进珊瑚影响的浅海。'),
                ('有哪些海洋生物可以放？', '小丑鱼、苏梅鱼、白鲳鱼、章鱼、河豚、魔鬼鱼和水母，都收在宠物栏的「海洋生物」分组里，按类别挑最快。'),
                ('珊瑚除了好看还有什么用？', '附近的树木、水面、装饰和菜田越多，环境分越高，每几秒会结算一次金币收入；先在旁边补树和水面收益最明显。'),
            ],
            'sections': [
                ('s1', '先选一片水域，把珊瑚种下去', [
                    '海底珊瑚群水里和岸上都能种，但如果你想让鱼群也住进来，就要先把一片水面留出来。珊瑚群由鹿角珊瑚、海扇、管状海绵、脑珊瑚和海葵组成；每一群的配色和构成都不太一样，刚种下时只是一小丛，约 10 分钟长成 4×4 的珊瑚礁。',
                    '先种两三片，观察它们各自长成什么样子，再决定哪里补、哪里留空。比一上来就铺满更容易看出层次。',
                ]),
                ('s2', '让珊瑚长成礁：四个阶段与两片繁殖', [
                    '珊瑚会依次经过微光、涌动、繁茂、璀璨四个阶段。成熟后它会向附近繁殖，每片母珊瑚最多分出 2 片；地图上树木容量已满时，繁殖会暂时停下。',
                    '别急着把整片海铺满，给新珊瑚留出能长开的距离。过一阵再回来看看，礁石会自己连成一片。',
                ]),
                ('s3', '环境越好，金币越多', [
                    '珊瑚不是纯摆设。附近的树木、水面、装饰和菜田越多，环境分越高，每几秒就会结算一次金币收入。想提高产出，先补树和水面，再添装饰与菜田；右侧面板能看到环境分、生长进度和已繁殖数量。',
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
                    '鱼放不进去，通常是附近还没有成熟的珊瑚礁；珊瑚停止繁殖，可能是树木容量已满，或这片母珊瑚已经分出 2 片；金币产出偏低，就回头补环境分。',
                    '手机上如果掉帧，画面会自动逐级降低分辨率，流畅后再慢慢提回来。缩放太小会被自动抬高，不用担心视角卡在过近的位置。',
                ]),
            ],
            'relatedTitle': '继续读',
            'related': [('/guide.html', '田园图鉴'), ('/changelog.html', '游戏更新日志'), ('/', '回到首页')],
            'start': '从第一片珊瑚群开始，让鱼群自己搬进来。',
            'play': '打开网页版', 'back': '返回博客',
        },
    },
    'en': {
        'dir': 'en', 'htmlLang': 'en', 'locale': 'en_US', 'site': 'SUPUZZ Garden',
        'brandSub': 'CREATE YOUR LITTLE WORLD', 'home': 'Home', 'blog': 'Blog', 'ogAlt': 'SUPUZZ Garden · a coral reef with fish',
        'homePath': '/en/', 'blogPath': '/en/blog.html', 'articlePath': '/en/blog-coral-reef.html',
        'breadcrumb': 'Breadcrumb', 'published': 'December 9, 2026',
        'feedTitle': 'SUPUZZ Garden · Blog',
        'feedSubtitle': 'Build notes and gameplay articles about coral reefs, fish and running a small farm.',
        'feedLink': 'Subscribe to the blog (Atom)',
        'index': {
            'title': 'Blog · Coral Reef & Farming Build Notes | SUPUZZ Garden',
            'desc': 'The SUPUZZ Garden blog: how to build an undersea coral world, how coral spreads, where to place each fish, and the small decisions behind a working farm. A free browser farming game you can play while you read.',
            'keywords': 'SUPUZZ Garden,blog,coral reef guide,undersea world,farming game,build notes,free browser game',
            'h1': 'Blog',
            'intro': 'Build notes and gameplay articles from SUPUZZ Garden. Each one starts with something actually built in the game and explains what you can do, how to do it, and which details are worth watching.',
            'eyebrow': 'BLOG · BUILD NOTES',
            'cardTitle': 'How to build an undersea coral world — and fill it with fish',
            'cardDesc': 'Start with one coral cluster, place staghorn coral, sea fans and tube sponges, then give clownfish, manta rays and jellyfish somewhere to swim. Follow this order to grow a reef in your farm.',
            'cardLink': 'Read the build note',
        },
        'article': {
            'title': 'How to Build a Coral Reef & Place Fish: A Farming Game Guide | SUPUZZ Garden',
            'desc': 'How to build an undersea coral world in SUPUZZ Garden: plant coral, grow a 4x4 reef in about 10 minutes, understand the four growth stages and the two-cluster spreading limit, then place clownfish, pufferfish, manta rays and jellyfish.',
            'keywords': 'coral reef guide,how to build a coral reef,undersea world,clownfish,manta ray,jellyfish,farming game,SUPUZZ Garden,free browser game',
            'section': 'Build notes',
            'h1': 'How to build an undersea coral world — and fill it with fish',
            'eyebrow': 'SUPUZZ GARDEN · Blog / Build notes',
            'intro': 'The liveliest part of the sea is usually the part where the coral grows first and the fish arrive later. This guide follows that same order: pick the water, plant the reef, then place each marine creature where it belongs.',
            'toc': 'In this article',
            'imgAlt': 'A grown coral reef in SUPUZZ Garden with white and pale purple coral and fish swimming above it',
            'imgCaption': 'A grown reef with fish: the coral comes first, then the fish arrive.',
            'tldrTitle': 'Key takeaways',
            'tldr': [
                'Coral clusters can be planted in water or on land, and grow into a 4x4 reef in about 10 minutes. Leave open water first if you want fish to move in.',
                'Four growth stages — Glimmer, Surge, Lush, Radiant — and each mother cluster spreads to at most two new ones; spreading pauses when tree capacity is full.',
                'Marine creatures only go in water near a reef. Layer them by depth and keep some open water instead of filling every corner.',
                'Nearby trees, water, decorations and crops raise the environment score, which pays out coins every few seconds.',
            ],
            'faqTitle': 'Frequently asked questions',
            'faq': [
                ('How long does coral take to grow into a reef?', 'It starts as a small clump and grows into a 4x4 reef in about 10 minutes, passing through four stages: Glimmer, Surge, Lush and Radiant.'),
                ('Why did my coral stop spreading?', 'Each mother cluster can produce at most two new ones. Spreading also pauses while the map is at its tree capacity, so clear some space first.'),
                ('Why can’t I place a fish?', 'Marine creatures can only be placed in water near a coral reef — most often there is no mature reef nearby yet. Land pets cannot go into shallows affected by coral either.'),
                ('Which marine creatures can I place?', 'Clownfish, sumei fish, pomfret, octopuses, pufferfish, manta rays and jellyfish. All of them live in the “Marine life” group of the pet panel.'),
                ('Does coral do anything besides look nice?', 'The more trees, water, decorations and crops nearby, the higher the environment score, and coins are paid out every few seconds. Adding trees and water first gives the clearest boost.'),
            ],
            'sections': [
                ('s1', 'Pick a stretch of water, then plant the coral', [
                    'Undersea coral clusters can be planted both in water and on land, but if you want fish to move in, leave a stretch of water free first. Each cluster is made of staghorn coral, sea fans, tube sponges, brain coral and anemones. Every one has a slightly different palette and mix; it starts as a small clump and grows into a 4×4 reef in about 10 minutes.',
                    'Plant two or three clusters first and see how each one turns out before deciding where to add more and where to leave open water. It makes the final layout much easier to read.',
                ]),
                ('s2', 'From glimmer to radiant: growth and new coral', [
                    'Coral moves through four stages: Glimmer, Surge, Lush and Radiant. Once mature, it spreads to nearby tiles, with each mother cluster producing up to two new ones. If the map has reached its tree capacity, spreading pauses for a while.',
                    'There is no rush to cover the whole sea. Leave enough room between clusters for new coral to grow, then come back later — the reef will join up on its own.',
                ]),
                ('s3', 'Better surroundings, more coins', [
                    'Coral is more than decoration. Trees, water, decorations and crops nearby all raise the environment score, and coins are paid out every few seconds. To improve income, add trees and water first, then decorations and fields. The side panel shows the environment score, growth progress and how many clusters have spread.',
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
                    'If a fish cannot be placed, there is probably no mature reef nearby. If coral stops spreading, the tree capacity may be full, or that mother cluster may already have produced two new ones. Low coin income usually means the environment score needs another boost.',
                    'On a phone, the view steps down in resolution when frames drop and climbs back when things settle. If the zoom becomes too small, the game lifts it automatically.',
                ]),
            ],
            'relatedTitle': 'Keep reading',
            'related': [('/en/guide.html', 'Field guide'), ('/en/changelog.html', 'Game changelog'), ('/en/', 'Back to home')],
            'start': 'Plant the first coral cluster and let the fish find their way in.',
            'play': 'Play now', 'back': 'Back to the blog',
        },
    },
    'ja': {
        'dir': 'ja', 'htmlLang': 'ja', 'locale': 'ja_JP', 'site': 'SUPUZZ ガーデン',
        'brandSub': 'SUPUZZ GARDEN', 'home': 'ホーム', 'blog': 'ブログ', 'ogAlt': 'SUPUZZ ガーデン · サンゴ礁と魚の群れ',
        'homePath': '/ja/', 'blogPath': '/ja/blog.html', 'articlePath': '/ja/blog-coral-reef.html',
        'breadcrumb': 'パンくずリスト', 'published': '2026 年 12 月 9 日',
        'feedTitle': 'SUPUZZ ガーデン · ブログ',
        'feedSubtitle': 'サンゴ礁の海底世界づくりから農場経営まで、実際に手を動かして見つけた建造ノート。',
        'feedLink': 'ブログの更新を購読（Atom）',
        'index': {
            'title': 'ブログ · サンゴ礁づくりと農場の建造ノート | SUPUZZ ガーデン',
            'desc': 'SUPUZZ ガーデンのブログ。サンゴの海底世界のつくり方、サンゴの繁殖、魚の配置ルール、農場経営の工夫を紹介します。無料のブラウザ農場ゲーム、読みながら遊べます。',
            'keywords': 'SUPUZZ ガーデン,ブログ,サンゴ礁,海底世界,サンゴ 育て方,農場ゲーム,建造ノート,ブラウザゲーム',
            'h1': 'ブログ',
            'intro': 'SUPUZZ ガーデンの建造ノートと遊び方の記事を集めました。どんなことができるのか、どう作るのか、どこに気をつけるのかを、実際の景色づくりから書いています。',
            'eyebrow': 'BLOG · 建造ノート',
            'cardTitle': '珊瑚の海底世界をつくる：サンゴとさまざまな魚の配置',
            'cardDesc': '最初のサンゴ群から始めて、鹿角サンゴやウチワサンゴ、管状スポンジを並べ、クマノミやマンタ、クラゲの居場所を決める。その順番で、育つ海底世界を農場につくれます。',
            'cardLink': 'この建造ノートを読む',
        },
        'article': {
            'title': 'サンゴ礁の海底世界のつくり方：サンゴの繁殖と魚の配置ガイド | SUPUZZ ガーデン',
            'desc': 'SUPUZZ ガーデンでサンゴの海底世界をつくる方法。サンゴの植え方、約 10 分で育つ 4×4 の礁、四段階の成長と最大 2 群までの繁殖、クマノミやフグ、マンタ、クラゲの配置ルールと環境スコアを順に解説します。',
            'keywords': 'サンゴ礁,海底世界,サンゴ 育て方,サンゴ 繁殖,クマノミ,マンタ,クラゲ,農場ゲーム,SUPUZZ ガーデン,ブラウザゲーム',
            'section': '建造ノート',
            'h1': '珊瑚の海底世界をつくる：サンゴとさまざまな魚の配置',
            'eyebrow': 'SUPUZZ GARDEN · ブログ / 建造ノート',
            'intro': '海底がいちばん賑やかになるのは、サンゴが先に育ち、あとから魚が集まってきたときです。この記事も同じ順番で書きます。水面を選び、サンゴを植え、それから海洋生物をそれぞれの場所へ配置します。',
            'toc': 'この記事の内容',
            'imgAlt': 'SUPUZZ ガーデンで育った白と淡い紫のサンゴ礁と、その上を泳ぐ魚たち',
            'imgCaption': '育ったサンゴ礁と魚の群れ。まず礁があり、あとから魚が集まる。',
            'tldrTitle': 'この記事のポイント',
            'tldr': [
                'サンゴ群は水中にも岸にも植えられ、約 10 分で 4×4 の礁に育ちます。魚にも住んでもらうなら、先に水面を空けておきましょう。',
                '成長は「きらめき」「うねり」「繁茂」「燦然」の四段階。母サンゴ一枚につき最大 2 群まで増え、樹木容量がいっぱいだと繁殖は一時停止します。',
                '海洋生物はサンゴ礁の近くの水域にだけ置けます。高さで層に分け、隅々まで埋めるより開けた水面を残すときれいです。',
                '近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。',
            ],
            'faqTitle': 'よくある質問',
            'faq': [
                ('サンゴが礁に育つまでどのくらい？', '植えたばかりは小さな塊で、約 10 分で 4×4 のサンゴ礁になります。「きらめき」「うねり」「繁茂」「燦然」の四段階を順にたどります。'),
                ('サンゴが増えなくなったのはなぜ？', '母サンゴ一枚につき最大 2 群までです。また地図の樹木容量がいっぱいになると繁殖が一時停止するので、まず空間を空けましょう。'),
                ('魚が置けないときは？', '海洋生物はサンゴ礁の近くの水域にだけ置けます。多くは近くに成熟した礁がないためです。陸のペットはサンゴの影響がある浅海には入れません。'),
                ('どんな海洋生物が置けますか？', 'クマノミ、スメイフィッシュ、白鯧、タコ、フグ、マンタ、クラゲです。いずれもペット欄の「海洋生物」グループに入っています。'),
                ('サンゴは見た目以外に役に立ちますか？', '近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。まず木と水面を補うと効果がはっきりします。'),
            ],
            'sections': [
                ('s1', '水面を選び、サンゴを植える', [
                    '海底のサンゴ群は水中にも岸にも植えられますが、魚にも住んでもらうなら、まず水面を少し空けておきましょう。サンゴ群は鹿角サンゴ、ウチワサンゴ、管状スポンジ、脳サンゴ、イソギンチャクで構成され、群れごとに色や組み合わせが違います。植えたばかりの小さな塊が、約 10 分で 4×4 のサンゴ礁に育ちます。',
                    '最初は二三群だけ植えて、それぞれどう育つか見てから、足す場所と空ける場所を決めると、層がつくりやすくなります。',
                ]),
                ('s2', 'きらめきから燦然へ：育ちと繁殖', [
                    'サンゴは「きらめき」「うねり」「繁茂」「燦然」の四段階をたどります。成熟すると周囲へ繁殖し、母サンゴ一枚につき最大 2 群まで増えます。地図の樹木容量がいっぱいになると、繁殖は一時停止します。',
                    '海面を一気に埋めず、新しいサンゴが育つ間隔を残しておきましょう。しばらくして戻ると、礁が自然につながっています。',
                ]),
                ('s3', '環境がよいほどコインが増える', [
                    'サンゴは観賞用だけではありません。近くの樹木、水面、装飾、畑が多いほど環境スコアが上がり、数秒ごとにコインが入ります。収入を上げたいなら、まず木と水面を補い、その次に装飾と畑を足します。右側のパネルで環境スコア、成長度、繁殖数を確認できます。',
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
                    '魚が置けないときは、近くに成熟したサンゴ礁がないことが多いです。サンゴが増えないときは樹木容量がいっぱいか、母サンゴがすでに 2 群分けた可能性があります。コインが増えないときは環境スコアを見直しましょう。',
                    'スマホでフレームが落ちると解像度が段階的に下がり、安定すると徐々に戻ります。ズームが小さくなりすぎても、ゲーム側が自動で引き上げます。',
                ]),
            ],
            'relatedTitle': 'あわせて読む',
            'related': [('/ja/guide.html', 'フィールド図鑑'), ('/ja/changelog.html', 'ゲーム更新履歴'), ('/ja/', 'ホームに戻る')],
            'start': '最初のサンゴ群を植えて、魚が集まるのを待ってみましょう。',
            'play': 'ブラウザ版を開く', 'back': 'ブログに戻る',
        },
    },
}

ALT = {'zh': ['ja', 'en'], 'en': ['zh-CN', 'ja'], 'ja': ['zh-CN', 'en']}
ALT_LOCALE = {'zh-CN': 'zh_CN', 'en': 'en_US', 'ja': 'ja_JP'}
PATHS = {
    'zh': {'index': 'blog.html', 'article': 'blog-coral-reef.html'},
    'en': {'index': 'en/blog.html', 'article': 'en/blog-coral-reef.html'},
    'ja': {'index': 'ja/blog.html', 'article': 'ja/blog-coral-reef.html'},
}


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;')
             .replace('>', '&gt;').replace('"', '&quot;'))


def word_count(cfg, key):
    a = cfg['article']
    text = a['intro'] + ''.join(p for _, _, ps in a['sections'] for p in ps)
    text += ''.join(a['tldr']) + ''.join(q + ans for q, ans in a['faq'])
    if key == 'en':
        return len(re.findall(r"[A-Za-z0-9']+", text))
    return len(re.sub(r'\s+', '', text))


def head(cfg, key, page, url, title, desc):
    lang = cfg['htmlLang']
    d = cfg[page]
    keywords = d['keywords']
    alternates = ''.join(
        f'  <link rel="alternate" hreflang="{code}" href="https://game.supuzz.com/{PATHS[c][page]}">\n'
        for c, code in [('zh', 'zh-CN'), ('en', 'en'), ('ja', 'ja')]
    )
    og_alts = ''.join(f'  <meta property="og:locale:alternate" content="{ALT_LOCALE[c]}">\n'
                      for c in ALT[lang if lang in ALT else 'zh'])
    xdefault = PATHS['zh'][page]
    og_type = 'article' if page == 'article' else 'website'
    tags = ''.join(f'  <meta property="article:tag" content="{esc(t.strip())}">\n'
                   for t in keywords.split(','))
    article_meta = (
        f'  <meta property="article:published_time" content="{DATE_W3C}">\n'
        f'  <meta property="article:modified_time" content="{DATE_W3C}">\n'
        f'  <meta property="article:section" content="{esc(cfg["article"]["section"])}">\n' + tags
    ) if page == 'article' else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="max-image-preview:large">
  <meta name="theme-color" content="#fff8e8">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="author" content="SUPUZZ">
  <meta name="keywords" content="{esc(keywords)}">
  <link rel="canonical" href="{url}">
{alternates}  <link rel="alternate" hreflang="x-default" href="https://game.supuzz.com/{xdefault}">
  <link rel="alternate" type="application/atom+xml" href="{FEED_URL}" title="{esc(cfg['feedTitle'])}">
  <meta property="og:locale" content="{cfg['locale']}">
{og_alts}  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="{esc(cfg['site'])}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{IMG}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{esc(cfg['ogAlt'])}">
{article_meta}  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{IMG}">
  <meta name="twitter:image:alt" content="{esc(cfg['ogAlt'])}">
  <link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="/assets/icon.svg" type="image/svg+xml" sizes="any">
  <link rel="icon" href="/assets/favicon-16x16.png" type="image/png" sizes="16x16">
  <link rel="icon" href="/assets/favicon-32x32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="manifest" href="{cfg['homePath'].rstrip('/')}/manifest.json">
  <link rel="preconnect" href="https://game.supuzz.cn" crossorigin>
  <link rel="stylesheet" href="/site.css">
  <link rel="stylesheet" href="/stories.css">
  <script defer src="/analytics.js"></script>
  <script defer src="/site-chrome.js"></script>
  <script defer src="/site.js"></script>
  <script type="application/ld+json">{json.dumps(ld_graph(cfg, key, page, url, title, desc), ensure_ascii=False)}</script>
  <link rel="stylesheet" href="/comic.css">
</head>
<body>
  <a class="skip" href="#main">{'Skip to content' if lang == 'en' else '本文へスキップ' if lang == 'ja' else '跳到正文'}</a>
'''


def chrome_cfg(cfg):
    # 与全站 noscript 兜底一致：首页 / 博客 / 田园图鉴 / 游戏更新日志 / 隐私说明
    return {
        '首页': '<a href="/">首页</a><a href="/blog.html">博客</a><a href="/guide.html">田园图鉴</a><a href="/changelog.html">游戏更新日志</a><a href="/privacy.html">隐私说明</a>',
        'Home': '<a href="/en/">Home</a><a href="/en/blog.html">Blog</a><a href="/en/guide.html">Field guide</a><a href="/en/changelog.html">Game changelog</a><a href="/en/privacy.html">Privacy</a>',
        'ホーム': '<a href="/ja/">ホーム</a><a href="/ja/blog.html">ブログ</a><a href="/ja/guide.html">フィールド図鑑</a><a href="/ja/changelog.html">ゲーム更新履歴</a><a href="/ja/privacy.html">プライバシー</a>',
    }[cfg['home']]


def ld_graph(cfg, key, page, url, title, desc):
    lang = cfg['htmlLang']
    publisher = {
        '@type': 'Organization', 'name': 'SUPUZZ',
        'logo': {'@type': 'ImageObject', 'url': 'https://game.supuzz.com/assets/favicon-512.png',
                 'width': 512, 'height': 512},
    }
    image = {'@type': 'ImageObject', 'url': IMG, 'width': 1200, 'height': 630,
             'caption': cfg['article']['imgCaption'] if page == 'article' else cfg['ogAlt']}
    website = {'@type': 'WebSite', '@id': 'https://game.supuzz.com' + cfg['homePath'] + '#website',
               'name': cfg['site'], 'inLanguage': lang}
    blog_id = 'https://game.supuzz.com' + cfg['blogPath'] + '#blog'
    article_url = 'https://game.supuzz.com' + cfg['articlePath']

    if page == 'article':
        a = cfg['article']
        node = {
            '@type': 'Article', '@id': url + '#article',
            'headline': a['h1'], 'alternativeHeadline': title,
            'description': desc, 'inLanguage': lang,
            'isPartOf': {'@type': 'Blog', '@id': blog_id, 'name': cfg['blog']},
            'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
            'image': image, 'datePublished': DATE, 'dateModified': DATE,
            'author': {'@type': 'Organization', 'name': 'SUPUZZ'}, 'publisher': publisher,
            'articleSection': a['section'], 'keywords': a['keywords'],
            'wordCount': word_count(cfg, key),
            'about': {'@type': 'VideoGame', 'name': cfg['site'],
                      'url': 'https://game.supuzz.com/' + cfg['dir']},
        }
        graph_extra = [
            {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
                {'@type': 'Question', 'name': q,
                 'acceptedAnswer': {'@type': 'Answer', 'text': ans}} for q, ans in a['faq']
            ]},
        ]
        crumbs = [
            {'@type': 'ListItem', 'position': 1, 'name': cfg['site'],
             'item': 'https://game.supuzz.com' + cfg['homePath']},
            {'@type': 'ListItem', 'position': 2, 'name': cfg['blog'],
             'item': 'https://game.supuzz.com' + cfg['blogPath']},
            {'@type': 'ListItem', 'position': 3, 'name': a['h1'], 'item': url},
        ]
    else:
        i = cfg['index']
        node = {
            '@type': 'Blog', '@id': blog_id, 'name': i['h1'],
            'description': desc, 'inLanguage': lang, 'url': url, 'image': image,
            'publisher': publisher, 'isPartOf': website,
            'blogPost': [{'@type': 'BlogPosting', 'headline': cfg['article']['h1'],
                          'url': article_url, 'datePublished': DATE, 'image': IMG,
                          'description': i['cardDesc']}],
        }
        graph_extra = [
            {'@type': 'ItemList', 'name': i['h1'], 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': i['cardTitle'],
                 'url': article_url, 'image': IMG, 'datePublished': DATE}
            ]},
        ]
        crumbs = [
            {'@type': 'ListItem', 'position': 1, 'name': cfg['site'],
             'item': 'https://game.supuzz.com' + cfg['homePath']},
            {'@type': 'ListItem', 'position': 2, 'name': cfg['blog'], 'item': url},
        ]

    return {'@context': 'https://schema.org', '@graph': [
        node,
        {'@type': 'BreadcrumbList', 'itemListElement': crumbs},
    ] + graph_extra}


def render_index(cfg, key):
    page, d = 'index', cfg['index']
    url = 'https://game.supuzz.com' + cfg['blogPath']
    ns = chrome_cfg(cfg)
    crumb = (f'<a href="{cfg["homePath"]}">{cfg["home"]}</a><span aria-hidden="true"> / </span>'
             f'<span aria-current="page">{cfg["blog"]}</span>')
    body = f'''  <div data-chrome="toolbar"><noscript>{ns}</noscript></div>
  <main id="main" class="stories wrap">
    <nav class="breadcrumbs" aria-label="{cfg['breadcrumb']}">{crumb}</nav>
    <div class="section-heading"><div><p class="eyebrow">{esc(d['eyebrow'])}</p><h1>{esc(d['h1'])}</h1></div><p>{esc(d['intro'])}</p></div>
    <div class="story-cards"><article><p class="eyebrow">{esc(d['eyebrow'])}</p><h3><a href="{cfg['articlePath']}">{esc(d['cardTitle'])}</a></h3><p>{esc(d['cardDesc'])}</p><a class="story-card-link" href="{cfg['articlePath']}">{esc(d['cardLink'])} <span aria-hidden="true">→</span></a></article></div>
    <p class="story-feed"><a href="/blog-feed.xml" type="application/atom+xml">{esc(cfg['feedLink'])}</a></p>
  </main>
  <div data-chrome="footer"><noscript>{ns}</noscript></div>
</body>
</html>
'''
    return head(cfg, key, page, url, d['title'], d['desc']) + body


def render_article(cfg, key):
    page, d = 'article', cfg['article']
    url = 'https://game.supuzz.com' + cfg['articlePath']
    ns = chrome_cfg(cfg)
    crumb = (f'<a href="{cfg["homePath"]}">{cfg["home"]}</a><span aria-hidden="true"> / </span>'
             f'<a href="{cfg["blogPath"]}">{cfg["blog"]}</a><span aria-hidden="true"> / </span>'
             f'<span aria-current="page">{esc(d["h1"])}</span>')
    toc = ''.join(f'<li><a href="#{sid}">{esc(h)}</a></li>' for sid, h, _ in d['sections'])
    sections = '\n'.join(
        f'      <section id="{sid}"><h2>{esc(h)}</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in ps) + '</section>'
        for sid, h, ps in d['sections']
    )
    tldr = ''.join(f'<li>{esc(t)}</li>' for t in d['tldr'])
    faq = ''.join(f'<div class="story-faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in d['faq'])
    related = ''.join(f'<li><a href="{u}">{esc(t)} →</a></li>' for u, t in d['related'])
    play_lang = {'zh': 'zh-CN', 'en': 'en', 'ja': 'en'}[key]
    body = f'''  <div data-chrome="toolbar"><noscript>{ns}</noscript></div>
  <main id="main" class="story wrap">
    <nav class="breadcrumbs" aria-label="{cfg['breadcrumb']}">{crumb}</nav>
    <article>
      <header class="story-heading"><p class="eyebrow">{esc(d['eyebrow'])}</p><h1>{esc(d['h1'])}</h1><p class="story-intro">{esc(d['intro'])}</p><p class="story-dates">{cfg['published']}</p></header>
      <figure class="story-cover"><img src="{IMG_PATH}" alt="{esc(d['imgAlt'])}" width="1200" height="630" decoding="async"><figcaption>{esc(d['imgCaption'])}</figcaption></figure>
      <nav class="story-toc" aria-label="{esc(d['toc'])}"><strong>{esc(d['toc'])}</strong><ol>{toc}</ol></nav>
      <section class="story-takeaways" aria-label="{esc(d['tldrTitle'])}"><h2>{esc(d['tldrTitle'])}</h2><ul>{tldr}</ul></section>
{sections}
      <section class="story-faq" aria-label="{esc(d['faqTitle'])}"><h2>{esc(d['faqTitle'])}</h2>{faq}</section>
    </article>
    <aside class="story-related" aria-label="{esc(d['relatedTitle'])}"><h2>{esc(d['relatedTitle'])}</h2><ul>{related}</ul></aside>
    <div class="story-start"><p>{esc(d['start'])}</p><a class="button primary" href="https://game.supuzz.cn/play/?lang={play_lang}" data-game-event="web_launch" aria-disabled="true" tabindex="-1">{esc(d['play'])} ↗</a><a class="button secondary" href="{cfg['blogPath']}">{esc(d['back'])}</a></div>
  </main>
  <div data-chrome="footer"><noscript>{ns}</noscript></div>
</body>
</html>
'''
    return head(cfg, key, page, url, d['title'], d['desc']) + body


def write_feed():
    zh = L['zh']
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:xml="http://www.w3.org/XML/1998/namespace">',
        f'  <title>{esc(zh["feedTitle"])}</title>',
        f'  <subtitle>{esc(zh["feedSubtitle"])}</subtitle>',
        f'  <id>{FEED_URL}</id>',
        f'  <link rel="self" type="application/atom+xml" href="{FEED_URL}"/>',
        '  <link rel="alternate" type="text/html" hreflang="zh-CN" href="https://game.supuzz.com/blog.html"/>',
        f'  <updated>{DATE_W3C}</updated>',
        '  <author><name>SUPUZZ</name><uri>https://game.supuzz.com/</uri></author>',
        '  <rights>© 2026 SUPUZZ</rights>',
    ]
    for key, cfg in L.items():
        a = cfg['article']
        url = 'https://game.supuzz.com' + cfg['articlePath']
        parts += [
            f'  <entry xml:lang="{cfg["htmlLang"]}">',
            f'    <title>{esc(a["h1"])}</title>',
            f'    <id>{url}</id>',
            f'    <link rel="alternate" type="text/html" href="{url}" hreflang="{cfg["htmlLang"]}"/>',
        ]
        for other, code in [('zh', 'zh-CN'), ('en', 'en'), ('ja', 'ja')]:
            if other == key:
                continue
            alt_url = 'https://game.supuzz.com' + L[other]['articlePath']
            parts.append(f'    <link rel="alternate" type="text/html" href="{alt_url}" hreflang="{code}"/>')
        parts += [
            f'    <published>{DATE_W3C}</published>',
            f'    <updated>{DATE_W3C}</updated>',
            f'    <summary type="text">{esc(a["desc"])}</summary>',
            f'    <category term="{esc(a["section"])}"/>',
            '  </entry>',
        ]
    parts.append('</feed>')
    out = ROOT / 'blog-feed.xml'
    out.write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print('已生成', out.relative_to(ROOT))


for key, cfg in L.items():
    for page, render in [('index', render_index), ('article', render_article)]:
        path = ROOT / PATHS[key][page]
        path.write_text(render(cfg, key), encoding='utf-8')
        print('已生成', path.relative_to(ROOT))
write_feed()
