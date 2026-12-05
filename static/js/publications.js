(() => {
 const controls = document.getElementById('pub-filters'); if (!controls) return;
 const [search, faculty, year, kind] = ['pub-search','pub-faculty','pub-year','pub-kind'].map(id=>document.getElementById(id));
 const entries = [...document.querySelectorAll('.pub-entry')];
 const sections = [...document.querySelectorAll('.pub-year')];
 const normalize = s=>s.normalize('NFD').replace(/\p{Diacritic}/gu,'').toLowerCase();
 const index = entries.map(e=>normalize(e.textContent));
 function update(){let count=0;const terms=normalize(search.value.trim()).split(/\s+/).filter(Boolean);entries.forEach((e,i)=>{const ok=terms.every(t=>index[i].includes(t))&&(!faculty.value||e.dataset.faculty.split(' ').includes(faculty.value))&&(!year.value||e.dataset.year===year.value)&&(!kind.value||e.dataset.kind===kind.value);e.hidden=!ok;if(ok)count++;});sections.forEach(s=>s.hidden=!s.querySelector('.pub-entry:not([hidden])'));const status=document.getElementById('pub-count');status.textContent=`${count} / ${entries.length} · ${status.dataset.label}`;}
 document.getElementById('pub-reset').addEventListener('click',()=>{[search,faculty,year,kind].forEach(el=>el.value='');update();search.focus();});
 controls.hidden=false;controls.addEventListener('input',update);controls.addEventListener('change',update);update();
})();
