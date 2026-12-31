(function () {
  var dlg = document.querySelector('.player');
  var video = dlg.querySelector('video');
  var title = dlg.querySelector('h2');
  var note = dlg.querySelector('.caption p');

  function open(id) {
    var f = window.FILMS[id];
    if (!f) return;
    title.textContent = f.title;
    note.textContent = f.note;
    video.poster = f.poster;
    video.src = f.src;
    dlg.showModal();
    video.play().catch(function () {});   // a browser that refuses autoplay still shows the controls
  }

  document.querySelectorAll('[data-film]').forEach(function (el) {
    el.addEventListener('click', function (ev) {
      ev.preventDefault();
      open(el.getAttribute('data-film'));
    });
  });
  dlg.querySelector('.close').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
  dlg.addEventListener('close', function () { video.pause(); video.removeAttribute('src'); video.load(); });

  var copy = document.querySelector('.copy');
  var code = document.querySelector('.cmd code');
  var hint = document.querySelector('.copy-hint');
  if (!copy || !code) return;
  var label = copy.textContent, reset;
  if (hint) code.addEventListener('copy', function () {
    if (!hint.hidden && String(window.getSelection()) === code.textContent) hint.hidden = true;
  });
  copy.addEventListener('click', function () {
    clearTimeout(reset);
    copy.textContent = label;
    copy.disabled = true;
    if (hint) hint.hidden = true;
    var settled = false;
    var timeout = setTimeout(function () { finish(false); }, 2000);
    function finish(ok) {
      if (settled) return;
      settled = true;
      clearTimeout(timeout);
      copy.disabled = false;
      if (ok) {
        document.dispatchEvent(new Event('install-copied'));
        copy.textContent = copy.getAttribute('data-done');
        reset = setTimeout(function () { copy.textContent = label; }, 1600);
      } else {
        var selection = window.getSelection();
        if (selection) selection.selectAllChildren(code);
        if (hint) {
          hint.hidden = false;
          hint.scrollIntoView({ block: 'nearest', behavior: 'instant' });
        }
      }
    }
    try {
      navigator.clipboard.writeText(code.textContent).then(function () { finish(true); }, function () { finish(false); });
    } catch (e) { finish(false); }
  });
})();
