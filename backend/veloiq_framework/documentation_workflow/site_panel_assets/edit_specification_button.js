// Edit button of an applied element: applied specifications change only through a change, so the button copies the
// commands that start one and shows a note. It works from a site opened as a file: no server, no network.
(function () {
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () { fallbackCopy(text); });
    }
    fallbackCopy(text);
    return Promise.resolve();
  }
  function fallbackCopy(text) {
    var area = document.createElement('textarea');
    area.value = text; document.body.appendChild(area); area.select();
    try { document.execCommand('copy'); } catch (error) { /* the note still shows the commands */ }
    document.body.removeChild(area);
  }
  function setUp() {
    // Edit link of a pending page: the link opens the editor; this also copies the path and shows it, because the browser
    // cannot tell whether an editor opened. The link itself is not cancelled.
    document.querySelectorAll('a.site-edit-button[data-paths]').forEach(function (link) {
      if (link.dataset.ready) return;
      link.dataset.ready = '1';
      link.addEventListener('click', function () {
        var note = link.parentElement.querySelector('.site-edit-note');
        copyText(link.dataset.paths.split('\n')[0]);
        if (note) { note.querySelector('code').textContent = link.dataset.paths; note.hidden = false; }
      });
    });
    document.querySelectorAll('button.site-edit-button[data-commands]').forEach(function (button) {
      if (button.dataset.ready) return;
      button.dataset.ready = '1';
      button.addEventListener('click', function () {
        var note = button.parentElement.querySelector('.site-edit-note');
        copyText(button.dataset.commands);
        if (note) { note.querySelector('code').textContent = button.dataset.commands; note.hidden = false; }
      });
    });
  }
  if (window.document$ && window.document$.subscribe) { window.document$.subscribe(setUp); } else { document.addEventListener('DOMContentLoaded', setUp); }
})();
