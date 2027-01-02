/* components/feedback.js — 页脚 Feedback 弹窗（独立、零依赖）。
 *
 * 任何带 [data-feedback-open] 的按钮都会打开弹窗；表单提交到 api.supuzz.cn 的 /api/feedback，
 * 与 supuzz.cn 官网联系表单共用同一个反馈后台（品牌 supuzz-garden，域名 game.supuzz.com，
 * source=game-feedback），在后台「反馈列表」里直接可见。
 * 文案按 <html lang> 取中文 / 英文 / 日文。
 */
(() => {
  'use strict';

  const API = 'https://api.supuzz.cn/api/feedback';
  const FALLBACK_EMAIL = 'atmanpro@163.com';
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  const COPY = {
    'zh-CN': {
      lang: 'zh-CN', title: '意见反馈',
      intro: '遇到问题、发现 bug，或者有想法想告诉我们？写下你的反馈，我们会逐条阅读。',
      emailLabel: '邮箱（选填，方便回复你）',
      messageLabel: '反馈内容',
      sending: '发送中…', send: '发送反馈', cancel: '取消', close: '关闭',
      required: '请先写下反馈内容。',
      badEmail: '邮箱格式看起来不太对。',
      success: '已收到，谢谢你的反馈！',
      error: '暂时发送失败，请稍后再试，或直接发邮件到 ' + FALLBACK_EMAIL + '。',
      alt: '也可以直接发邮件：'
    },
    en: {
      lang: 'en', title: 'Send feedback',
      intro: 'Found a bug, hit a problem, or have an idea for the game? Write it here — we read every message.',
      emailLabel: 'Email (optional, if you would like a reply)',
      messageLabel: 'Your message',
      sending: 'Sending…', send: 'Send feedback', cancel: 'Cancel', close: 'Close',
      required: 'Please write a short message first.',
      badEmail: 'That email address does not look right.',
      success: 'Thanks — your feedback has been sent.',
      error: 'Could not send right now. Please try again, or email ' + FALLBACK_EMAIL + '.',
      alt: 'Prefer email? '
    },
    ja: {
      lang: 'ja', title: 'フィードバック',
      intro: '不具合や気づいたこと、ゲームへの要望などがあればお聞かせください。いただいた内容はすべて目を通します。',
      emailLabel: 'メールアドレス（任意・返信を希望する場合）',
      messageLabel: '内容',
      sending: '送信中…', send: '送信する', cancel: 'キャンセル', close: '閉じる',
      required: '先に内容を入力してください。',
      badEmail: 'メールアドレスの形式が正しくないようです。',
      success: 'ありがとうございます。フィードバックを受け付けました。',
      error: '送信できませんでした。時間をおいて再度お試しいただくか、' + FALLBACK_EMAIL + ' までメールでご連絡ください。',
      alt: 'メールでのご連絡はこちら：'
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

  let dialog = null;
  let els = null;

  function build() {
    const c = resolveCopy();
    dialog = document.createElement('dialog');
    dialog.className = 'lf-dialog';
    dialog.id = 'lf-feedback';
    dialog.setAttribute('aria-labelledby', 'lf-feedback-title');
    dialog.innerHTML =
      '<form class="lf-dialog-inner" novalidate>' +
        '<div class="lf-dialog-head">' +
          '<h2 id="lf-feedback-title">' + c.title + '</h2>' +
          '<button type="button" class="lf-dialog-close" data-feedback-close aria-label="' + c.close + '">×</button>' +
        '</div>' +
        '<p class="lf-dialog-intro">' + c.intro + '</p>' +
        '<label class="lf-field"><span>' + c.emailLabel + '</span>' +
          '<input type="email" name="email" maxlength="200" autocomplete="email" inputmode="email"></label>' +
        '<label class="lf-field"><span>' + c.messageLabel + '</span>' +
          '<textarea name="message" rows="5" maxlength="5000" required></textarea></label>' +
        '<input class="lf-hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">' +
        '<p class="lf-dialog-status" role="status" aria-live="polite"></p>' +
        '<div class="lf-dialog-actions">' +
          '<button type="submit" class="lf-btn">' + c.send + '</button>' +
          '<button type="button" class="lf-btn ghost" data-feedback-close>' + c.cancel + '</button>' +
        '</div>' +
        '<p class="lf-dialog-alt">' + c.alt + '<a href="mailto:' + FALLBACK_EMAIL + '">' + FALLBACK_EMAIL + '</a></p>' +
      '</form>';
    document.body.appendChild(dialog);

    const form = dialog.querySelector('form');
    const email = dialog.querySelector('[name="email"]');
    const message = dialog.querySelector('[name="message"]');
    const status = dialog.querySelector('.lf-dialog-status');
    const submit = dialog.querySelector('button[type="submit"]');
    const cancel = dialog.querySelector('.lf-dialog-actions .ghost');
    els = { form, email, message, status, submit, cancel };

    dialog.querySelectorAll('[data-feedback-close]').forEach(btn =>
      btn.addEventListener('click', () => dialog.close()));

    // 点击遮罩关闭（点在 dialog 本体上即遮罩区域）。
    dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });

    dialog.addEventListener('close', () => {
      status.textContent = '';
      status.className = 'lf-dialog-status';
      submit.disabled = false;
      submit.type = 'submit';
      submit.onclick = null;
      submit.textContent = resolveCopy().send;
      cancel.hidden = false;
    });

    form.addEventListener('submit', async e => {
      e.preventDefault();
      const cNow = resolveCopy();
      const mail = email.value.trim();
      const text = message.value.trim();
      const setStatus = (msg, kind) => {
        status.textContent = msg;
        status.className = 'lf-dialog-status' + (kind ? ' is-' + kind : '');
      };
      if (!text) { setStatus(cNow.required, 'error'); message.focus(); return; }
      if (mail && !EMAIL_RE.test(mail)) { setStatus(cNow.badEmail, 'error'); email.focus(); return; }
      // 蜜罐字段被填 = 机器人；静默假装成功，不提交。
      if (dialog.querySelector('[name="website"]').value) { setStatus(cNow.success, 'ok'); return; }

      submit.disabled = true;
      submit.textContent = cNow.sending;
      setStatus('', '');
      try {
        const res = await fetch(API, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'omit',
          body: JSON.stringify({
            brandName: 'supuzz-garden',
            domain: 'game.supuzz.com',
            ...(mail ? { email: mail } : {}),
            message: text,
            source: 'game-feedback',
            metadata: { lang: cNow.lang, page: location.pathname }
          })
        });
        const data = res.ok ? await res.json().catch(() => null) : null;
        if (!data || typeof data !== 'object' || !('id' in data)) throw new Error('bad response');
        setStatus(cNow.success, 'ok');
        message.value = '';
        email.value = '';
        cancel.hidden = true;
        submit.disabled = false;
        submit.textContent = cNow.close;
        submit.type = 'button';
        submit.onclick = () => dialog.close();
      } catch {
        setStatus(cNow.error, 'error');
        submit.disabled = false;
        submit.textContent = cNow.send;
      }
    });
  }

  function open() {
    if (!dialog) build();
    if (typeof dialog.showModal !== 'function') return;
    if (!dialog.open) dialog.showModal();
    const c = resolveCopy();
    els.status.textContent = '';
    els.status.className = 'lf-dialog-status';
    els.submit.type = 'submit';
    els.submit.onclick = null;
    els.submit.disabled = false;
    els.submit.textContent = c.send;
    els.cancel.hidden = false;
    (els.email.value ? els.message : els.email).focus();
  }

  window.LFFeedback = { open };

  document.addEventListener('click', e => {
    const trigger = e.target.closest('[data-feedback-open]');
    if (!trigger) return;
    e.preventDefault();
    open();
  });
})();
