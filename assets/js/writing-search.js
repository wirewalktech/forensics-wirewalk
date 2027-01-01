/* First-party metadata search. No search analytics, storage, cookies or remote
   query service. Only the fixed public JSON index is fetched; 12 results enter
   the DOM at once. Fragments make filters shareable without server query logs. */
(() => {
  'use strict';
  const panel = document.getElementById('publication-search');
  if (!panel) return;
  const list = document.getElementById('publication-list');
  const status = document.getElementById('publication-results');
  const fallback = document.getElementById('publication-fallback');
  const pagination = document.getElementById('publication-pagination');
  const query = document.getElementById('publication-query');
  const sort = document.getElementById('sort-publication');
  const filters = [...panel.querySelectorAll('select[data-field]')];
  const previous = document.getElementById('publication-prev');
  const next = document.getElementById('publication-next');
  const pageLabel = document.getElementById('publication-page');
  const pageSize = 12;
  let records = [], page = 1;
  const values = value => Array.isArray(value) ? value : value ? [value] : [];
  const text = (tag, value, className) => { const el = document.createElement(tag); el.textContent = value; if (className) el.className = className; return el; };
  const link = (record) => { const a = text('a',record.title); a.href = record.url; return a; };
  function readFragment() {
    const params = new URLSearchParams(location.hash.slice(1));
    query.value = (params.get('q') || '').slice(0,200);
    filters.forEach(select => { const value = params.get(select.dataset.field) || ''; select.value = [...select.options].some(o=>o.value===value) ? value : ''; });
    sort.value = params.get('sort') === 'title' ? 'title' : 'newest';
    page = Math.max(1, Math.min(100000, parseInt(params.get('page'),10) || 1));
    if (filters.slice(5).some(s=>s.value)) panel.querySelector('details').open = true;
  }
  function writeFragment() {
    const params = new URLSearchParams();
    if (query.value.trim()) params.set('q',query.value.trim());
    filters.forEach(s=>{if(s.value) params.set(s.dataset.field,s.value);});
    if (sort.value !== 'newest') params.set('sort',sort.value);
    if (page > 1) params.set('page',String(page));
    const suffix = params.toString();
    history.replaceState(null,'',location.pathname+location.search+(suffix?'#'+suffix:''));
  }
  function card(record) {
    const article = text('article','','pub-card');
    const main = document.createElement('div'); const h = document.createElement('h2'); h.append(link(record)); main.append(h,text('p',record.description));
    const meta = text('div','','pub-card-meta'); meta.append(text('b',record.content_type),text('span',record.level+' · '+values(record.platforms).join(', ')));
    const date = text('time',record.date); date.dateTime=record.date; meta.append(date); article.append(main,meta); return article;
  }
  function matrix(rows) {
    const table = text('table','','pub-matrix'); table.tabIndex=0; table.setAttribute('aria-label','Scrollable published reference matrix'); const caption = text('caption','Published article reference matrix'); table.append(caption);
    const head = document.createElement('thead'); const tr=document.createElement('tr');
    ['Article / level','Platform / tool','Artifact / filesystem','Method / use case','Format'].forEach(label=>{const th=text('th',label);th.scope='col';tr.append(th);});head.append(tr);table.append(head);
    const body=document.createElement('tbody');
    rows.forEach(r=>{const row=document.createElement('tr');const title=document.createElement('td');title.append(link(r),text('p',r.level));row.append(title);
      [values(r.platforms).join(', ')+' / '+values(r.tools).join(', '),values(r.artifact_types).join(', ')+' / '+values(r.filesystems).join(', '),values(r.methods).join(', ')+' / '+values(r.use_cases).join(', '),r.format].forEach(v=>row.append(text('td',v)));body.append(row);});table.append(body);return table;
  }
  function render(save=true) {
    const terms=query.value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
    const matches=records.filter(r=>terms.every(t=>r.searchText.includes(t))&&filters.every(s=>!s.value||values(r[s.dataset.field]).includes(s.value)));
    // Jekyll emits the catalog in actual publication-time order. Stable date-only
    // sorting keeps its order among same-day articles, including later releases.
    matches.sort(sort.value==='title'?(a,b)=>a.title.localeCompare(b.title):(a,b)=>b.date.localeCompare(a.date));
    const pages=Math.max(1,Math.ceil(matches.length/pageSize));page=Math.min(page,pages);
    const start=(page-1)*pageSize, shown=matches.slice(start,start+pageSize);
    const fragment=document.createDocumentFragment();
    if(!shown.length) fragment.append(text('p','No articles match these filters. Clear a filter or try another term.'));
    else if(panel.dataset.view==='matrix') fragment.append(matrix(shown));
    else shown.forEach(r=>fragment.append(card(r)));
    list.replaceChildren(fragment);
    status.textContent=matches.length+' matching '+(matches.length===1?'article':'articles')+' of '+records.length+(matches.length?'; showing '+(start+1)+'–'+(start+shown.length)+'.':'.');
    pageLabel.textContent='Page '+page+' of '+pages;previous.disabled=page<=1;next.disabled=page>=pages;pagination.hidden=pages<2;
    if(save) writeFragment();
  }
  async function start() {
    try {
      const response=await fetch(panel.dataset.catalog,{credentials:'omit',referrerPolicy:'no-referrer'});
      if(!response.ok) throw Error('index unavailable');
      const data=await response.json();if(!Array.isArray(data)) throw Error('invalid index');
      records=data.filter(r=>r&&typeof r.title==='string'&&typeof r.description==='string'&&/^\/writing\/[a-z0-9-]+\/$/.test(r.url)&&/^\d{4}-\d{2}-\d{2}$/.test(r.date)).map(r=>({...r,searchText:[r.title,r.description,r.format,r.level,r.content_type,...['topics','tools','platforms','artifact_types','filesystems','methods','use_cases'].flatMap(f=>values(r[f]))].join(' ').toLocaleLowerCase()}));
      if(records.length!==data.length) throw Error('incomplete index');
      filters.forEach(select=>{const all=[...new Set(records.flatMap(r=>values(r[select.dataset.field])))].sort((a,b)=>a.localeCompare(b));all.forEach(v=>{const o=text('option',v);o.value=v;select.append(o);});});
      readFragment();render(false);panel.hidden=false;fallback.hidden=true;
      query.addEventListener('input',()=>{page=1;render();});filters.forEach(s=>s.addEventListener('change',()=>{page=1;render();}));sort.addEventListener('change',()=>{page=1;render();});
      document.getElementById('clear-publication').addEventListener('click',()=>{query.value='';filters.forEach(s=>s.value='');sort.value='newest';page=1;render();query.focus();});
      previous.addEventListener('click',()=>{page--;render();panel.scrollIntoView({block:'start'});});next.addEventListener('click',()=>{page++;render();panel.scrollIntoView({block:'start'});});
      window.addEventListener('hashchange',()=>{readFragment();render(false);});
    } catch { fallback.prepend(document.createTextNode('Search is unavailable. ')); if(fallback.lastChild && fallback.lastChild.nodeType===Node.TEXT_NODE) fallback.lastChild.textContent='.'; }
  }
  start();
})();
