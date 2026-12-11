# 网站漫画版图片

游戏图片来自 FieldApp `main` 的漫画版（提交 `3dbcad0`）实际 WebGL 渲染，截取时仅隐藏界面，没有添加游戏中不存在的角色或建筑。截图浏览器使用临时本机存档与固定镜头，不影响玩家存档。

- `farm-comic.jpg`：1440×1080，首页主视觉。
- `farm-cultivate.jpg`、`farm-explore.jpg`、`farm-build.jpg`：720×480，分别展示菜田、池塘与农舍，中英文首页共用。
- `farm-preview.jpg`：1200×630，分享卡片与文章结构化数据使用的农场全景。
- `coral-reef-cover.jpg`：1200×630，博客《如何搭建珊瑚海底世界，还有各种鱼》的封面与 og:image；从用户提供的 1209.mp4 游戏录屏第 6 秒抽帧、裁切并压缩，未添加游戏中不存在的元素。同一张图用于博客正文封面、og:image、sitemap 的 image 扩展与 Atom feed。
- `farming-start-cover.jpg`、`fishing-cover.jpg`：1200×630，博客《种田新手经营路线》与《渔场捕鱼玩法》的封面与 og:image；分别由本目录 `farm-cultivate.jpg`（菜田）与 `farm-explore.jpg`（池塘）居中裁成 16:9 后放大压缩，未添加游戏中不存在的元素。
- `crab-secret-cover.jpg`：1200×630，博客《红蟹的秘密》的封面与 og:image；由游戏 `preview/crab-water.png`（红蟹在水面散步的真实截图）裁掉顶部说明条、居中裁成 16:9 后放大压缩，未添加游戏中不存在的元素。
- `guide/*.png`：54 张 128×128 物品缩略图，田园图鉴卡片配图。全部由游戏 `SUPUZZ-Garden/little-field` 的建造面板缩略图接口 `thumbnail(type)` 实时渲染 3D 模型导出（无头浏览器加载游戏、逐 type 调接口、存 dataURL），涵盖农田、建筑、树木、装饰、宠物与铁轨；与游戏内看到的物品完全一致，未手绘或添加游戏里不存在的元素。文件名即游戏内部 type（如 `cottage.png`、`clownfish.png`、`railTrain.png`）。作物（carrot/wheat/cabbage/pumpkin）是程序化 mesh、不在建造面板体系内、没有独立缩略图，图鉴里用手绘 SVG。游戏加新物品时需重新导出对应缩略图，流程见根目录 `AGENTS.md`。
- `icon.svg`：保留幼苗标识，改为麦穗黄色底、森林绿叶片与深棕墨线。
- `favicon-16x16.png`、`favicon-32x32.png`、`favicon-192.png`、`favicon-512.png`、`apple-touch-icon.png`：由 `icon.svg` 栅格化，供浏览器标签页、收藏夹、iOS 主屏与 PWA 使用；根目录 `favicon.ico` 内含 16/32/48 三种尺寸，兼容只请求 `/favicon.ico` 的浏览器。改图标时重新生成这一组文件。
- `countryside.svg`：网站原生矢量天空、云朵与远山背景。

图片已压缩为 JPEG，玩法卡片使用延迟加载，首屏主图优先加载。新增文件需要同时登记到 `src/game-publishing.ts` 的 `SITE_FILES`，才能通过生产路由访问。这个说明文件不在公开白名单中。
