(() => {
  if (location.origin !== 'https://video.addsumtech.com' || window !== top) return;
  if (!/^\/(?:cn\/)?(?:index\.html)?$/.test(location.pathname)) return;

  function count(name) {
    if (navigator.globalPrivacyControl || navigator.doNotTrack === '1' || window.doNotTrack === '1') return;
    try {
      if (localStorage.getItem('addsum.analytics') === 'no') return;
    } catch {}
    // Keep one local timestamp per tab. A visit includes its first page view.
    try {
      const key = 'addsum.lastActivity';
      const now = Date.now();
      const last = Number(sessionStorage.getItem(key));
      const active = last > 0 && now >= last && now - last < 30 * 60 * 1000;
      if (active || name === 'page_view') sessionStorage.setItem(key, String(now));
      if (!active && name === 'page_view') name = 'visit';
    } catch {}
    const send = body => fetch('https://bookatlas.addsumtech.com/_count', {
      method: 'POST', credentials: 'omit', referrerPolicy: 'no-referrer', keepalive: true, body,
    }).catch(() => {});
    if (!['visit', 'organic_visit', 'page_view'].includes(name)) return send(name);
    // Only a local calendar date. No identifier is sent or shared between sites.
    const record = () => {
      let body = name;
      try {
        const day = new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10);
        const key = 'addsum.browserDay';
        if (localStorage.getItem(key) !== day) {
          localStorage.setItem(key, day);
          body = 'daily_' + name;
        }
      } catch {}
      const automated = navigator.webdriver === true || /bot\b|crawler|spider|headlesschrome|lighthouse|pagespeed insights/i.test(navigator.userAgent);
      return send((automated ? 'auto_' : 'ok_') + body);
    };
    if (navigator.locks) navigator.locks.request('addsum.browserDay', record).catch(record);
    else record();
  }

  count('page_view');
  window.addEventListener('pageshow', e => { if (e.persisted) count('page_view'); });

  const video = document.querySelector('.player video');
  let started = false;
  video.addEventListener('playing', () => {
    if (!started) { started = true; count('video_start'); }
  });
  video.addEventListener('ended', () => {
    if (started) count('video_complete');
    started = false;
  });
  video.addEventListener('emptied', () => { started = false; });
  document.addEventListener('install-copied', () => count('install_copy'));
})();
