/* components/footer.js — 底部栏组件（独立、零依赖）。
 *
 * 页面里只留 <div data-chrome="footer"> 占位（内含 noscript 静态链接做兜底）。
 * 语言取自 <html lang>：zh-CN / en / ja，决定文案、站内前缀与进入游戏的 lang。
 * 结构（深墨绿底）：
 *   主区 .site-foot-main 三列：品牌 + tagline + Play 按钮 | 「探索」站内导航 |
 *       「更多」SUPUZZ Store、Feedback（弹窗，components/feedback.js）、隐私说明、
 *       Cookie 设置（弹窗，components/consent.js）；
 *   底行 .site-foot-base：版权 + 联系邮箱。
 * 底栏不提供语言切换（切换只在顶栏 toolbar.js）；品牌链接回当前语言首页。
 */
(() => {
  'use strict';

  const CONTACT_EMAIL = 'atmanpro@163.com';

  const COPY = {
    'zh-CN': {
      prefix: '/zh-CN', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN', logoAlt: 'SUPUZZ 田园网站图标',
      footerNavLabel: '页脚导航', exploreTitle: '探索田园', moreTitle: '更多',
      home: '首页', guide: '田园图鉴', changelog: '游戏更新日志', blog: '博客',
      privacy: '隐私说明', store: 'SUPUZZ Store', feedback: '意见反馈', cookies: 'Cookie 设置',
      socialLabel: '关注 SUPUZZ',
      play: '开始种田', playShort: '开始',
      tagline: '留一点时间，给慢慢生长的生活。',
      playLang: 'zh-CN'
    },
    en: {
      prefix: '', brand: 'SUPUZZ Garden', brandSub: 'CREATE YOUR LITTLE WORLD', logoAlt: 'SUPUZZ Garden site icon',
      footerNavLabel: 'Footer navigation', exploreTitle: 'Explore', moreTitle: 'More',
      home: 'Home', guide: 'Field guide', changelog: 'Game changelog', blog: 'Blog',
      privacy: 'Privacy', store: 'SUPUZZ Store', feedback: 'Feedback', cookies: 'Cookie settings',
      socialLabel: 'Follow SUPUZZ',
      play: 'Play now', playShort: 'Play',
      tagline: 'A little time for a slower, greener life.',
      playLang: 'en'
    },
    ja: {
      prefix: '/ja', brand: 'SUPUZZ 田园', brandSub: 'SUPUZZ GARDEN', logoAlt: 'SUPUZZ ガーデンのサイトアイコン',
      footerNavLabel: 'フッターナビゲーション', exploreTitle: 'サイト案内', moreTitle: 'その他',
      home: 'ホーム', guide: 'フィールド図鑑', changelog: 'ゲーム更新履歴', blog: 'ブログ',
      privacy: 'プライバシー', store: 'SUPUZZ Store', feedback: 'フィードバック', cookies: 'Cookie 設定',
      socialLabel: 'SUPUZZ をフォロー',
      play: '遊ぶ', playShort: '遊ぶ',
      tagline: 'ゆっくり育つ暮らしに、少しの時間を。',
      playLang: 'ja' // 游戏本体内置日语界面，日语页直接用 ja 进入
    }
  };

  // 底部「SUPUZZ Store」入口：指向品牌玩具商店 supuzz.com，只在页脚出现。
  const STORE_URL = 'https://supuzz.com/?ref=game-footer';

  // 社媒入口沿用 supuzz.com 品牌站的同一批账号与图标（X / TikTok / Reddit / YouTube）。
  const SOCIAL = [
    { href: 'https://x.com/SupuzzBrand', label: 'X: @SupuzzBrand', icon: '<path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.64 7.584H.47l8.6-9.835L0 1.154h7.594l5.243 6.932zM17.61 20.644h2.039L6.486 3.24H4.298z"></path>' },
    { href: 'https://www.tiktok.com/@supuzz_us', label: 'TikTok: @supuzz_us', icon: '<path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"></path>' },
    { href: 'https://www.reddit.com/r/SUPUZZ/', label: 'Reddit: r/SUPUZZ', icon: '<path fill-rule="evenodd" d="M22 12.14a2.19 2.19 0 0 0-3.72-1.57c-1.51-1.08-3.58-1.78-5.88-1.87L13.4 4l3.27.69a1.58 1.58 0 1 0 .15-.78l-3.65-.78a.34.34 0 0 0-.4.26L11.65 8.7c-2.35.07-4.47.77-6.01 1.87a2.19 2.19 0 1 0-2.41 3.57 3.7 3.7 0 0 0-.06.67c0 3.37 3.93 6.1 8.78 6.1s8.78-2.73 8.78-6.1c0-.23-.02-.45-.06-.67A2.19 2.19 0 0 0 22 12.14ZM6.93 13.95a1.58 1.58 0 1 1 3.16 0 1.58 1.58 0 0 1-3.16 0Zm8.75 4.14c-1.07 1.07-3.12 1.14-3.72 1.14-.61 0-2.66-.07-3.73-1.14a.41.41 0 0 1 .58-.58c.69.69 2.13.93 3.15.93s2.46-.24 3.15-.93a.41.41 0 0 1 .57.58Zm-.27-2.56a1.58 1.58 0 1 1 0-3.16 1.58 1.58 0 0 1 0 3.16Z"></path>' },
    { href: 'https://www.youtube.com/@supuzz-studio', label: 'YouTube: @supuzz-studio', icon: '<path fill-rule="evenodd" d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.546 12 3.546 12 3.546s-7.505 0-9.377.504A3.016 3.016 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.504 9.376.504 9.376.504s7.505 0 9.377-.504a3.016 3.016 0 0 0 2.121-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.546 15.568V8.432L15.818 12z"></path>' },
  ];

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

  function activeKey(file) {
    if (file === 'guide.html') return 'guide';
    if (file === 'changelog.html') return 'changelog';
    if (file === 'blog.html' || /^blog-/.test(file)) return 'blog';
    if (file === 'privacy.html') return 'privacy';
    return file === 'index.html' ? 'home' : '';
  }

  // 站内导航列：四色主导航，当前页高亮。
  function exploreList(cfg, file) {
    const active = activeKey(file);
    const item = (key, label) => {
      const current = active === key;
      const target = key === 'home' ? 'index.html' : key + '.html';
      return '<li><a class="site-foot-link' + (current ? ' is-active' : '') + '" href="' +
        linkFor(cfg.prefix, target) + '"' + (current ? ' aria-current="page"' : '') +
        '>' + label + '</a></li>';
    };
    return item('home', cfg.home) + item('blog', cfg.blog) + item('guide', cfg.guide) +
      item('changelog', cfg.changelog);
  }

  // 「更多」列：外部商店 + 反馈 / 隐私 / Cookie 三个合规入口。
  function moreList(cfg, file) {
    const privacyCurrent = file === 'privacy.html';
    return '<li><a class="site-foot-link" href="' + STORE_URL + '" target="_blank" rel="noopener">' +
      cfg.store + '</a></li>' +
      '<li><button type="button" class="site-foot-link" data-feedback-open>' + cfg.feedback + '</button></li>' +
      '<li><a class="site-foot-link' + (privacyCurrent ? ' is-active' : '') + '" href="' + cfg.prefix +
        '/privacy.html"' + (privacyCurrent ? ' aria-current="page"' : '') + '>' + cfg.privacy + '</a></li>' +
      '<li><button type="button" class="site-foot-link" data-consent-open>' + cfg.cookies + '</button></li>';
  }

  // 页面加载了 site.js 时由它按 release.json 决定能否游玩（先禁用，拿到发布信息再放开）；
  // 没加载 site.js 的页面（如隐私说明）直接用静态 href，不要停在禁用外观。
  function hasSiteScript() {
    return !!document.querySelector('script[src$="/site.js"], script[src="site.js"]');
  }

  // 底栏的 Play 按钮只渲染一枚完整文案（小屏不换短标签），类名仍走 .nav-play。
  function playLink(cfg) {
    const gate = hasSiteScript() ? ' aria-disabled="true" tabindex="-1"' : '';
    return '<a class="nav-play" href="https://game.supuzz.cn/play/?lang=' + cfg.playLang +
      '" data-game-event="web_launch"' + gate + '>' + cfg.play + '</a>';
  }

  function brand(cfg) {
    return '<a class="brand" href="' + linkFor(cfg.prefix, 'index.html') +
      '" aria-label="' + cfg.brand + '"><img src="/assets/icon.svg" alt="' + cfg.logoAlt + '" width="38" height="38">' +
      '<span>' + cfg.brand + '<small>' + cfg.brandSub + '</small></span></a>';
  }

  function social(cfg) {
    return '<ul class="site-foot-social" aria-label="' + cfg.socialLabel + '">' +
      SOCIAL.map(s => '<li><a href="' + s.href + '" target="_blank" rel="noopener noreferrer" aria-label="' +
        s.label + '" title="' + s.label + '"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" ' +
        'viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">' + s.icon +
        '</svg></a></li>').join('') + '</ul>';
  }

  function column(title, list, lang) {
    return '<div class="site-foot-col"><h2 class="site-foot-title">' + title + '</h2>' +
      '<ul class="site-foot-list">' + list + '</ul></div>';
  }

  function render(cfg, file) {
    return '<footer class="site-bar site-bar--footer" data-chrome-root="footer">' +
      '<div class="wrap site-foot-main">' +
        '<div class="site-foot-brand">' + brand(cfg) +
          '<p class="site-foot-tagline">' + cfg.tagline + '</p>' + playLink(cfg) + social(cfg) +
        '</div>' +
        column(cfg.exploreTitle, exploreList(cfg, file)) +
        column(cfg.moreTitle, moreList(cfg, file)) +
      '</div>' +
      '<div class="wrap site-foot-base">' +
        '<span class="site-foot-copy">© 2026 SUPUZZ</span>' +
        '<a class="site-foot-mail" href="mailto:' + CONTACT_EMAIL + '">' + CONTACT_EMAIL + '</a>' +
      '</div></footer>';
  }

  function mount() {
    document.querySelectorAll('[data-chrome="footer"]').forEach(el => {
      el.outerHTML = render(resolveLang(), currentFile());
    });
  }

  // defer 脚本执行时 DOM 已解析完，直接挂载，保证 site.js 的异步回调能找到所有 [data-game-event]。
  mount();
})();
