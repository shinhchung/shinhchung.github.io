'use strict';
(() => {
  const button = document.querySelector('#language');
  const zhArticle = document.querySelector('[data-article-zh]');
  const enArticle = document.querySelector('[data-article-en]');
  const englishFallback = document.querySelector('[data-english-fallback]');
  const texts = [...document.querySelectorAll('[data-en]')].map(el => [el, el.textContent]);
  const input = document.querySelector('#find'), controls = document.querySelector('#archive-controls');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const rows = [...document.querySelectorAll('.story-item')].map(el => [el, [el.textContent, el.querySelector('.story-name')?.dataset.en || ''].join(' ').toLocaleLowerCase()]);
  const count = document.querySelector('#results'), empty = document.querySelector('#empty'), list = document.querySelector('#stories');
  const groups = [...list.querySelectorAll('.archive-year, .archive-month')];
  let unfilteredOpen = null;
  let language = 'zh', type = 'all';
  try { if (localStorage.getItem('qb.news.ui.language') === 'en') language = 'en'; } catch {}
  try {
    const raw = sessionStorage.getItem('qb.news.list');
    if (raw) {
      const previous = JSON.parse(raw);
      if (['morning', 'evening', 'all'].includes(previous.type)) type = previous.type;
      if (typeof previous.term === 'string') input.value = previous.term.slice(0, 150);
    }
  } catch {}
  function refresh() {
    const term = input.value.trim().toLocaleLowerCase();
    const isFiltering = term !== '' || type !== 'all';
    if (isFiltering && !unfilteredOpen) unfilteredOpen = new Map(groups.map(group => [group, group.open]));
    let matched = 0;
    for (const [el, words] of rows) {
      const found = (type === 'all' || el.dataset.kind === type) && words.includes(term);
      el.hidden = !found;
      if (found) matched++;
    }
    if (isFiltering) {
      for (const group of groups) {
        const hasResults = Boolean(group.querySelector('.story-item:not([hidden])'));
        group.hidden = !hasResults;
        group.open = hasResults;
      }
    } else if (unfilteredOpen) {
      for (const group of groups) {
        group.hidden = false;
        group.open = unfilteredOpen.get(group);
      }
      unfilteredOpen = null;
    }
    for (const filter of filters) filter.setAttribute('aria-pressed', String(filter.dataset.filter === type));
    empty.hidden = matched !== 0;
    count.textContent = language === 'en' ? matched + ' reports' : matched + ' 篇';
  }
  function saveList() {
    try { sessionStorage.setItem('qb.news.list', JSON.stringify({type,term:input.value.slice(0, 150)})); } catch {}
  }
  function setLanguage() {
    document.documentElement.lang = language === 'en' ? 'en' : 'zh-Hant';
    for (const [el, original] of texts) el.textContent = language === 'en' ? el.dataset.en : original;
    if (zhArticle && enArticle) {
      zhArticle.hidden = language === 'en';
      enArticle.hidden = language !== 'en';
    }
    if (englishFallback) englishFallback.hidden = language !== 'en';
    button.textContent = language === 'en' ? '中' : 'EN';
    button.setAttribute('aria-label', language === 'en' ? '切換到中文' : 'Switch to English');
    input.placeholder = language === 'en' ? 'Search title or date' : '搜尋標題或日期';
    input.setAttribute('aria-label', input.placeholder);
    refresh();
  }
  button.addEventListener('click', () => {
    language = language === 'en' ? 'zh' : 'en';
    try { localStorage.setItem('qb.news.ui.language', language); } catch {}
    setLanguage();
  });
  controls.hidden = false;
  input.addEventListener('input', () => { refresh(); saveList(); });
  for (const filter of filters) filter.addEventListener('click', () => {
    type = filter.dataset.filter; refresh(); saveList();
  });
  setLanguage();
  const current = list.querySelector('.story-item:not([hidden]) [aria-current="page"]');
  if (current?.getClientRects().length) list.scrollTop += Math.max(0, current.getBoundingClientRect().top - list.getBoundingClientRect().top - list.clientHeight / 2);
})();
