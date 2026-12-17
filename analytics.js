// Only public pages on this site, after a choice. Never send search terms, fragments or clipboard text.
(() => {
  const id = 'G-E1H3RR0KTC';
  if (location.origin !== 'https://video.addsumtech.com' || window !== top ||
      navigator.globalPrivacyControl || window['ga-disable-' + id] || document.getElementById('usage-choice')) return;
  if (!/^\/(?:cn\/)?(?:index\.html)?$/.test(location.pathname)) return;
  const key = 'addsum.analytics';
  let choice = null, loaded = false, last = '', page;
  try { choice = localStorage.getItem(key); } catch {}
  const box = document.createElement('div');
  box.id = 'usage-choice';
  const style = document.createElement('style');
  style.textContent = `
    #usage-choice { display:flex; flex-wrap:wrap; align-items:center; justify-content:center;
      gap:6px 14px; padding:10px 14px; font-size:13px; line-height:1.5; text-align:center;
      color:var(--ink); background:var(--sheet, var(--card, #fff)); border-bottom:1px solid var(--line); }
    #usage-choice button { cursor:pointer; font:inherit; color:inherit; background:none;
      border:1px solid var(--line); border-radius:6px; padding:6px 14px; }
    #usage-choice button:hover { border-color:currentColor; }
    #usage-choice button + button { margin-left:8px; }
    #usage-choice.settings { background:transparent; border:none; padding:4px 8px 12px; }
    #usage-choice.settings button { font-size:12px; text-decoration:underline; text-underline-offset:3px; border:none; }
  `;
  document.head.appendChild(style);

  function tag() { window.dataLayer.push(arguments); }
  function loadTag(retry) {
    if (choice !== 'yes') return;
    const script = document.createElement('script');
    script.async = true;
    script.referrerPolicy = 'origin';
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    if (retry) script.onerror = () => {
      script.remove();
      // Retry the same loader once, never the queued views or user actions.
      setTimeout(() => loadTag(false), 3000);
    };
    document.head.appendChild(script);
  }
  function track(name) {
    if (last && choice === 'yes') tag('event', name, { ...page, send_to: id });
  }
  function measure() {
    if (choice !== 'yes') return;
    const url = location.origin + location.pathname.replace(/index\.html$/, '');
    if (last === url) return;
    const referrer = /^https?:\/\//.test(document.referrer) ? new URL(document.referrer).origin : '';
    page = { page_location: url, page_referrer: last || referrer,
      page_title: document.title, language: document.documentElement.lang };
    if (!loaded) {
      window.dataLayer = window.dataLayer || [];
      tag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied',
        ad_user_data: 'denied', ad_personalization: 'denied' });
      tag('js', new Date());
      tag('config', id, { ...page, send_page_view: false, allow_google_signals: false,
        allow_ad_personalization_signals: false, cookie_domain: 'none', cookie_flags: 'SameSite=Lax;Secure' });
      loadTag(true);
      loaded = true;
    } else if (!last) {
      window['ga-disable-' + id] = false;
      tag('consent', 'update', { analytics_storage: 'granted' });
    }
    last = url;
    track('page_view');
  }

  function draw(edit = !choice) {
    const zh = document.documentElement.lang.startsWith('zh');
    box.className = edit ? '' : 'settings';
    if (edit) {
      const question = zh ? '允许 Google Analytics 使用 Cookie 统计浏览、视频播放和安装命令复制吗？' : 'Allow Google Analytics cookies to count visits, video plays and install command copies?';
      box.innerHTML = '<span>' + question + '</span><span><button type="button" value="yes">' +
        (zh ? '允许' : 'Allow') + '</button><button type="button" value="no">' + (zh ? '拒绝' : 'Decline') + '</button></span>';
      document.querySelector('header.bar').after(box);
    } else {
      const label = choice === 'yes' ? (zh ? '统计已开启' : 'Analytics on') : (zh ? '统计已关闭' : 'Analytics off');
      box.innerHTML = '<button type="button">' + label + (zh ? ' · 更改' : ' · Change') + '</button>';
      (document.querySelector('footer') || document.body).appendChild(box);
    }
  }
  function choose(value) {
    choice = value;
    if (choice !== 'yes' && loaded) {
      window['ga-disable-' + id] = true;
      last = '';
      tag('consent', 'update', { analytics_storage: 'denied' });
      for (const name of ['_ga', '_ga_' + id.slice(2)])
        document.cookie = name + '=; Max-Age=0; Path=/; Secure; SameSite=Lax';
    }
    draw();
    measure();
  }
  box.addEventListener('click', e => {
    if (e.target.tagName !== 'BUTTON') return;
    const value = e.target.value;
    if (!value) {
      draw(true);
      box.scrollIntoView({block: 'center', behavior: 'instant'});
      box.querySelector('button').focus({preventScroll: true});
      return;
    }
    try { localStorage.setItem(key, value); } catch {}
    choose(value);
  });
  window.addEventListener('storage', e => {
    if (e.key === key || e.key === null) choose(e.newValue);
  });
  const video = document.querySelector('.player video');
  let started = false;
  video.addEventListener('playing', () => {
    if (!started && last) { started = true; track('video_start'); }
  });
  video.addEventListener('ended', () => {
    if (started) track('video_complete');
    started = false;
  });
  video.addEventListener('emptied', () => { started = false; });
  document.addEventListener('install-copied', () => track('install_copy'));
  draw();
  measure();
})();
