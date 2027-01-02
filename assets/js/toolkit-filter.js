'use strict';
(() => {
  const controls=document.getElementById('toolkit-controls');
  const search=document.getElementById('toolkit-search');
  const category=document.getElementById('toolkit-category');
  const status=document.getElementById('toolkit-status');
  if (!controls || !search || !category || !status) return;
  const cards=Array.from(document.querySelectorAll('[data-utility]'));
  function filter() {
    const query=search.value.trim().toLowerCase();
    let count=0;
    for (const card of cards) {
      const match=(!category.value || card.dataset.category===category.value) &&
                  card.textContent.toLowerCase().includes(query);
      card.hidden=!match;
      card.style.display=match?'':'none';
      if (match) count++;
    }
    status.textContent=count+' of '+cards.length+' utilities'+(count===0?'; no matching utilities.':'');
  }
  search.addEventListener('input',filter);
  category.addEventListener('change',filter);
  controls.hidden=false;
  filter();
})();
