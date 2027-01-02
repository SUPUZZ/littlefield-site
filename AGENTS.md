# SUPUZZ 田园落地页 · 维护约定

本仓库是 `game.supuzz.com`（唯一主站）的静态落地页；`game.supuzz.cn` 只保留游戏与接口，其余页面 301 到 `.com`，**没有构建步骤**，push `main` 会自动经 `scripts/stage.sh` 生成 `dist/` 并发布到 GitHub Pages。

## 硬性边界

- 只写静态资源。不要引入打包器、框架、Node 构建流程或 `node_modules`；改完直接刷新浏览器就能看到效果。
- 不实现后端能力。`/play/`、`/api/*` 由 `feedback-server` 提供（在 `.cn` 上），`/shared/` 与 `/api/community/*` 由独立的 community-field 服务提供；这里只写指向它们的链接，不要在本仓库放同名目录去"接管"这些路径。
- 新增上线文件必须同时加进 `scripts/stage.sh` 的白名单，否则不会出现在 `dist/` 里。
- 不动 `analytics.js` 的接口路径与事件名（`apk_download`、`web_launch`、加载成功等）。后端在 `/play/` 的 HTML 里注入同一个文件，改动会同时影响落地页与游戏内统计；落地页的统计启动受 `consent.js` 同意门控（见下）。

## 域名与链接规则

- **canonical / og:url / og:image / hreflang / sitemap / robots 的 `Sitemap:` 一律用 `https://game.supuzz.com`**（主站）。
- **游戏必须用 `https://game.supuzz.cn/...` 绝对地址**（Pages 没有反向代理，写成 `/play/` 会 404）。
- 普通页面之间的跳转仍用根路径（`/guide.html`），因为两个域名都是同一份文件树。
- `sitemap.xml` 只能列 `game.supuzz.com` 同源页面（Google 要求 `<loc>` 与 sitemap 同 host）；`/play/` 在 `.cn` 上，靠站内链接发现，不要写进 `.com` 的 sitemap。改页面时同步更新 `<lastmod>`。
- `.cn` 上除 `/play/`、`/api/`、`/shared/`、`/analytics.js`、`/release.json` 外一律 301 到 `.com`。往 `.cn` 加任何"需要在 .cn 直接打开"的路径，都要先改 `ops/nginx/littlefield.inc`。

## 品牌命名

- 正式名：英文 **SUPUZZ Garden**，中文 **SUPUZZ 田园**；副标题 **Create Your Little World / 创造你的小小世界**。
- 历史名 **Little Field / 田野之间** 只用于兼容：首页 `<title>` 括号、meta description 的 “Formerly known as”、JSON-LD `alternateName`、首页更名说明与旧文标题后缀。不要在其他可见文案里混用。
- 内部标识不要跟着改名：`littlefield_*` 的 localStorage / 缓存键、`window.LittleField`、仓库与目录路径保持原样；埋点里的 `brandName` 必须使用 `supuzz-garden`（2026-12-16 起，后台 Brand.name / displayName 同步为 `supuzz-garden`）。

## 页面与语言

- 英文放在根目录，中文放在 `zh-CN/`，日文放在 `ja/`，三边**结构对应**：`index.html` ↔ `zh-CN/index.html` ↔ `ja/index.html`，`guide.html` / `changelog.html` / `privacy.html` 同理。导航栏四个模块固定为首页 / 博客 / 田园图鉴 / 游戏更新日志；移动端收进 `.nav-menu`。
- 站点默认语言是英文：英文根路径是正式页，`x-default` 一律指向英文根路径版本。旧 `/en/` 地址保留为跳转页（跳转到根路径同页）；旧中文根目录长文（`farming-game.html` 等）跳转到 `/zh-CN/` 对应页。根目录不再放中文正文。
- **顶栏与底栏是两个独立组件**：`components/toolbar.js`（顶栏：品牌、主导航、语言切换、游玩按钮、手机折叠菜单；吸顶，高度由 `site.css` 的 `--chrome-h` 控制：桌面 68px / 手机 58px，guide 页筛选条 `main .toolbar` 吸在它下方）与 `components/footer.js`（深墨绿底三列 + 底行：品牌 + tagline + 游玩按钮 /「探索」站内导航（首页 / 博客 / 田园图鉴 / 游戏更新日志）/「更多」（SUPUZZ Store、意见反馈、隐私说明、Cookie 设置）；底行 `.site-foot-base` 为版权 + 联系邮箱，链接类 `.site-foot-link`；品牌列下方 `.site-foot-social` 为 X / TikTok / Reddit / YouTube 四个图标，链接与 supuzz.com 品牌站同一批账号，改账号两侧一起改），各挂各的占位、各自带三语文案，共用 `.site-bar`，样式集中在 `site.css` 末尾「Chrome 重做」段并以 `.site-bar--toolbar` / `.site-bar--footer` 作用域写（权重高于 comic.css 里后加载的 `.site-bar` / `.brand` / `.nav-play` 旧规则）。页面里只留 `<div data-chrome="toolbar">` / `<div data-chrome="footer">` 占位（内含 `noscript` 静态链接做兜底），**不要在 HTML 里直接写 `<header>` / `<footer>`**。改菜单项、语言切换或游玩按钮只改组件，改样式只改 `.site-bar`。新增页面必须同时引入 `/components/toolbar.js` 与 `/components/footer.js` 并放上两个占位（顺序在 `site.js` 之前，`defer`）。两个组件都按 `<html lang>`（zh-CN / en / ja，未知回退英文）取文案与站内前缀；**底栏不提供语言切换**，切换只在顶栏。语言切换是 `.nav-lang-switch` 下拉（只显示当前语言，点开列出另外两种），不再是平铺全部语言；手机端只有 `.site-bar--toolbar` 强制单行（收紧 gap、缩小品牌、CTA 用短标签），底栏内容多仍允许换行。
- **Cookie 同意与第三方脚本**：全站不再在页面里内联 GTM。唯一注入点是 `components/consent.js`（放在 `<meta charset>` 之后、同步加载）：首次访问显示 Cookie 横幅，选「全部接受」写 `localStorage.lf_consent=granted` 后才注入 GTM（GTM-TP4GDHX4）；选「仅必要」（`denied`）时 GTM 不加载、`analytics.js` 也跳过本次统计；页脚「Cookie 设置」和任何 `[data-consent-open]` 可重开横幅改选，granted→denied 会清 Google Cookie 并刷新。新增页面/改生成器时必须保留 `/components/consent.js`，**不要再贴 GTM 内联脚本或 noscript iframe**；`analytics.js` 在没有 `window.LFConsent` 的环境（`/play/` 服务端注入）保持原行为。
- **反馈入口**：页脚「意见反馈」按钮带 `data-feedback-open`，弹窗由 `components/feedback.js` 提供，POST 到 `https://api.supuzz.cn/api/feedback`（`brandName=supuzz-garden`、`domain=game.supuzz.com`、`source=game-feedback`，`metadata` 带 lang/page），后台「反馈列表」直接可见；兜底邮箱 `atmanpro@163.com`。三语 `privacy.html` 必须保留 `#cookies`（Cookie 与同意）和「联系与反馈」两节，里面的 `[data-consent-open]` / `[data-feedback-open]` 按钮复用同一套组件。
- 改中文页的可见文案时同步改英文页与日文页；链接不要跨语言串。
- 博客专栏是 `blog.html`（栏目页）+ `blog-coral-reef.html`（文章页），三语各一份；入口放在主导航第四个模块、三个首页的文章卡片和页脚组件。新增博客文章要同步更新栏目页卡片、三语 hreflang、sitemap 和 `components/toolbar.js` 的 `PORTABLE`。
- 博客 SEO：文章页带 `Article` + `FAQPage` + `BreadcrumbList`，栏目页带 `Blog` + `ItemList` + `BreadcrumbList`；正文必须有封面图（三语 alt）、要点速览与常见问题，title / description / keywords 覆盖长尾搜索意图，`og:type` 按页面区分，`x-default` 统一指向英文版本。sitemap 里博客文章 URL 带 image 扩展；`blog-feed.xml` 是 Atom feed。
- 博客三语文案、页面与 feed 都由 `scripts/gen_blog_pages.py` 生成——这是**内容维护工具，不是构建步骤**，站点仍无构建流程。改文案改脚本再重跑 `python3 scripts/gen_blog_pages.py`；新增文章要同步栏目页卡片、sitemap（含 image）、feed 的 entry，以及 `scripts/stage.sh` 白名单（新增文件时）。
- **田园图鉴也是生成的，不要手改 `guide.html`**：权威数值来自游戏源码 `SUPUZZ-Garden/little-field`（`core.js` / `planning.js` / `evolution.js`）。流程：改游戏后跑 `node scripts/extract_guide_data.js <游戏源码目录>` 导出 `scripts/guide_data.json`，再跑 `python3 scripts/gen_guide_pages.py` 重建三语 guide 页面（`/guide.html`、`/zh-CN/guide.html`、`/ja/guide.html`）。图鉴卡片图 `assets/guide/<key>.png` 是从游戏 3D 模型渲染的真实缩略图（128×128，无静态源图）；作物（carrot/wheat/cabbage/pumpkin）没有独立模型，用 `gen_guide_pages.py` 里的手绘 SVG。游戏加新物品时要重新导出对应缩略图，否则卡片缺图。建筑按 `tier` 分六组，分组标题在 `BUILDING_GROUPS`。
- **进入游戏的链接必须显式带语言，与落地页语言一一对应**：中文页 `.../play/?lang=zh-CN`，英文页 `.../play/?lang=en`，日文页 `.../play/?lang=ja`。游戏本体内置 zh-CN / en / ja 三语界面（2026-12-11 起落地页已对齐）；`site.js` 的 `pageLang`、`components/toolbar.js` 与 `components/footer.js` 的 `playLang`、博客生成器的 `play_lang` 都按此映射，改语言映射时要一起改。
- **更新日志分页**：`changelog.html` / `zh-CN/` / `ja/` 三页引入 `components/changelog.js`（`defer`），把 `.changelog-list > li` 按 **每页 15 个版本** 切成页，页码记在 `?page=N`（越界自动纠正）；无 JS 时全部条目照常显示，所以新版本仍直接往 `<ol class="changelog-list">` 顶部追加即可，不用改脚本。分页条样式在 `site.css` 的 `.changelog-pager` 段。
- 游戏语言优先级是 `?lang` → localStorage → 浏览器语言 → 默认 zh-CN，不带参数时英文系统的人会直接进英文版。
- 新增可索引页面时：
  1. 在对应语言目录加 HTML；
  2. 更新 `sitemap.xml`（首页与图鉴带 `hreflang` 组，长文页面单独一条），并更新该页 `<lastmod>`；
  3. 可索引页加 `<meta name="robots" content="max-image-preview:large">`；
  4. 文章页补 `Article` + `BreadcrumbList` JSON-LD（参考现有长文）；
  5. `privacy.html` 用页面内 `noindex`，不要加 `robots.txt` 的 `Disallow`。
- 站内链接一律用根路径（以 `/` 开头），不要用相对路径——页面分布在根目录、`zh-CN/` 与 `ja/`，相对路径会串。

## 样式与资源

- 全站共享 `site.css`；`comic.css` 是漫画风覆盖层，加载在 `site.css` 之后，改视觉优先改这里。
- 玩法长文共用 `stories.css`；图鉴页用 `guide.js`。
- 图片放 `assets/`，新增图片先压到合适尺寸并补进 `assets/README.md` 的来源说明。
- 首页与图鉴页都有 `data-game-event="web_launch"` 埋点属性，新增游玩按钮时沿用该事件名，不要自造。`apk_download` 仅为历史事件保留，页面已不再提供 APK 下载。
- 移动端底部悬浮游玩条 `.mobile-download` 只放在三个首页（`<body class="has-mobile-download">`），内页不要加；CSS 靠这个 class 给首页底部留 110px 空间。游玩按钮仍走顶栏/底栏组件，内页不再单独放悬浮条。
- 页面上的版本号、按钮禁用态都由 `site.js` 拉 `/release.json` 决定。这个接口挂在 `.cn`，跨域取；取不到时按钮会**保持置灰**（不是样式坏了）。改 `site.js` 或 Nginx 时务必保留这条路径。
- 每个可收藏页面都要带完整图标组：根目录 `/favicon.ico`、`/assets/favicon-16x16.png`、`/assets/favicon-32x32.png`、`/assets/apple-touch-icon.png` 与 `/manifest.json`（英文页用 `/manifest.json`，中文页用 `/zh-CN/manifest.json`，日文页用 `/ja/manifest.json`）。只声明 SVG 图标时，部分浏览器和收藏夹不会显示图标；新增页面照抄首页 `<head>`。
- `/shared/` 由 Nginx 直接托管，后端不会注入统计。游戏构建里的 `shared-analytics.js` 只在路径以 `/shared/` 开头时加载本站 `/analytics.js`；`/play/` 仍由服务端注入。不要改成无条件加载，否则 `/play/` 会重复上报 PV。
- `.com` 上的埋点是跨域上报，依赖 `game.supuzz.cn` 的 Nginx 放行 `OPTIONS`；不要顺手把 `ops/nginx/littlefield.inc` 里统计相关 location 的 `limit_except` 改回只允许 POST。

## 提交前自检

- `python3 scripts/check-links.py` 必须通过（工作流第一步就是它，不通过不会发布）。
- `bash scripts/stage.sh` 后确认 `dist/` 里有你新增的文件。
- 本地 `python3 -m http.server 4173` 打开首页、图鉴、英文首页，确认没有 404 的样式/图片。
- `git diff --check` 无空白错误。
- 确认没有把 `.env.deploy`、`.DS_Store` 提交进来。
- 改了 `ops/nginx/` 不会随 push 生效：需要在服务器上手动替换并 `nginx -t`。
