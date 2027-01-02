# SUPUZZ 田园 · 游戏落地页（原 Little Field Site）

**SUPUZZ 田园**（英文 **SUPUZZ Garden**，副标题 *Create Your Little World*，原名《田野之间 Little Field》）的**静态落地页站点**。

> 更名兼容：页面 URL 不变，首页 Title 保留 `(Little Field)`，描述与结构化数据保留 `alternateName`（Little Field / 田野之间）；游戏存档、埋点键名与仓库目录名一律未改。

| 域名 | 谁在伺服 | 角色 |
| --- | --- | --- |
| <https://game.supuzz.com/> | GitHub Pages（DNS `CNAME → supuzz.github.io`） | **官网**，canonical 指向这里 |
| <https://game.supuzz.cn/> | 阿里云 ECS | 页面 301 到 `.com`；只保留游戏与接口（游戏真正的容器） |

两边是同一份源码，push 后自动发 Pages；`.cn` 那份只在需要更新 `/analytics.js` 时手动发（见「发布」）。

英文在根目录、中文在 `zh-CN/`、日文在 `ja/`；三语页面结构对应。站点默认语言是英文，页面与 sitemap 的 `x-default` 统一指向英文根路径版本。旧 `/en/` 地址保留为跳转页；旧中文根目录长文（`farming-game.html` 等）跳转到 `/zh-CN/` 对应页。顶栏与底栏拆成两个独立组件 `components/toolbar.js`（品牌、主导航含首页 / 博客 / 田园图鉴 / 游戏更新日志、语言切换、游玩按钮、移动端折叠菜单）与 `components/footer.js`（深墨绿三列页脚：品牌 + tagline + 游玩按钮、「探索」站内导航、「更多」含 SUPUZZ Store / 意见反馈 / 隐私说明 / Cookie 设置，底行版权与邮箱），共用 `.site-bar` 样式；两者按 `<html lang>` 取三语文案，底栏不含语言切换。页面里只保留 `data-chrome` 占位。博客专栏（`blog.html`）与文章同样有三语版本，入口放在主导航、三个首页的卡片和页脚。博客页面带完整 SEO（三语 hreflang、Article / FAQPage / ItemList 结构化数据、正文配图、要点速览与常见问题），sitemap 为文章页声明 image 扩展，`blog-feed.xml` 提供 Atom 订阅；三语文案与 feed 由 `scripts/gen_blog_pages.py` 统一生成。

本仓库只负责**页面本身**：介绍页、田园图鉴、玩法长文、隐私政策、样式、图标与埋点脚本。游戏运行包与后台管理仍然由 `feedback-server`（`api.supuzz.cn`）提供，本仓库不包含任何后端代码。

## 技术形态

- 纯静态 HTML + CSS + 原生 JS，**没有构建步骤**。
- `scripts/stage.sh` 按白名单把站点文件复制到 `dist/`，两个部署目标都上传 `dist/`。
- 发布：push 到 `main` 自动发 GitHub Pages；改 `.cn` 侧时用 `bash scripts/deploy.sh`。没有构建步骤。

## 目录结构

```
.
├── index.html                  # 英文首页（默认语言，落地页主体）
├── guide.html                  # 英文图鉴（种植/动物/经营说明）
├── changelog.html              # 英文游戏更新日志（按日期归纳客户端改动）
├── blog.html                   # 英文博客专栏页
├── blog-coral-reef.html        # 英文博客文章：搭建珊瑚海底世界
├── blog-feed.xml               # 博客 Atom feed（三语文章）
├── guide.js                    # 图鉴页交互
├── privacy.html                # 英文隐私政策
├── zh-CN/                      # 中文版（同结构 + farming-game / farm-ipo / money-basics 等中文长文）
├── ja/                         # 日文版（index / guide / changelog / blog / privacy）
├── en/                         # 旧英文地址跳转页（兼容），不再放正文
├── assets/                     # 图标与游戏截图（来源见 assets/README.md）
├── site.css / comic.css / stories.css
├── site.js                     # 首页与页面交互
├── components/
│   ├── toolbar.js              # 顶栏组件（含语言切换，页面里留 data-chrome="toolbar" 占位）
│   ├── footer.js               # 底栏组件（不含语言切换；底行：版权 + Feedback / 隐私 / Cookie 设置 / 邮箱）
│   ├── consent.js              # Cookie 同意横幅 + 同意后加载 GTM（<head> 同步引入，全站唯一 GTM 注入点）
│   ├── feedback.js             # 页脚 Feedback 弹窗（提交到 api.supuzz.cn/api/feedback）
│   └── changelog.js            # 更新日志分页（每页 15 个版本，?page=N，渐进增强）
├── analytics.js                # 访问与转化埋点
├── robots.txt / sitemap.xml
├── ops/nginx/                  # game.supuzz.cn 的 Nginx 配置与切换说明
├── scripts/stage.sh            # 组装 dist/（白名单，两个目标共用）
├── scripts/deploy.sh           # 上传 dist/ 到 ECS
└── scripts/check-links.py      # 链接与 sitemap 自检
```

## 与后端的边界

`.cn` 上仍然保留游戏、接口与共享体验路径（其余页面一律 301 到 `.com`），所以动态能力写成 `.cn` 的绝对地址：

| 地址 | 用途 | 由谁提供 |
| --- | --- | --- |
| `https://game.supuzz.cn/play/` | 网页版游戏入口（当前加密发布包） | feedback-server |
| `https://game.supuzz.cn/release.json` | 当前网页版版本；落地页据此解除按钮禁用 | feedback-server |
| `https://game.supuzz.cn/api/game/events` | 点击/加载事件埋点 | feedback-server |
| `https://game.supuzz.cn/api/game/play/*` | 游玩时长、搭建摘要与预览状态 | feedback-server |
| `https://game.supuzz.cn/api/game/preview?token=...` | 后台只读游戏预览数据 | feedback-server |
| `https://api.supuzz.cn/admin/*` | 后台（游戏发布、统计、玩家情况） | feedback-server，游戏域名上 404 |
| `https://api.supuzz.cn/api/feedback` | 页脚 Feedback 弹窗 → 后台反馈列表（brand=supuzz-garden, domain=game.supuzz.com, source=game-feedback） | feedback-server |

`.cn` 上不会被重定向、必须留在本机的只有：

| 路径 | 为什么不能跳 |
| --- | --- |
| `/play/` | 游戏的真实 origin，存档、CSP 都绑在这里 |
| `/api/*` | 埋点与游戏接口 |
| `/analytics.js` | `/play/` 的 CSP 是 `script-src 'self'`，跳到 `.com` 会被拦掉 |
| `/release.json` | 落地页靠它判断版本；取不到就一直是"按钮置灰"状态 |

四条硬规则：

1. **站内页面链接用根路径**（`/guide.html`），**后端能力用 `.cn` 绝对地址**。两者不能混。
2. 埋点在 `.com` 上是**跨域**上报，浏览器会先发 `OPTIONS` 预检。`game.supuzz.cn` 的 Nginx 已放行统计相关 location 的 `OPTIONS`（见 `ops/nginx/littlefield.inc`），删掉就会静默丢统计。
3. `/analytics.js` 在 `.cn` 上**不能**参与 301（见上表）。`ops/nginx/littlefield.inc` 里它是单独的 `location =`。
4. `analytics.js` 会按 `location.hostname` 选接口地址：`.cn` 走同源，其它域名跨域到 `.cn`。它同时被后端注入到 `/play/` 的 HTML 里，改名或移动会同时影响两边。

`sitemap.xml` 只列 `game.supuzz.com` 同源页面（Google 要求 sitemap 里的 `<loc>` 与 sitemap 同 host）；`/play/` 在 `.cn` 上，靠站内链接发现，不写进 `.com` 的 sitemap。改页面时同步更新对应 `<lastmod>`。

Google SEO 的固定配置：

- 可索引页都带 `<meta name="robots" content="max-image-preview:large">`，允许 Google 展示大图预览。
- 首页 JSON-LD 同时有 `WebSite`（站名 / `alternateName`）与 `VideoGame`；长文用 `Article` + `BreadcrumbList`。
- `privacy.html` 用页面内的 `noindex`，**不要**在 `robots.txt` 里 `Disallow`，否则 Google 抓不到 noindex。
- canonical / `og:url` / `hreflang` / sitemap 全部指向 `https://game.supuzz.com`，`.cn` 只做游戏与接口。

Search Console 的站点验证、sitemap 提交和 URL 检查属于账号操作，不在仓库内；代码侧只保证可抓取、可索引和结构化数据正确。

## 本地预览

静态站点起个本地服务器即可（不要用 `file://` 打开，绝对路径会失效）：

```bash
python3 -m http.server 4173
# 打开 http://127.0.0.1:4173/
```

本地预览时指向 `.cn` 的游戏链接会真的连到线上，其余资源都在本地。

## 自检

```bash
python3 scripts/check-links.py   # 站内链接 + sitemap 地址是否都指向真实文件
bash scripts/stage.sh            # 生成 dist/，可顺带检查上线文件清单
```

`deploy.sh` 会先跑它，不通过就不上传。

## 发布

**自动（GitHub Pages → `game.supuzz.com`）**

push 到 `main` 触发 `.github/workflows/deploy.yml`：链接自检 → `scripts/stage.sh` 生成 `dist/` → 只上传 `dist/` 发布。不需要任何 Secrets。

首次使用要在仓库 Settings → Pages 把 **Source 设为 GitHub Actions**。没启用时工作流不会报错，只在日志里提示后跳过。

提交当前分支后，可以用本地脚本做发布前检查和推送：

```bash
node scripts/release.cjs          # 检查当前提交的链接与 dist 清单，然后 push
node scripts/release.cjs --dry-run
```

脚本在临时 worktree 中检查当前提交，工作区里未提交的改动不会进入检查或发布。`--dry-run` 只检查、不推送。

**手动（阿里云 → `game.supuzz.cn`）**

```bash
bash scripts/deploy.sh
```

`.cn` 现在只服务 `/analytics.js`（其余路径 301 到 `.com`），所以平时用不到；只有改了 `analytics.js`、或需要回滚页面时才跑。第一次用要 `cp deploy.env.example .env.deploy` 填服务器地址（不入库）。

Nginx 配置在 `ops/nginx/`，**不会自动下发**——改配置要手动替换并 `nginx -t`，见 [ops/README.md](ops/README.md)。

## 域名与存档

- 官网在 `game.supuzz.com`（Pages），游戏跑在 `game.supuzz.cn`（阿里云），两者是**不同 origin**。
- 玩家存档（localStorage）绑定 `game.supuzz.cn`。**不要为了命名好看把它换到 `box.supuzz.com` 之类的新域名**——2026-11-02 评估过，会让约 155 台设备（30 天）的农场归零，已决定不迁。

## 发布游戏新版本

与改页面无关：登录 <https://api.supuzz.cn/admin/login> → **游戏发布**，上传加密游戏 ZIP。版本号从 ZIP 内的 `version.txt` 自动读取，无需填写；落地页的版本号与 `/play/` 入口会自动指向新版本，本仓库无需改动，也无需重新部署。

页面与游戏版本是两条独立的发布链路。

## 维护约定

见 [AGENTS.md](AGENTS.md)：新增页面要三语同步、补 `sitemap.xml`、不能直接依赖后端模板变量等。
