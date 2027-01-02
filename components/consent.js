/* components/consent.js — Cookie 同意与第三方脚本加载（独立、零依赖）。
 *
 * 放在 <head> 里同步执行，是本站唯一注入 Google Tag Manager 的位置：
 *   - 首次访问：页面底部显示 Cookie 横幅，提供「全部接受 / 仅必要」两个选择；
 *   - 选择「全部接受」（localStorage 记 lf_consent=granted）后才注入 GTM；
 *   - 选择「仅必要」（lf_consent=denied）时页面保持完整可用，但不加载 GTM，
 *     analytics.js 也会看到 state !== 'granted' 而跳过本次访问统计；
 *   - 页脚「Cookie 设置」或任何 [data-consent-open] 元素可重新打开横幅修改选择；
 *     从「全部接受」改回「仅必要」时清理已知 Google Cookie 并刷新页面。
 *
 * 没有本脚本的页面（例如 game.supuzz.cn/play/ 的服务端注入页）行为保持不变。
 */
(() => {
  'use strict';

  const GTM_ID = 'GTM-TP4GDHX4';
  const STORAGE_KEY = 'lf_consent';
  const COPY = {
    'zh-CN': {
      prefix: '/zh-CN', title: 'Cookie 与隐私',
      text: '本站用必要存储记住你的选择并保证页面正常。只有在你同意后，才会启用 Google Tag Manager 与匿名访问统计，用来了解页面使用情况并衡量广告效果。',
      accept: '全部接受', essential: '仅必要', privacy: '隐私说明', close: '关闭',
      current: '当前选择：', currentAll: '全部接受', currentEssential: '仅必要'
    },
    en: {
      prefix: '', title: 'Cookies & privacy',
      text: 'We use essential storage to remember your choice and keep the page working. Only with your permission do we enable Google Tag Manager and anonymous visit statistics, to understand how the pages are used and measure our ads.',
      accept: 'Accept all', essential: 'Essential only', privacy: 'Privacy policy', close: 'Close',
      current: 'Current choice:', currentAll: 'Accept all', currentEssential: 'Essential only'
    },
    ja: {
      prefix: '/ja', title: 'Cookie とプライバシー',
      text: '当サイトは、選択の保存とページの動作に必要なストレージのみを常に使用します。同意いただいた場合に限り、Google Tag Manager と匿名のアクセス統計を有効にし、利用状況の把握と広告効果の測定に使用します。',
      accept: 'すべて同意', essential: '必須のみ', privacy: 'プライバシー', close: '閉じる',
      current: '現在の選択：', currentAll: 'すべて同意', currentEssential: '必須のみ'
    }
  };

  function resolveCopy() {
    const raw = (document.documentElement.lang || '').trim();
    if (COPY[raw]) return COPY[raw];
    const base = raw.split('-')[0].toLowerCase();
    if (base === 'zh') return COPY['zh-CN'];
    if (base === 'ja') return COPY.ja;
    return COPY.en;
  }

  const read = () => {
    try {
      const value = localStorage.getItem(STORAGE_KEY);
      return value === 'granted' || value === 'denied' ? value : null;
    } catch {
      return null;
    }
  };

  let current = read();
  const listeners = [];
  const emit = () => listeners.forEach(fn => { try { fn(current); } catch {} });

  function loadGtm() {
    if (window.__lfGtmLoaded) return;
    window.__lfGtmLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
    const first = document.getElementsByTagName('script')[0];
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtm.js?id=' + GTM_ID;
    first.parentNode.insertBefore(script, first);
  }

  // 撤回同意时：清掉本域名下已知的 Google 统计/广告 Cookie，再刷新页面确保 GTM 不再加载。
  function clearGoogleCookies() {
    const host = location.hostname;
    const domains = ['', host, '.' + host.replace(/^www\./, ''), '.supuzz.com'];
    const names = document.cookie.split(';').map(item => item.split('=')[0].trim()).filter(Boolean);
    const targets = names.filter(name => /^_(ga|gid|gat|gcl|gac|gbraid|wbraid|fbp|fbc)/.test(name));
    targets.forEach(name => {
      domains.forEach(domain => {
        document.cookie = name + '=; Max-Age=0; path=/' + (domain ? '; domain=' + domain : '');
      });
    });
  }

  let ui = null;
  function ensureUI() {
    if (ui) return ui;
    const c = resolveCopy();
    const el = document.createElement('div');
    el.className = 'lf-consent';
    el.id = 'lf-consent';
    el.hidden = true;
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-modal', 'false');
    el.setAttribute('aria-labelledby', 'lf-consent-title');
    el.innerHTML =
      '<div class="lf-consent-head"><p class="lf-consent-title" id="lf-consent-title">' + c.title + '</p>' +
      '<button type="button" class="lf-consent-x" data-consent-close aria-label="' + c.close + '">×</button></div>' +
      '<p class="lf-consent-text">' + c.text + '</p>' +
      '<p class="lf-consent-current" data-consent-current hidden></p>' +
      '<div class="lf-consent-actions">' +
      '<button type="button" class="lf-btn" data-consent-accept>' + c.accept + '</button>' +
      '<button type="button" class="lf-btn ghost" data-consent-essential>' + c.essential + '</button>' +
      '<a class="lf-consent-link" href="' + c.prefix + '/privacy.html#cookies">' + c.privacy + '</a>' +
      '</div>';
    document.body.appendChild(el);
    el.querySelector('[data-consent-accept]').addEventListener('click', () => setConsent('granted'));
    el.querySelector('[data-consent-essential]').addEventListener('click', () => setConsent('denied'));
    el.querySelector('[data-consent-close]').addEventListener('click', () => {
      // 还没选过时关闭 = 拒绝非必要存储，避免「关掉横幅就当没看见继续跟踪」。
      if (current === null) setConsent('denied');
      else hide();
    });
    ui = el;
    return el;
  }

  function paint() {
    const el = ensureUI();
    const c = resolveCopy();
    const accept = el.querySelector('[data-consent-accept]');
    const essential = el.querySelector('[data-consent-essential]');
    const status = el.querySelector('[data-consent-current]');
    const close = el.querySelector('[data-consent-close]');
    accept.classList.toggle('is-current', current === 'granted');
    essential.classList.toggle('is-current', current === 'denied');
    accept.setAttribute('aria-pressed', String(current === 'granted'));
    essential.setAttribute('aria-pressed', String(current === 'denied'));
    if (current === null) {
      status.hidden = true;
      close.hidden = true;
    } else {
      status.hidden = false;
      status.textContent = c.current + (current === 'granted' ? c.currentAll : c.currentEssential);
      close.hidden = false;
    }
  }

  function show() {
    paint();
    ensureUI().hidden = false;
  }

  function hide() {
    if (ui) ui.hidden = true;
  }

  function setConsent(value) {
    const previous = current;
    current = value;
    try { localStorage.setItem(STORAGE_KEY, value); } catch {}
    hide();
    emit();
    if (value === 'granted') {
      loadGtm();
    } else if (previous === 'granted') {
      clearGoogleCookies();
      location.reload();
    }
  }

  window.LFConsent = {
    get state() { return current; },
    accept() { setConsent('granted'); },
    deny() { setConsent('denied'); },
    open() { show(); },
    onChange(fn) { if (typeof fn === 'function') listeners.push(fn); }
  };

  // 回访用户已同意：在 <head> 阶段就注入 GTM，和原先内联脚本的时机一致。
  if (current === 'granted') loadGtm();

  function mount() {
    if (current === null) show();
    document.addEventListener('click', e => {
      const trigger = e.target.closest('[data-consent-open]');
      if (!trigger) return;
      e.preventDefault();
      show();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
})();
