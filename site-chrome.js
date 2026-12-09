/* site-chrome.js — 顶部工具栏与底部栏共用的单一组件。
 *
 * 本站没有构建步骤，所以把两处 chrome 收进同一个零依赖脚本：
 * 页面里只保留 <div data-chrome="toolbar|footer"> 占位，内容和样式都在这里定义。
 * 改一次就全站生效，顶部与底部用完全相同的 .site-bar 样式与导航模块。
 *
 * 语言跟着 <html lang> 走；语言切换链接按当前页面同页对应，
 * 长文页面在其他语言没有译版，切到对应语言首页。
 */
(() => {
  'use strict';

  const PREFIX = { 'zh-CN': '', 'en': '/en', 'ja': '/ja' };

  const COPY = {
    'zh-CN': {
      prefix: '', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN',
      navLabel: '主导航', footerNavLabel: '页脚导航',
      home: '首页', guide: '田园图鉴', changelog: '游戏更新日志', blog: '博客', privacy: '隐私说明',
      play: '开始种田', playShort: '开始', menuLabel: '打开菜单',
      tagline: '留一点时间，给慢慢生长的生活。',
      playLang: 'zh-CN',
      others: [
        { code: 'ja', label: '日本語', title: '切换到日语' },
        { code: 'en', label: 'EN', title: 'Switch to English' }
      ]
    },
    en: {
      prefix: '/en', brand: 'SUPUZZ Garden', brandSub: 'CREATE YOUR LITTLE WORLD',
      navLabel: 'Main navigation', footerNavLabel: 'Footer navigation',
      home: 'Home', guide: 'Field guide', changelog: 'Game changelog', blog: 'Blog', privacy: 'Privacy',
      play: 'Play now', playShort: 'Play', menuLabel: 'Open menu',
      tagline: 'A little time for a slower, greener life.',
      playLang: 'en',
      others: [
        { code: 'zh-CN', label: '中文', title: '切换到中文' },
        { code: 'ja', label: '日本語', title: '日本語に切り替える' }
      ]
    },
    ja: {
      prefix: '/ja', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN',
      navLabel: 'メインナビゲーション', footerNavLabel: 'フッターナビゲーション',
      home: 'ホーム', guide: 'フィールド図鑑', changelog: 'ゲーム更新履歴', blog: 'ブログ', privacy: 'プライバシー',
      play: '遊ぶ', playShort: '遊ぶ', menuLabel: 'メニューを開く',
      tagline: 'ゆっくり育つ暮らしに、少しの時間を。',
      playLang: 'en', // 游戏本体只有 zh-CN / en，日语页显式走英文界面
      others: [
        { code: 'zh-CN', label: '中文', title: '切换到中文' },
        { code: 'en', label: 'EN', title: 'Switch to English' }
      ]
    }
  };

  const PORTABLE = { 'index.html': 1, 'guide.html': 1, 'changelog.html': 1, 'blog.html': 1, 'blog-coral-reef.html': 1, 'privacy.html': 1 };

  function currentFile() {
    const seg = location.pathname.replace(/\/+$/, '').split('/').pop() || 'index';
    return /\.html$/.test(seg) ? seg : 'index.html';
  }

  function linkFor(prefix, file) {
    return file === 'index.html' ? prefix + '/' : prefix + '/' + file;
  }

  function langLink(code, file) {
    return linkFor(PREFIX[code], PORTABLE[file] ? file : 'index.html');
  }

  function activeKey(file) {
    if (file === 'guide.html') return 'guide';
    if (file === 'changelog.html') return 'changelog';
    if (file === 'blog.html' || file === 'blog-coral-reef.html') return 'blog';
    return file === 'index.html' ? 'home' : '';
  }

  function modules(cfg, file, withPrivacy) {
    const active = activeKey(file);
    const item = (key, label) => {
      const current = active === key;
      return '<a class="nav-module' + (current ? ' is-active' : '') + '" href="' +
        linkFor(cfg.prefix, key + '.html') + '"' + (current ? ' aria-current="page"' : '') +
        '>' + label + '</a>';
    };
    return item('home', cfg.home) + item('blog', cfg.blog) + item('guide', cfg.guide) +
      item('changelog', cfg.changelog) + (withPrivacy ? item('privacy', cfg.privacy) : '');
  }

  function langLinks(cfg, file) {
    return cfg.others.map(o =>
      '<a class="nav-lang" href="' + langLink(o.code, file) + '" hreflang="' + o.code +
      '" lang="' + o.code + '" title="' + o.title + '">' + o.label + '</a>'
    ).join('');
  }

  function playLink(cfg) {
    return '<a class="nav-play" href="https://game.supuzz.cn/play/?lang=' + cfg.playLang +
      '" data-game-event="web_launch" aria-disabled="true" tabindex="-1">' +
      '<span class="nav-play-full">' + cfg.play + '</span>' +
      '<span class="nav-play-short">' + cfg.playShort + '</span> <span aria-hidden="true">↗</span></a>';
  }

  function menu(cfg, file) {
    return '<details class="nav-menu"><summary aria-label="' + cfg.menuLabel +
      '"><span aria-hidden="true">☰</span></summary><div class="nav-menu-items">' +
      modules(cfg, file, false) + '</div></details>';
  }

  function brand(cfg, file) {
    return '<a class="brand" href="' + linkFor(cfg.prefix, 'index.html') +
      '" aria-label="' + cfg.brand + '"><img src="/assets/icon.svg" alt="" width="32" height="32">' +
      '<span>' + cfg.brand + '<small>' + cfg.brandSub + '</small></span></a>';
  }

  function render(kind, cfg, file) {
    const nav = modules(cfg, file, kind === 'footer') + langLinks(cfg, file) + playLink(cfg) +
      (kind === 'toolbar' ? menu(cfg, file) : '');
    const tagline = kind === 'footer' ? '<p class="site-bar-tagline">' + cfg.tagline + '</p>' : '';
    const copyright = kind === 'footer' ? '<span class="site-bar-copy">© 2026 SUPUZZ</span>' : '';
    const tag = kind === 'toolbar' ? 'header' : 'footer';
    return '<' + tag + ' class="site-bar site-bar--' + kind + '" data-chrome-root="' + kind + '">' +
      '<div class="wrap site-bar-inner">' + brand(cfg, file) + tagline +
      '<nav class="site-nav" aria-label="' + (kind === 'footer' ? cfg.footerNavLabel : cfg.navLabel) +
      '">' + nav + copyright + '</nav></div></' + tag + '>';
  }

  function mount() {
    const cfg = COPY[document.documentElement.lang] || COPY['zh-CN'];
    const file = currentFile();
    document.querySelectorAll('[data-chrome]').forEach(el => {
      const kind = el.getAttribute('data-chrome');
      if (kind === 'toolbar' || kind === 'footer') el.outerHTML = render(kind, cfg, file);
    });
  }

  // defer 脚本执行时 DOM 已解析完，直接挂载，保证 site.js 的异步回调能找到所有 [data-game-event]。
  mount();
})();
