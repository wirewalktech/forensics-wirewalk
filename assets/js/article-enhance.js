/* Progressive enhancement: native article text and links remain usable without JS. */
(() => {
  'use strict';
  const prose = document.querySelector('.pub-prose');
  const toc = document.getElementById('article-toc');
  if (!prose) return;
  for (const table of prose.querySelectorAll('table')) { table.tabIndex=0; table.setAttribute('aria-label',table.caption ? table.caption.textContent : 'Scrollable reference table'); }
  const headings = [...prose.querySelectorAll('h2[id]')];
  if (toc && headings.length > 2) {
    const nav = toc.querySelector('nav');
    for (const heading of headings) {
      const link = document.createElement('a');
      link.href = '#' + encodeURIComponent(heading.id);
      link.textContent = heading.textContent;
      nav.append(link);
    }
    toc.hidden = false;
  }
  for (const pre of prose.querySelectorAll('pre')) {
    pre.tabIndex = 0;
    pre.setAttribute('aria-label', 'Scrollable code or captured output');
    const tools = document.createElement('div'); tools.className = 'pub-code-tools';
    const status = document.createElement('span'); status.className = 'pub-code-status'; status.setAttribute('aria-live','polite');
    const button = document.createElement('button'); button.type = 'button'; button.textContent = 'Copy text';
    button.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(pre.textContent); status.textContent = 'Copied'; }
      catch { const range = document.createRange(); range.selectNodeContents(pre); const selection = window.getSelection(); selection.removeAllRanges(); selection.addRange(range); status.textContent = 'Selected; use your copy shortcut'; }
    });
    tools.append(status,button); pre.before(tools);
  }
})();
