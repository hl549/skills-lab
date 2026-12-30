'use strict';
const D = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const esc = text => String(text ?? '').replace(/[&<>"']/g, ch =>
  ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[ch]));
// N5: external URLs must be https before they ever reach an href.
const safeUrl = u => /^https:\/\//.test(u) ? u : '#';
const skillByName = new Map(D.skills.map(s => [s.name, s]));
const index = D.skills.map(skill => ({skill, fields:searchFields(skill, D)}));
const extIndex = buildExtIndex(D.external, D);
const tabs = ['overview','domains','catalog','bench','guide','review'];
const domains = D.order.filter(d => D.skills.some(s => s.domain === d));
const stages = ['submitted','under','changes','accepted','published'];
const statusLabels = {
  'under-review':'under', 'changes-requested':'changes', 'accepted':'accepted', 'curated-published':'published'
};
const repo = 'https://github.com/hl549/skills-lab';
let lang = navigator.language?.toLowerCase().startsWith('zh') ? 'zh' : 'en';
try {
  const saved = localStorage.getItem('skillsLabLang');
  if (['zh','en'].includes(saved)) lang = saved;
} catch {}
let activeTab = 'overview', activeTag = '', activeSkill = null, debounceId;
let catalogHits = new Map();
let sugRows = [], sugActive = -1, composing = false, modalTrigger = null, booting = true;
const t = (key, values = {}) => D.i18n[lang][key].replace(/\{(\w+)\}/g, (m,k) => values[k] ?? m);
const tx = (key, values) => esc(t(key, values));
const note = (s, key) => t(s.name + '.' + key);
const domLabel = d => (lang === 'en' ? D.labelsEn : D.labels)[d] || d;
const tagLabel = tag => D.tagLabels[lang][tag] || tag;
const catLabel = c => (D.categoryLabels?.[c] || {})[lang] || c;
const countLabel = n => n === 1 ? t('count_one') : t('count_skills', {n});
const dataButton = (attr, value, label, cls='link') =>
  `<button type="button" class="${cls}" data-${attr}="${esc(value)}">${label}</button>`;
const tagButton = (tag, label) => `<button class="tag dep" data-tag="${esc(tag)}" title="${tx('filter_tag',{tag:tagLabel(tag)})}">${label}</button>`;
const command = (value, key='copy') =>
  `<div class="cmd"><pre><code>${esc(value)}</code></pre><button data-copy-prev>${tx(key)}</button></div>`;
function fullInstall(name) {
  return `git clone --depth 1 ${repo}.git &&\ncd skills-lab &&\n./install.sh --dest "$HOME/.hermes/skills" ${name}`;
}
function activate(tab, {focus=true, historyEntry=true}={}) {
  if (!tabs.includes(tab)) tab = 'overview';
  const changed = tab !== activeTab;
  activeTab = tab;
  for (const id of tabs) $(id).hidden = id !== tab;
  document.querySelectorAll('nav [data-go]').forEach(el => {
    if (el.dataset.go === tab) el.setAttribute('aria-current','page');
    else el.removeAttribute('aria-current');
  });
  if (historyEntry && changed) {
    const qs = catalogQS();
    try { history.pushState(null, '', '#' + tab + (qs ? '?' + qs : '')); } catch { location.hash = tab; }
  }
  if (focus) {
    $('main').focus({preventScroll:true});
    window.scrollTo(0, 0);
  }
}
function renderStats() {
  const values = {curated:D.stats.skills, total:D.stats.total_library, dom_count:D.stats.domains,
                  cases:D.stats.bench_cases, passes:D.stats.bench_pass};
  $('stats').innerHTML = Object.entries(values).map(([key,n]) =>
    `<div><dt>${tx(key)}</dt><dd>${esc(n)}</dd></div>`).join('');
}
function card(s, hits=[]) {
  const highlighted = value => markedText(value, hits.filter(h => h.field.lower === value.toLowerCase()), esc);
  return `<article class="card"><h3>${dataButton('skill', s.name, highlighted(note(s,'title')), 'open')}</h3>
    <p>${highlighted(s['use_case_' + lang])}</p>
    <div class="tags">${s.tags.map(tag => tagButton(tag, highlighted(tagLabel(tag)))).join('')}</div></article>`;
}
function renderOverview() {
  renderStats();
  $('ovGrid').innerHTML = domains.map(d => {
    const n = D.skills.filter(s => s.domain === d).length;
    return dataButton('domain',d,`<strong>${esc(domLabel(d))}</strong><span class="subtle">${esc(countLabel(n))}</span>`,'domain-tile');
  }).join('');
  $('ovRecent').innerHTML = [...D.skills].sort((a,b) => b.mtime.localeCompare(a.mtime)).slice(0,5)
    .map(s => dataButton('skill', s.name, `<time class="meta">${esc(s.mtime)}</time><strong>${esc(note(s,'title'))}</strong><span class="subtle">${esc(domLabel(s.domain))} ↗</span>`, 'recent')).join('');
  $('ovSkills').innerHTML = D.skills.map(s => card(s)).join('');
  const extCard = x => `<article class="card ext-card"><h3>${esc(x.name)}</h3>
    <p>${esc(x['desc_' + lang])}</p><p>${esc(x.author)} · <a href="${safeUrl(x.license_url)}">${esc(x.license)}</a> · ${esc(x.variant)}</p>
    ${x.skills.length ? `<details><summary>${tx('ext_contents')}</summary><ul>${x.skills.map(entry =>
      `<li><b>${esc(entry.name)}</b> · ${esc(entry['desc_' + lang])}</li>`).join('')}</ul></details>` : ''}
    <a href="${safeUrl(x.repo)}">${tx('original')} ↗</a></article>`;
  $('ovExt').innerHTML = ['fluids', 'math', 'research', 'kg', 'eco'].map(g => {
    const items = D.external.filter(x => x.group === g);
    return items.length ? `<h2 class="ext-group">${esc(t('ext_group_' + g))} <small class="meta">${esc(t('ext_count', {n: items.length}))}</small></h2><div class="grid">${items.map(extCard).join('')}</div>` : '';
  }).join('');
}
function renderDomains() {
  $('domainGroups').innerHTML = domains.map(d => {
    const group = D.skills.filter(s => s.domain === d);
    return `<h2>${esc(domLabel(d))} <small class="meta">${esc(countLabel(group.length))}</small></h2><div class="grid">${group.map(s => card(s)).join('')}</div>`;
  }).join('');
}
function options(id, choices) {
  const select = $(id), previous = select.value;
  select.replaceChildren(...choices.map(([value,label]) => new Option(label, value)));
  select.value = previous || '';
}
function renderFilters() {
  options('fdom', [['', t('all_domains')], ...domains.map(d => [d, domLabel(d)])]);
  options('fcat', [['', t('all_categories')], ...[...new Set(D.skills.map(s => s.category))].sort().map(c => [c, catLabel(c)])]);
}
const extSection = (hits, filtered) => (filtered ? `<p class="note">${tx('ext_unfiltered')}</p>` : '') +
  `<h2 class="ext-group">${esc(t('external'))} <small class="meta">${esc(t('ext_count',{n:hits.length}))}</small></h2><div class="grid">` +
  hits.map(({x}) => `<article class="card ext-card"><h3><a href="${safeUrl(x.repo)}" target="_blank" rel="noopener noreferrer">${esc(x.name)} ↗</a></h3>
    <p>${esc(x['desc_' + lang])}</p>
    <p class="subtle">${esc(t('ext_group_' + x.group))} · ${esc(x.author)} · ${esc(x.license)}</p></article>`).join('') + '</div>';
function renderCatalog() {
  clearTimeout(debounceId);
  const q = $('q').value;
  const list = searchSkills(index, q, $('fdom').value, $('fcat').value, activeTag);
  catalogHits = new Map(list.map(({skill,hits}) => [skill.name,hits]));
  $('catGrid').innerHTML = list.map(({skill,hits}) => card(skill,hits)).join('');
  // F4/R7: external recommendations are searched separately; they carry no
  // domain mapping, so the curated filters do not apply — say so on screen —
  // and they never swallow the curated empty state while filters are active.
  const extHits = searchExternal(extIndex, q);
  const filtered = !!($('fdom').value || $('fcat').value || activeTag);
  $('extResults').innerHTML = extHits.length ? extSection(extHits, filtered) : '';
  $('catCount').textContent = t('result_count', {a:list.length,b:D.skills.length});
  $('partialNote').hidden = !lastSearchPartial;
  if (lastSearchPartial) $('partialNote').textContent = t('partial_note');
  $('empty').hidden = list.length > 0 || (!filtered && extHits.length > 0);
  $('clear').hidden = !q;
  $('activeTag').hidden = !activeTag;
  $('activeTag').textContent = activeTag ? tagLabel(activeTag) + ' ×' : '';
  if (activeTag) $('activeTag').setAttribute('aria-label', t('remove_tag',{tag:tagLabel(activeTag)}));
  renderSuggest();
  writeHash();
}
function resetFilters() {
  $('q').value = $('fcat').value = $('fdom').value = activeTag = '';
}
function filterBy(type,value) {
  if ($('modal').open) $('modal').close();
  // F2: only query/example searches reset everything; tag and domain clicks
  // keep the other filters so combinations work.
  if (type === 'query' || type === 'example') resetFilters();
  if (type === 'domain') $('fdom').value = value;
  else if (type === 'tag') activeTag = value;
  else $('q').value = value;
  activate('catalog'); $('q').focus(); renderCatalog();
}
// --- autocomplete for the catalog search box ---
function renderSuggest() {
  const box = $('suggest'), input = $('q');
  // N4: never show suggestions when the box is not the active element, an IME
  // composition is running, another tab is shown, or the modal is open.
  if (activeTab !== 'catalog' || $('modal').open || composing || document.activeElement !== input) return hideSuggest();
  const filters = {domain:$('fdom').value, category:$('fcat').value, tag:activeTag};
  sugRows = [...suggestRows(D.skills, D.i18n, lang, input.value, filters),
             ...suggestRowsExt(extIndex, D.i18n, lang, input.value)].slice(0, 8);
  sugActive = -1;
  input.removeAttribute('aria-activedescendant');
  if (!sugRows.length) return hideSuggest();
  box.setAttribute('aria-label', t('suggest_label'));
  box.innerHTML = sugRows.map((r, i) => {
    const main = markedText(r.text, [{start: r.pos, end: r.pos + r.qLen}], esc);
    return `<div class="sug-row" role="option" id="sug-${i}" aria-selected="false" data-i="${i}">` +
      `<span class="sug-main">${main}</span><span class="subtle">${esc(r.sub)}</span></div>`;
  }).join('');
  box.hidden = false;
  input.setAttribute('aria-expanded', 'true');
}
function hideSuggest() {
  sugRows = []; sugActive = -1;
  $('suggest').hidden = true;
  $('suggest').replaceChildren();
  $('q').setAttribute('aria-expanded', 'false');
  $('q').removeAttribute('aria-activedescendant');
}
function moveSuggest(delta) {
  if (!sugRows.length) return;
  sugActive = sugActive < 0 ? (delta > 0 ? 0 : sugRows.length - 1)
    : (sugActive + delta + sugRows.length) % sugRows.length;
  $('suggest').querySelectorAll('[role=option]').forEach((el, i) =>
    el.setAttribute('aria-selected', String(i === sugActive)));
  $('q').setAttribute('aria-activedescendant', 'sug-' + sugActive);
  const el = $('sug-' + sugActive);
  if (el) el.scrollIntoView({block: 'nearest'});
}
function chooseSuggest(i) {
  const r = sugRows[i];
  if (!r) return;
  clearTimeout(debounceId);
  hideSuggest();
  if (r.ext) { window.open(r.ext.repo, '_blank', 'noopener'); return; }
  openSkill(r.skill.name);
}
function renderBench() {
  $('benchSum').textContent = t('bench_intro', {date:D.stats.bench_date,pass:D.stats.bench_pass,b:D.stats.bench_cases});
  $('benchBody').innerHTML = D.bench.map(c => `<tr><td>${esc(c.id)}</td><td>${esc(domLabel(c.domain))}</td>
    <td>${esc(c.query)}</td><td>${esc(c.expect.join(' / '))} → ${esc(c.picked || t('no_route'))}
    ${c.note ? '<div class="note">' + esc(c.note) + '</div>' : ''}</td>
    <td class="${c.ok ? 'pass' : 'fail'}">${c.ok ? '✓ ' + tx('pass') : '× ' + tx('fail')}</td></tr>`).join('');
}
function renderGuide() {
  $('quickstart').innerHTML = `<ol class="steps">
    <li><h3>${tx('install_agent')}</h3><p>${tx('agent_text')}</p><a href="https://github.com/NousResearch/hermes-agent">${tx('agent_docs')} ↗</a>${command('hermes --version\nhermes setup')}</li>
    <li><h3>${tx('install_skill')}</h3><p>${tx('install_text')}</p>${command(fullInstall('paper-close-reading'))}</li>
    <li><h3>${tx('invoke')}</h3><p>${tx('invoke_text')}</p>${command('hermes')}${command(t('paper-close-reading.prompt'), 'copy_prompt')}</li></ol>
    <h3>${tx('no_agent')}</h3><p>${tx('paste_help')} ${dataButton('skill','paper-close-reading',tx('open_sample'))}</p>`;
  $('guideListCmd').innerHTML = command('./install.sh list');
  $('tour').innerHTML = '<dl>' + tabs.map(id => `<dt>${dataButton('go',id,tx(id))}</dt><dd>${tx('tour_' + id)}</dd>`).join('') + '</dl>';
  $('faq').innerHTML = ['agent','model','safe','update','manual'].map(key =>
    `<dt>${tx('faq_' + key + '_q')}</dt><dd>${tx('faq_' + key + '_a')}</dd>`).join('');
  const glossary = {skill:'term_skill', agent:'term_agent', trigger:'term_trigger', domain:'domain', bench:'bench',dep:'term_dep'};
  $('glossary').innerHTML = Object.entries(glossary).map(([key,label]) =>
    `<dt>${tx(label)}</dt><dd>${tx('def_' + key)}</dd>`).join('');
}
function openSkill(name) {
  const s = skillByName.get(name);
  if (!s) return;
  clearTimeout(debounceId); // R5: no pending catalog render may fire mid-modal
  const modal = $('modal');
  const changed = activeSkill !== name || !modal.open;
  activeSkill = name;
  $('mTitle').textContent = note(s,'title');
  $('mSlug').textContent = s.name + ' · ' + domLabel(s.domain) + ' · ' + catLabel(s.category);
  $('mMeta').textContent = t('meta_line', {path:s.rel_path,date:s.mtime,words:s.words});
  const hits = activeTab === 'catalog' ? catalogHits.get(name) || [] : [];
  const fields = [...new Set(hits.map(h => h.field))];
  $('matchFold').hidden = !fields.length;
  if (changed) $('matchFold').open = false;
  $('mMatches').innerHTML = fields.map(f =>
    `<p class="note"><b>${tx('match_' + f.kind)}</b> · ${markedText(f.text,hits.filter(h => h.field === f),esc)}</p>`).join('');
  const prompts = s.triggers.map(p => '<li>' + esc(p) + '</li>').join('');
  const related = s.related.map(n => dataButton('skill', n, esc(n) + ' ↗','tag')).join('');
  $('mExtras').innerHTML = `<p>${esc(s.description)}</p><div class="primer"><h3>${tx('try_prompt')}</h3>
    ${command(note(s,'prompt'),'copy_prompt')}${prompts ? `<details><summary>${tx('bench_triggers')}</summary><ul>${prompts}</ul></details>` : ''}</div>
    <h3>${tx('run')}</h3><p>${esc(note(s,'run'))}</p><h3>${tx('prereq')}</h3>
    <p>${tx(s.tags.length ? 'prereq_note' : 'no_tags')}</p>${s.tags.map(tag => tagButton(tag,esc(tagLabel(tag)))).join('')}
    <h3>${tx('pitfall')}</h3><p>${esc(note(s,'pitfall'))}</p>
    <h3>${tx('use_case')}</h3><p>${esc(s['use_case_' + lang])}</p>
    ${related ? '<h3>' + tx('related') + '</h3>' + related : ''}`;
  const dest = '$HOME/.hermes/skills/' + s.rel_path.slice(0,-'/SKILL.md'.length);
  const single = `mkdir -p "${dest}" && curl -fsSL "${s.raw}" -o "${dest}/SKILL.md"`;
  $('mInstall').innerHTML = `<h2>${tx('get_skill')}</h2>
    <details class="fold"><summary>${tx('install_full')}</summary><p>${tx('install_full_note')}</p>${command(fullInstall(name))}</details>
    <details class="fold"><summary>${tx('install_md')}</summary><p>${tx('md_help')}</p>${command(single)}</details>
    <h3>${tx('paste_read')}</h3><p>${tx('paste_help')}</p>`;
  $('mActions').innerHTML = `<div class="actions"><button class="plain-btn" id="copyMd">${tx('copy_md')}</button>
    <button class="plain-btn" id="downloadMd">${tx('download')}</button></div>`;
  $('mBody').innerHTML = s.body_html;
  $('mFoot').innerHTML = `<a href="${esc(s.raw)}">${tx('raw')}</a> · <a href="${esc(s.blob)}">${tx('source')}</a> · ${tx('license')}`;
  if (changed) $('docFold').open = false;
  if (!modal.open) { modalTrigger = document.activeElement; modal.showModal(); document.body.style.overflow = 'hidden'; }
  if (changed) { $('mScroll').scrollTop = 0; $('mClose').focus({preventScroll:true}); }
  writeHash();
  updateScrollHint();
}
function updateScrollHint() {
  const pane = $('mScroll');
  $('scrollHint').hidden = pane.scrollHeight - pane.clientHeight - pane.scrollTop <= 1;
}
function downloadSkill() {
  const s = skillByName.get(activeSkill);
  const a = document.createElement('a');
  const url = URL.createObjectURL(new Blob([s.raw_md], {type:'text/markdown;charset=utf-8'}));
  a.href = url; a.download = s.name + '.SKILL.md';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url),2000);
}
async function copyText(btn,value) {
  let ok = false;
  try { await navigator.clipboard.writeText(value); ok = true; } catch {
    const area = document.createElement('textarea');
    area.value = value; area.style.cssText = 'position:fixed;left:0;top:0;opacity:0';
    ($('modal').open ? $('modal') : document.body).appendChild(area);
    area.select();
    try { ok = document.execCommand('copy'); } catch {}
    area.remove(); btn.focus({preventScroll:true});
  }
  const label = btn.dataset.resting || btn.textContent;
  btn.dataset.resting = label;
  btn.textContent = t(ok ? 'copied' : 'copy_failed');
  setTimeout(() => {btn.textContent = label;},1500);
}

// Only number, title and a known lifecycle stage survive the request. All are in memory.
const queue = {items:[], nextPage:1, busy:false, error:false, loaded:false};
function stageFor(labels) {
  const names = new Set(labels.map(l => l.name));
  for (const [label,stage] of Object.entries(statusLabels).reverse()) {
    if (names.has(label)) return stage;
  }
  return 'submitted';
}
function badge(stage) {
  return `<span class="badge" data-stage="${stage}">${tx(stage)}</span>`;
}
function renderQueue() {
  $('loadQueue').disabled = queue.busy;
  $('loadQueue').textContent = t(queue.loaded ? 'refresh' : 'load_queue');
  $('moreQueue').hidden = !queue.loaded || !queue.nextPage;
  $('moreQueue').disabled = queue.busy;
  let message;
  if (queue.busy) message = t('queue_loading');
  else if (queue.error) message = t('queue_error');
  else if (!queue.loaded) message = t('queue_idle');
  else if (!queue.items.length && !queue.nextPage) message = t('queue_empty');
  else message = t('queue_ok',{n:queue.items.length}) + (queue.nextPage ? ' ' + t('queue_partial') : '');
  $('queueStatus').textContent = message;
  $('queueList').innerHTML = queue.items.map(({number,title,stage}) =>
    `<li>${badge(stage)} <a href="${repo}/issues/${number}">#${number} · ${esc(title)}</a></li>`).join('');
}
async function loadQueue(page) {
  if (queue.busy || !page) return;
  queue.busy = true; queue.error = false; renderQueue();
  let timer;
  try {
    const controller = new AbortController();
    timer = setTimeout(() => controller.abort(), 9000);
    const response = await fetch('https://api.github.com/repos/hl549/skills-lab/issues?state=open&labels=skill-submission&per_page=30&page=' + page,
      {credentials:'omit', cache:'no-store', referrerPolicy:'no-referrer', signal:controller.signal});
    if (!response.ok) throw new Error();
    const rows = await response.json();
    if (!Array.isArray(rows)) throw new Error();
    const items = rows.filter(r => !r.pull_request && Number.isSafeInteger(r.number) && typeof r.title === 'string')
      .map(r => ({number:r.number, title:r.title, stage:stageFor(r.labels || [])}));
    const merged = new Map((page === 1 ? [] : queue.items).map(r => [r.number,r]));
    for (const r of items) merged.set(r.number,r);
    queue.items = [...merged.values()];
    const links = response.headers.get('link');
    queue.nextPage = (links ? links.includes('rel="next"') : rows.length === 30) ? page + 1 : 0;
    queue.loaded = true;
  } catch { queue.error = true; }
  finally { clearTimeout(timer); queue.busy = false; renderQueue(); }
}
function renderReview() {
  $('lifecycle').innerHTML = stages.map(s => `<li>${badge(s)} ${tx('stage_' + s)}</li>`).join('');
  $('criteria').innerHTML = ['trigger','repeat','privacy','license','value','domain']
    .map(key => '<li>' + tx('check_' + key) + '</li>').join('');
  renderQueue();
}
function applyLang() {
  // N8: keep expanded external-project details across a language switch.
  const extOpen = [...$('ovExt').querySelectorAll('details')].map(d => d.open);
  const modalDetails = $('modal').open
    ? [...$('modal').querySelectorAll('details')].map(d => d.open) : [];
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
  document.title = 'Skills Lab · ' + t('hero_title');
  for (const el of document.querySelectorAll('[data-i18n]')) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll('[data-i18n-label]')) el.setAttribute('aria-label',t(el.dataset.i18nLabel));
  for (const el of document.querySelectorAll('[data-i18n-ph]')) el.placeholder = t(el.dataset.i18nPh);
  for (const el of document.querySelectorAll('[data-lang]')) el.setAttribute('aria-pressed',String(el.dataset.lang === lang));
  $('updated').textContent = t('updated',{date:D.stats.built || D.stats.generated});
  renderOverview(); renderDomains(); renderFilters(); renderCatalog(); renderBench(); renderGuide(); renderReview();
  [...$('ovExt').querySelectorAll('details')].forEach((d, i) => { if (extOpen[i]) d.open = true; });
  if ($('modal').open && activeSkill) {
    openSkill(activeSkill);
    // R3-follow-up: details inside the modal survive the re-render too.
    [...$('modal').querySelectorAll('details')].forEach((d, i) => { if (modalDetails[i]) d.open = true; });
  }
}
document.addEventListener('click', e => {
  const btn = e.target.closest('button');
  if (!btn) return;
  const data = btn.dataset;
  if (data.go) activate(data.go);
  else if (data.lang) {
    lang = data.lang; try { localStorage.setItem('skillsLabLang',lang); } catch {}
    applyLang();
  } else if (data.skill) openSkill(data.skill);
  else if (data.tag) filterBy('tag',data.tag);
  else if (data.domain) filterBy('domain',data.domain);
  else if (data.example) filterBy('example',data.example);
  else if (btn.hasAttribute('data-copy-prev')) copyText(btn,btn.previousElementSibling.textContent);
  else if (btn.id === 'copyMd') copyText(btn,skillByName.get(activeSkill).raw_md);
  else if (btn.id === 'downloadMd') downloadSkill();
  else if (btn.id === 'mClose') $('modal').close();
  else if (btn.id === 'loadQueue') loadQueue(1);
  else if (btn.id === 'moreQueue') loadQueue(queue.nextPage);
  else if (['clear','clearQuery','clearFilters','activeTag'].includes(btn.id)) {
    if (btn.id === 'clearQuery') $('q').value = '';
    else if (btn.id === 'clearFilters') { $('fdom').value = $('fcat').value = ''; activeTag = ''; }
    else if (btn.id === 'activeTag') activeTag = '';
    else $('q').value = '';
    renderCatalog(); $('q').focus();
  }
});
$('modal').addEventListener('close', () => {
  // R4: a stale close event from a superseded dialog session must not wipe
  // the state of the modal that is open now (applyHashState closes, reopens).
  if ($('modal').open) return;
  document.body.style.overflow = ''; activeSkill = null;
  // N4: a native dialog restores focus only while the trigger element is still
  // connected; catalog re-renders can remove it, so fall back to q / main.
  const trigger = modalTrigger; modalTrigger = null;
  if (!trigger || !trigger.isConnected) {
    (activeTab === 'catalog' ? $('q') : $('main')).focus({preventScroll:true});
  }
  writeHash();
});
$('mScroll').addEventListener('scroll',updateScrollHint,{passive:true});
const modalSize = new ResizeObserver(updateScrollHint);
modalSize.observe($('mScroll'));
modalSize.observe(document.querySelector('.dialog-in'));
$('modal').addEventListener('click', e => {
  if (e.target !== $('modal')) return;
  const r = $('modal').getBoundingClientRect();
  if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) $('modal').close();
});
// N4: invalidate stale suggestions immediately on input; never search mid-composition.
$('q').addEventListener('compositionstart', () => { composing = true; clearTimeout(debounceId); });
$('q').addEventListener('compositionend', () => { composing = false; clearTimeout(debounceId); debounceId = setTimeout(renderCatalog,0); });
$('q').addEventListener('input', () => {
  sugRows = []; sugActive = -1;
  $('q').removeAttribute('aria-activedescendant');
  // R5: never schedule a search while an IME composition is running.
  if (composing) return;
  clearTimeout(debounceId); debounceId = setTimeout(renderCatalog,120);
});
$('q').addEventListener('keydown', e => {
  if (e.isComposing) return;
  if (e.key === 'Enter') {
    // R5: Enter never depends on the dropdown being visible — with no
    // highlighted candidate it flushes the pending search instead.
    e.preventDefault();
    clearTimeout(debounceId);
    if (!$('suggest').hidden && sugActive >= 0 && sugRows[sugActive]) chooseSuggest(sugActive);
    else renderCatalog();
    return;
  }
  if ($('suggest').hidden) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault();
    moveSuggest(e.key === 'ArrowDown' ? 1 : -1);
  } else if (e.key === 'Escape') {
    // R5: dismissing also cancels the pending render, so the dropdown
    // cannot re-open behind the user's back.
    e.preventDefault(); e.stopPropagation();
    clearTimeout(debounceId);
    hideSuggest();
  } else if (e.key === 'Tab') {
    hideSuggest();
  }
});
$('q').addEventListener('blur', hideSuggest);
$('suggest').addEventListener('mousedown', e => e.preventDefault());
$('suggest').addEventListener('click', e => {
  const row = e.target.closest('[role=option]');
  if (row) chooseSuggest(Number(row.dataset.i));
});
$('taskSearch').addEventListener('submit', e => {
  e.preventDefault();
  filterBy('query',$('taskQuery').value.trim());
});
document.querySelector('.skip').addEventListener('click', e => {
  e.preventDefault();
  $('main').focus();
});
for (const id of ['fdom','fcat']) $(id).addEventListener('change',renderCatalog);
document.addEventListener('keydown', e => {
  if (e.isComposing || e.ctrlKey || e.altKey || e.metaKey || $('modal').open) return;
  if (e.key === '/' && !e.target.closest('input,textarea,select,[contenteditable=true]')) {
    e.preventDefault();
    if (activeTab !== 'overview') activate('catalog');
    const input = $(activeTab === 'overview' ? 'taskQuery' : 'q');
    input.focus(); input.select();
  } else if (e.key === 'Escape' && activeTab === 'overview' && e.target === $('taskQuery')) {
    e.preventDefault(); $('taskQuery').value = '';
  } else if (e.key === 'Escape' && activeTab === 'catalog' && $('q').value) {
    e.preventDefault(); $('q').value = ''; renderCatalog(); $('q').focus();
  }
});
// --- shareable state: #tab?q=…&dom=…&cat=…&tag=…&skill=… -------------------
function catalogQS() {
  const p = new URLSearchParams();
  if (activeTab === 'catalog') {
    const q = $('q').value;
    if (q) p.set('q', q);
    if ($('fdom').value) p.set('dom', $('fdom').value);
    if ($('fcat').value) p.set('cat', $('fcat').value);
    if (activeTag) p.set('tag', activeTag);
  }
  // R4: an open skill is shareable from any tab, not just the catalog.
  if (activeSkill && $('modal').open) p.set('skill', activeSkill);
  return p.toString();
}
function writeHash() {
  // R4: during boot, applyLang's renders must not clobber an incoming deep
  // link before applyHashState gets to read it.
  if (booting) return;
  const qs = catalogQS();
  try { history.replaceState(null, '', '#' + activeTab + (qs ? '?' + qs : '')); } catch {}
}
function applyHashState() {
  if ($('modal').open) $('modal').close();
  const raw = location.hash.slice(1);
  const cut = raw.indexOf('?');
  const params = new URLSearchParams(cut < 0 ? '' : raw.slice(cut + 1));
  activate(cut < 0 ? raw : raw.slice(0, cut), {focus:false, historyEntry:false});
  if (activeTab === 'catalog') {
    $('q').value = params.get('q') || '';
    for (const [id, key] of [['fdom','dom'], ['fcat','cat']]) {
      const val = params.get(key) || '';
      $(id).value = [...$(id).options].some(o => o.value === val) ? val : '';
    }
    const tag = params.get('tag') || '';
    activeTag = tag && D.skills.some(s => s.tags.includes(tag)) ? tag : '';
    renderCatalog();
  }
  // R4: skill deep links are restored from any tab.
  const skill = params.get('skill') || '';
  if (skill && skillByName.has(skill)) openSkill(skill);
}
window.addEventListener('hashchange',applyHashState);
window.addEventListener('popstate',applyHashState);
applyLang();
applyHashState();
booting = false;
