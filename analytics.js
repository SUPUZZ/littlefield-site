(() => {
  'use strict';
  // 同意门控：落地页要等 Cookie 横幅（components/consent.js）选择「全部接受」后才启动统计；
  // 没有该组件的环境（如 game.supuzz.cn/play/ 的服务端注入）维持原行为。
  function start() {
    // 同一个页面可能被注入两次（例如 /play/ 的服务端注入与共享页的本地加载），
    // 只让第一份生效，避免 PV 与时长被重复上报。
    if (window.__littlefieldAnalyticsLoaded) return;
    window.__littlefieldAnalyticsLoaded = true;
    // 生产落地页（.com）把统计送到生产游戏域；生产游戏自身走同源。
    // 本地和其它测试域名只能走测试后台（默认本机 8080），绝不能回退到生产接口。
    const host = location.hostname;
    const localHost = host === 'localhost' || host === '127.0.0.1' || host === '::1' || host === '[::1]';
    const testApi = String(window.__LF_TEST_API__ || document.querySelector('meta[name="game-test-api"]')?.content || '').replace(/\/+$/, '');
    const apiOrigin = host === 'game.supuzz.com'
      ? 'https://game.supuzz.cn'
      : host === 'game.supuzz.cn'
        ? ''
        : (localHost ? (testApi || 'http://127.0.0.1:8080') : testApi);
    const endpoint = apiOrigin + '/api';
    const uuid = () => crypto.randomUUID ? crypto.randomUUID() : '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, c => (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16));
    const validUuid = value => /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(value || '');
    // 游戏开始后由 play-tracker.js 写入 window.FarmPlaySessionId；落地页等非游戏页面没有。
    const gameSession = () => validUuid(window.FarmPlaySessionId) ? window.FarmPlaySessionId : null;
    let visitorId;
    try {
      visitorId = localStorage.getItem('littlefield_visitor');
      if (!validUuid(visitorId)) { visitorId = uuid(); localStorage.setItem('littlefield_visitor', visitorId); }
    } catch { visitorId = uuid(); }
    const params = new URLSearchParams(location.search);
    if ((host === 'game.supuzz.com' || host === 'game.supuzz.cn') && (params.has('coins') || params.has('test'))) return;
    const trim = value => typeof value === 'string' ? value.slice(0, 120) : '';
    let attribution = {};
    try { attribution = JSON.parse(sessionStorage.getItem('littlefield_attribution') || '{}') || {}; } catch {}
    attribution = { source: trim(attribution.source), medium: trim(attribution.medium), campaign: trim(attribution.campaign) };
    let externalSource = '';
    try { const referrer = new URL(document.referrer); if (referrer.origin !== location.origin) externalSource = referrer.hostname; } catch {}
    if (params.has('utm_source') || params.has('utm_medium') || params.has('utm_campaign') || externalSource || !attribution.source) {
      attribution = { source: trim(params.get('utm_source') || externalSource), medium: trim(params.get('utm_medium')), campaign: trim(params.get('utm_campaign')) };
      try { sessionStorage.setItem('littlefield_attribution', JSON.stringify(attribution)); } catch {}
    }
    const send = (url, body) => {
      const text = JSON.stringify(body);
      try { if (navigator.sendBeacon && navigator.sendBeacon(url, new Blob([text], { type: 'application/json' }))) return; } catch {}
      fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: text, keepalive: true }).catch(() => {});
    };
    const track = event => {
      const sessionId = gameSession();
      send(endpoint + '/game/events', {
        id: uuid(), visitorId, event, pagePath: location.pathname.slice(0, 160),
        ...(sessionId ? { sessionId } : {}),
        ...attribution
      });
    };
    document.addEventListener('click', event => {
      const link = event.target.closest('a[data-game-event]');
      if (link && link.getAttribute('aria-disabled') !== 'true' && ['apk_download', 'web_launch'].includes(link.dataset.gameEvent)) track(link.dataset.gameEvent);
    });
    let pageViewId, sessionSent = false, visibleSince = document.hidden ? null : performance.now(), activeMs = 0;
    const pageViewSession = gameSession();
    const reportSession = () => {
      const sessionId = gameSession();
      if (!pageViewId || !sessionId || sessionSent) return;
      sessionSent = true;
      send(endpoint + '/pageview/' + encodeURIComponent(pageViewId) + '/session', { sessionId });
    };
    window.addEventListener('littlefield:playsession', reportSession);
    const flush = () => {
      if (visibleSince !== null) { activeMs += performance.now() - visibleSince; visibleSince = document.hidden ? null : performance.now(); }
      const duration = Math.min(86400, Math.floor(activeMs / 1000));
      if (pageViewId && duration > 0) send(endpoint + '/pageview/' + encodeURIComponent(pageViewId) + '/duration', { duration });
    };
    fetch(endpoint + '/pageview', { method: 'POST', headers: { 'Content-Type': 'application/json' }, keepalive: true,
      body: JSON.stringify({
        brandName: 'supuzz-garden', domain: location.hostname,
        pageUrl: location.origin + location.pathname + location.search,
        referrer: document.referrer, userAgent: navigator.userAgent, visitorId,
        ...(pageViewSession ? { sessionId: pageViewSession } : {})
      })
    }).then(response => response.ok ? response.json() : null).then(data => {
      pageViewId = data?.id;
      if (pageViewId && pageViewSession) sessionSent = true;
      reportSession();
      flush();
    }).catch(() => {});
    document.addEventListener('visibilitychange', () => { flush(); if (!document.hidden && visibleSince === null) visibleSince = performance.now(); });
    window.addEventListener('pagehide', () => { flush(); visibleSince = null; });
    window.addEventListener('pageshow', () => { if (!document.hidden && visibleSince === null) visibleSince = performance.now(); });
    setInterval(flush, 30000);
    if (/^\/(?:play|shared)\//.test(location.pathname)) {
      let attempts = 0;
      const timer = setInterval(() => {
        if (window.LittleField && window.LittleField.rendering.frames > 0 && document.getElementById('loading')?.classList.contains('dismissed')) { clearInterval(timer); track('game_ready'); }
        else if (++attempts >= 600) clearInterval(timer);
      }, 500);
    }
  }
  if (!window.LFConsent || window.LFConsent.state === 'granted') {
    start();
  } else {
    window.LFConsent.onChange(state => { if (state === 'granted') start(); });
  }
})();
