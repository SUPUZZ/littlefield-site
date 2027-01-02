/* components/changelog.js — 游戏更新日志分页（每页 15 个版本）。
 *
 * 渐进增强：HTML 里所有版本条目照常输出（无 JS 时全部可见、可被索引），
 * 脚本只把 .changelog-list > li 按 15 条切成页，并在列表后插入 .changelog-pager。
 * 当前页记在 URL 的 ?page=N，刷新/分享可直达；换页时高亮同步、焦点留在分页条内。
 * 文案按 <html lang> 取（zh-CN / en / ja），页面左右两侧的路径由相对坐标算，不依赖具体目录。
 */
(() => {
  'use strict';

  const PAGE_SIZE = 15;

  const COPY = {
    'zh-CN': {
      label: '更新日志分页', prev: '上一页', next: '下一页',
      status: (page, pages, total) => '第 ' + page + ' / ' + pages + ' 页 · 共 ' + total + ' 个版本',
      ariaPage: n => '第 ' + n + ' 页'
    },
    en: {
      label: 'Changelog pages', prev: 'Previous', next: 'Next',
      status: (page, pages, total) => 'Page ' + page + ' of ' + pages + ' · ' + total + ' releases',
      ariaPage: n => 'Page ' + n
    },
    ja: {
      label: '更新履歴のページ送り', prev: '前へ', next: '次へ',
      status: (page, pages, total) => page + ' / ' + pages + ' ページ · 全 ' + total + ' 件',
      ariaPage: n => n + ' ページ'
    }
  };

  function resolveLang() {
    const raw = (document.documentElement.lang || '').toLowerCase();
    if (raw.indexOf('zh') === 0) return 'zh-CN';
    if (raw.indexOf('ja') === 0) return 'ja';
    return 'en';
  }

  function currentPage() {
    const n = parseInt(new URLSearchParams(location.search).get('page') || '1', 10);
    return Number.isFinite(n) && n > 0 ? n : 1;
  }

  function mount() {
    const list = document.querySelector('.changelog-list');
    if (!list) return;
    const items = Array.prototype.slice.call(list.children);
    const total = items.length;
    const pages = Math.ceil(total / PAGE_SIZE);
    if (pages <= 1) return;

    const copy = COPY[resolveLang()] || COPY.en;
    const requested = currentPage();
    let page = Math.min(Math.max(requested, 1), pages);

    const nav = document.createElement('nav');
    nav.className = 'changelog-pager';
    nav.setAttribute('aria-label', copy.label);
    list.parentNode.insertBefore(nav, list.nextSibling);

    function apply(next, opts) {
      const prevPage = page;
      page = next;
      const from = (page - 1) * PAGE_SIZE;
      items.forEach((li, i) => {
        li.hidden = i < from || i >= from + PAGE_SIZE;
      });
      render();
      // 用户翻页时同步 ?page=N；首次加载只在页码越界时纠正地址栏，合法链接原样保留。
      if (!opts || !opts.initial || page !== requested) {
        const url = new URL(location.href);
        if (page === 1) url.searchParams.delete('page');
        else url.searchParams.set('page', String(page));
        history.replaceState(null, '', url.toString());
      }
      if (opts && opts.focus) {
        const active = nav.querySelector('[aria-current="page"]');
        if (active) active.focus({ preventScroll: true });
      }
      if (opts && opts.scroll && page !== prevPage) {
        list.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'start' });
      }
    }

    function prefersReducedMotion() {
      return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    }

    function pageButton(n) {
      return '<button type="button" class="changelog-pager-num' +
        (n === page ? ' is-current' : '') + '" data-page="' + n + '"' +
        (n === page ? ' aria-current="page"' : '') +
        ' aria-label="' + copy.ariaPage(n) + '">' + n + '</button>';
    }

    function render() {
      const nums = [];
      for (let n = 1; n <= pages; n++) nums.push(pageButton(n));
      nav.innerHTML =
        '<span class="changelog-pager-status" aria-live="polite">' + copy.status(page, pages, total) + '</span>' +
        '<div class="changelog-pager-btns">' +
          '<button type="button" class="changelog-pager-step" data-step="-1"' +
            (page === 1 ? ' disabled' : '') + '>' + copy.prev + '</button>' +
          nums.join('') +
          '<button type="button" class="changelog-pager-step" data-step="1"' +
            (page === pages ? ' disabled' : '') + '>' + copy.next + '</button>' +
        '</div>';
    }

    nav.addEventListener('click', e => {
      const btn = e.target.closest('button');
      if (!btn || btn.disabled) return;
      let next = page;
      if (btn.hasAttribute('data-page')) next = parseInt(btn.getAttribute('data-page'), 10);
      else next = page + parseInt(btn.getAttribute('data-step'), 10);
      next = Math.min(Math.max(next, 1), pages);
      if (next === page) return;
      apply(next, { scroll: true, focus: true });
    });

    apply(page, { initial: true });
  }

  mount();
})();
