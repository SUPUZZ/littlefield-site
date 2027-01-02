/* components/toolbar.js — 顶部工具栏组件（独立、零依赖）。
 *
 * 页面里只留 <div data-chrome="toolbar"> 占位（内含 noscript 静态链接做兜底）。
 * 语言取自 <html lang>：zh-CN / en / ja，决定文案、站内前缀、语言切换目标与进入游戏的 lang。
 * 语言切换收成「显示当前语言」的下拉，链接按当前页面同页对应，长文没有译版时回对应语言首页。
 */
(() => {
  'use strict';

  const COPY = {
    'zh-CN': {
      code: 'zh-CN', current: '中文', switchLabel: '切换语言',
      prefix: '/zh-CN', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN', logoAlt: 'SUPUZZ 田园网站图标',
      navLabel: '主导航',
      home: '首页', guide: '田园图鉴', changelog: '游戏更新日志', blog: '博客',
      play: '开始种田', playShort: '开始', menuLabel: '打开菜单',
      playLang: 'zh-CN',
      others: [
        { code: 'ja', label: '日本語', title: '切换到日语' },
        { code: 'en', label: 'EN', title: 'Switch to English' }
      ]
    },
    en: {
      code: 'en', current: 'EN', switchLabel: 'Switch language',
      prefix: '', brand: 'SUPUZZ Garden', brandSub: 'CREATE YOUR LITTLE WORLD', logoAlt: 'SUPUZZ Garden site icon',
      navLabel: 'Main navigation',
      home: 'Home', guide: 'Field guide', changelog: 'Game changelog', blog: 'Blog',
      play: 'Play now', playShort: 'Play', menuLabel: 'Open menu',
      playLang: 'en',
      others: [
        { code: 'zh-CN', label: '中文', title: '切换到中文' },
        { code: 'ja', label: '日本語', title: '日本語に切り替える' }
      ]
    },
    ja: {
      code: 'ja', current: '日本語', switchLabel: '言語を切り替える',
      prefix: '/ja', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN', logoAlt: 'SUPUZZ ガーデンのサイトアイコン',
      navLabel: 'メインナビゲーション',
      home: 'ホーム', guide: 'フィールド図鑑', changelog: 'ゲーム更新履歴', blog: 'ブログ',
      play: '遊ぶ', playShort: '遊ぶ', menuLabel: 'メニューを開く',
      playLang: 'ja', // 游戏本体内置日语界面，日语页直接用 ja 进入
      others: [
        { code: 'zh-CN', label: '中文', title: '切换到中文' },
        { code: 'en', label: 'EN', title: 'Switch to English' }
      ]
    }
  };

  // 三语都有译版的页面：语言切换直接跳到同页；其余（中文长文等）回对应语言首页。
  const PORTABLE = { 'index.html': 1, 'guide.html': 1, 'changelog.html': 1, 'blog.html': 1, 'blog-coral-reef.html': 1, 'blog-farming-start.html': 1, 'blog-fishing.html': 1, 'blog-crab-secret.html': 1, 'blog-dinosaur-age.html': 1, 'blog-dinosaur-hatching.html': 1, 'privacy.html': 1 };

  function resolveLang() {
    const raw = (document.documentElement.lang || '').trim();
    if (COPY[raw]) return COPY[raw];
    const base = raw.split('-')[0].toLowerCase();
    if (base === 'zh') return COPY['zh-CN'];
    if (base === 'ja') return COPY.ja;
    return COPY.en; // 站点默认语言是英文
  }

  function currentFile() {
    const seg = location.pathname.replace(/\/+$/, '').split('/').pop() || 'index';
    return /\.html$/.test(seg) ? seg : 'index.html';
  }

  function linkFor(prefix, file) {
    return file === 'index.html' ? prefix + '/' : prefix + '/' + file;
  }

  function langLink(code, file) {
    return linkFor(COPY[code].prefix, PORTABLE[file] ? file : 'index.html');
  }

  function activeKey(file) {
    if (file === 'guide.html') return 'guide';
    if (file === 'changelog.html') return 'changelog';
    if (file === 'blog.html' || /^blog-/.test(file)) return 'blog';
    return file === 'index.html' ? 'home' : '';
  }

  function modules(cfg, file) {
    const active = activeKey(file);
    const item = (key, label) => {
      const current = active === key;
      const target = key === 'home' ? 'index.html' : key + '.html';
      return '<a class="nav-module' + (current ? ' is-active' : '') + '" href="' +
        linkFor(cfg.prefix, target) + '"' + (current ? ' aria-current="page"' : '') +
        '>' + label + '</a>';
    };
    return item('home', cfg.home) + item('blog', cfg.blog) + item('guide', cfg.guide) +
      item('changelog', cfg.changelog);
  }

  /* 语言切换只显示当前语言，点开才列出另外两种；顶栏在手机上才不会换行。 */
  function langSwitch(cfg, file) {
    const items = cfg.others.map(o =>
      '<a href="' + langLink(o.code, file) + '" hreflang="' + o.code +
      '" lang="' + o.code + '" title="' + o.title + '">' + o.label + '</a>'
    ).join('');
    return '<details class="nav-lang-switch"><summary class="nav-lang-current" aria-label="' +
      cfg.switchLabel + '"><span lang="' + cfg.code + '">' + cfg.current +
      '</span><span class="nav-lang-caret" aria-hidden="true">▾</span></summary>' +
      '<div class="nav-lang-items">' + items + '</div></details>';
  }

  // 页面加载了 site.js 时由它按 release.json 决定能否游玩（先禁用，拿到发布信息再放开）；
  // 没加载 site.js 的页面（如隐私说明）直接用静态 href，不要停在禁用外观。
  function hasSiteScript() {
    return !!document.querySelector('script[src$="/site.js"], script[src="site.js"]');
  }

  function playLink(cfg) {
    const gate = hasSiteScript() ? ' aria-disabled="true" tabindex="-1"' : '';
    return '<a class="nav-play" href="https://game.supuzz.cn/play/?lang=' + cfg.playLang +
      '" data-game-event="web_launch"' + gate + '>' +
      '<span class="nav-play-full">' + cfg.play + '</span>' +
      '<span class="nav-play-short">' + cfg.playShort + '</span></a>';
  }

  function menu(cfg, file) {
    return '<details class="nav-menu"><summary aria-label="' + cfg.menuLabel +
      '"><span aria-hidden="true">☰</span></summary><div class="nav-menu-items">' +
      modules(cfg, file) + '</div></details>';
  }

  function brand(cfg) {
    return '<a class="brand" href="' + linkFor(cfg.prefix, 'index.html') +
      '" aria-label="' + cfg.brand + '"><img src="/assets/icon.svg" alt="' + cfg.logoAlt + '" width="32" height="32">' +
      '<span>' + cfg.brand + '<small>' + cfg.brandSub + '</small></span></a>';
  }

  function render(cfg, file) {
    const nav = modules(cfg, file) + langSwitch(cfg, file) + playLink(cfg) + menu(cfg, file);
    return '<header class="site-bar site-bar--toolbar" data-chrome-root="toolbar">' +
      '<div class="wrap site-bar-inner">' + brand(cfg) +
      '<nav class="site-nav" aria-label="' + cfg.navLabel + '">' + nav + '</nav></div></header>';
  }

  function mount() {
    document.querySelectorAll('[data-chrome="toolbar"]').forEach(el => {
      el.outerHTML = render(resolveLang(), currentFile());
    });
  }

  // 同一时刻只展开一个下拉，避免手机上语言列表与汉堡菜单叠在一起。
  // toggle 事件不冒泡，所以用捕获阶段在 document 上监听。
  function enableExclusiveDetails() {
    document.addEventListener('toggle', e => {
      const el = e.target;
      if (!el || el.tagName !== 'DETAILS' || !el.open) return;
      if (!el.matches('.nav-lang-switch, .nav-menu')) return;
      document.querySelectorAll('.nav-lang-switch[open], .nav-menu[open]').forEach(other => {
        if (other !== el) other.open = false;
      });
    }, true);
  }

  // defer 脚本执行时 DOM 已解析完，直接挂载，保证 site.js 的异步回调能找到所有 [data-game-event]。
  mount();
  enableExclusiveDetails();
})();
