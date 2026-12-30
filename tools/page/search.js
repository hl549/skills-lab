// A small in-memory index. Keep the original text and offsets for safe highlighting.
function searchFields(skill, data) {
  const fields = [];
  function add(kind, weight, values) {
    for (const text of new Set(values.filter(Boolean))) {
      const lower = text.toLowerCase();
      const words = Array.from(lower.matchAll(/[a-z0-9]+/g), m => ({word:m[0], start:m.index}));
      const hanRuns = Array.from(lower.matchAll(/[\p{Script=Han}]+/gu), m => ({word:m[0], start:m.index}));
      fields.push({kind, weight, text, lower, words, hanRuns});
    }
  }
  const translations = [data.i18n.en, data.i18n.zh];
  add('name', 12, [skill.name]);
  add('title', 10, translations.map(dict => dict[skill.name + '.title']));
  add('domain', 8, [skill.domain, data.labels[skill.domain], data.labelsEn[skill.domain]]);
  add('tag', 8, skill.tags.flatMap(t => [t, data.tagLabels.zh[t], data.tagLabels.en[t]]));
  add('desc', 7, [skill.description]);
  add('trigger', 7, [...skill.triggers, ...translations.map(dict => dict[skill.name + '.prompt'])]);
  add('use', 6, [skill.use_case_en, skill.use_case_zh]);
  add('related', 4, skill.related);
  add('category', 4, [skill.category]);
  return fields;
}

// One substitution, insertion, deletion or adjacent transposition.
function oneEdit(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < Math.min(a.length, b.length) && a[i] === b[i]) i++;
  if (a.length !== b.length) {
    return a.length > b.length ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
  }
  return a.slice(i + 1) === b.slice(i + 1) ||
    (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
}
function tokenizeQuery(phrase) {
  // Keep CJK phrases intact for substring matches and split Latin identifiers at hyphens.
  return [...new Set(phrase.match(/[a-z0-9]+|[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]+|[\p{L}\p{M}]+/gu) || [])];
}
function isHan(token) {
  return /^[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]+$/u.test(token);
}
function matchField(field, token) {
  if (/^[a-z0-9]{1,3}$/.test(token)) {
    // F7: short Latin tokens must be a whole word or a word prefix, so "lit"
    // no longer hits "split" mid-word while "lit" -> "literature" still works.
    const hit = field.words.find(({word}) => word === token || word.startsWith(token));
    if (hit) {
      return {field, score:(hit.word === token ? 5 : 4) * field.weight, start:hit.start, end:hit.start + hit.word.length};
    }
    return null;
  }
  const pos = field.lower.indexOf(token);
  if (pos >= 0) {
    const strength = field.lower === token ? 5 : (pos === 0 ? 4 : 3);
    return {field, score:strength * field.weight, start:pos, end:pos + token.length};
  }
  if (/^[a-z]{4,}$/.test(token)) {
    const hit = field.words.find(({word}) => oneEdit(word, token));
    // R6: fuzzy matches are flagged so the relaxed stage can keep them out
    // of coverage while still scoring them.
    if (hit) return {field, score:field.weight, start:hit.start, end:hit.start + hit.word.length, fuzzy:true};
  }
  if (/^[\p{Script=Han}]{4,32}$/u.test(token)) {
    // Han writing has no word separators. Compare short windows within each phrase.
    const sizes = token.length > 4 ? [token.length, token.length + 1, token.length - 1] : [token.length];
    for (const size of sizes) {
      for (const {word,start} of field.hanRuns) {
        for (let i = 0; i + size <= word.length; i++) {
          if (oneEdit(word.slice(i, i + size),token)) {
            return {field, score:field.weight, start:start + i, end:start + i + size};
          }
        }
      }
    }
  }
  return null;
}

// --- F1 stage-2 relaxed fallback helpers ---------------------------------
// R6: longest prefix first ('我想要' must win over '我想'); a bare '请' is
// dropped — stripping it mangled real words like 请求签名.
const TASK_PREFIXES_ZH = ['请帮我看看','请帮我','帮我看看','帮我','我想要','我想','希望','麻烦','请问','能不能','可以','帮忙'].sort((a, b) => b.length - a.length);
const STOP_EN = new Set(['help','me','please','want','need','to','a','an','the','my','our','your','some','how','what','which','do','does','did','can','could','would','should','for','with','and','or','of','in','on','at','by','is','are','was','were','it','its','this','that','these','those','i','im','use','using','one','about','from','then','than','just','very','really']);
let lastSearchPartial = false;

function relaxedQuery(phrase) {
  let q = phrase;
  for (const pre of TASK_PREFIXES_ZH) {
    if (q.startsWith(pre)) { q = q.slice(pre.length); break; }
  }
  return q.trim();
}
// Character-bigram overlap between a CJK query token and a field's text.
// Only used in the relaxed stage; requires >= 4 Han characters and either
// >= 2 overlapping bigrams or >= 50% overlap (R6: long queries keep their
// two most specific bigrams even when the rest is incidental).
function bigramCoverage(field, token) {
  if (token.length < 4 || !isHan(token)) return null;
  const grams = [];
  for (let i = 0; i + 2 <= token.length; i++) grams.push(token.slice(i, i + 2));
  let found = 0, firstPos = -1;
  for (const g of grams) {
    const pos = field.lower.indexOf(g);
    if (pos >= 0) { found++; if (firstPos < 0 || pos < firstPos) firstPos = pos; }
  }
  const coverage = found / grams.length;
  if (found < 2 && coverage < 0.5) return null;
  return {field, score:coverage * field.weight * 0.9, start:firstPos, end:firstPos + 2};
}

// F3: one filter predicate shared by catalog search and suggestions.
function passesFilters(skill, domain, category, tag) {
  return !(domain && skill.domain !== domain) &&
         !(category && skill.category !== category) &&
         !(tag && !skill.tags.includes(tag));
}

function searchSkills(index, query, domain, category, tag) {
  const phrase = query.toLowerCase().trim();
  const tokens = tokenizeQuery(phrase);
  lastSearchPartial = false;
  const results = [];
  for (const {skill, fields} of index) {
    if (!passesFilters(skill, domain, category, tag)) continue;
    const hits = [];
    for (const token of tokens) {
      let best = null;
      for (const field of fields) {
        const match = matchField(field, token);
        if (match && (!best || match.score > best.score)) best = match;
      }
      if (!best) break;
      hits.push(best);
    }
    if ((phrase && !tokens.length) || hits.length !== tokens.length) continue;
    const score = hits.reduce((sum, h) => sum + h.score, 0) + (phrase === skill.name ? 100 : 0);
    results.push({skill, hits, score});
  }
  if (results.length || !phrase) return results.sort((a, b) => b.score - a.score);
  // ---- stage 2: relaxed fallback, only when strict search found nothing ----
  const rp = relaxedQuery(phrase);
  const relaxedTokens = tokenizeQuery(rp).filter(tk => !STOP_EN.has(tk));
  if (!relaxedTokens.length) return results;
  const relaxed = [];
  for (const {skill, fields} of index) {
    if (!passesFilters(skill, domain, category, tag)) continue;
    const hits = [];
    for (const token of relaxedTokens) {
      let best = null;
      for (const field of fields) {
        const m = matchField(field, token) || bigramCoverage(field, token);
        if (m && (!best || m.score > best.score)) best = m;
      }
      if (best) hits.push(best);
    }
    // R6: coverage counts strict matches only (Latin oneEdit fuzziness is
    // excluded; the CJK bigram fallback counts), and must exceed one half,
    // so an unknown token can no longer be silently ignored. Single-token
    // queries keep their typo tolerance.
    const strict = hits.filter(h => !h.fuzzy).length;
    const coverage = strict / relaxedTokens.length;
    if (hits.length && (coverage > 0.5 || (relaxedTokens.length === 1 && hits.length > 0))) {
      const score = hits.reduce((sum, h) => sum + h.score, 0) * coverage
                  + (rp === skill.name ? 100 : 0)
                  + (hits.length === relaxedTokens.length ? 50 : 0);
      relaxed.push({skill, hits, score, partial:true});
    }
  }
  if (relaxed.length) lastSearchPartial = true;
  return relaxed.sort((a, b) => b.score - a.score);
}

// --- F4: external recommendations get their own index over the same fields --
function extPseudo(x) {
  return {
    name: x.name, description: `${x.desc_en} ${x.desc_zh}`,
    domain: 'generic', category: x.group, tags: [], related: [],
    triggers: x.skills.map(e => e.name),
    use_case_en: x.skills.map(e => `${e.name} ${e.desc_en || ''}`).join(' '),
    use_case_zh: x.skills.map(e => `${e.name} ${e.desc_zh || ''}`).join(' '),
  };
}
function buildExtIndex(external, data) {
  return (external || []).map(x => ({x, fields:searchFields(extPseudo(x), data)}));
}
function searchExternal(extIndex, query) {
  const phrase = query.toLowerCase().trim();
  const tokens = tokenizeQuery(phrase);
  if (!tokens.length) return [];
  const results = [];
  for (const {x, fields} of extIndex) {
    const hits = [];
    for (const token of tokens) {
      let best = null;
      for (const field of fields) {
        const m = matchField(field, token);
        if (m && (!best || m.score > best.score)) best = m;
      }
      if (!best) break;
      hits.push(best);
    }
    if (hits.length !== tokens.length) continue;
    results.push({x, hits, score:hits.reduce((s, h) => s + h.score, 0)
                + (phrase === x.name.toLowerCase() ? 100 : 0)});
  }
  return results.sort((a, b) => b.score - a.score);
}

// Suggest rows for the catalog search box: one row per skill, the best of
// {slug, zh title, en title}. Prefix and word-boundary hits outrank the rest.
// F3: honours the active domain/category/tag filters.
function suggestRows(skills, i18n, lang, query, filters) {
  const q = query.toLowerCase().trim();
  if (q.length < 2) return [];
  const rows = [];
  for (const s of skills) {
    if (filters && !passesFilters(s, filters.domain, filters.category, filters.tag)) continue;
    const titleZh = i18n.zh[s.name + '.title'] || '';
    const titleEn = i18n.en[s.name + '.title'] || '';
    const cands = [
      {text: s.name, sub: lang === 'zh' ? titleZh : titleEn},
      {text: titleZh, sub: s.name},
      {text: titleEn, sub: s.name},
    ];
    let best = null;
    for (const c of cands) {
      const lower = c.text.toLowerCase();
      const pos = lower.indexOf(q);
      if (pos < 0) continue;
      const boundary = pos === 0 || /[\s\-_./]/.test(c.text[pos - 1] || '');
      const score = lower === q ? 6 : pos === 0 ? 5 : boundary ? 4 : 3;
      if (!best || score > best.score) best = {text: c.text, sub: c.sub, score, pos};
    }
    if (best) rows.push({...best, skill: s, qLen: q.length});
  }
  return rows.sort((a, b) => b.score - a.score || a.skill.name.localeCompare(b.skill.name)).slice(0, 6);
}
// External candidates: same matching, labelled by group; open the repo on click.
function suggestRowsExt(extIndex, i18n, lang, query) {
  const q = query.toLowerCase().trim();
  if (q.length < 2) return [];
  const rows = [];
  for (const {x} of extIndex) {
    const group = (lang === 'zh' ? i18n.zh : i18n.en)['ext_group_' + x.group] || x.group;
    const cands = [
      {text: x.name, sub: group},
      {text: x.desc_zh, sub: x.name},
      {text: x.desc_en, sub: x.name},
    ];
    let best = null;
    for (const c of cands) {
      const lower = c.text.toLowerCase();
      const pos = lower.indexOf(q);
      if (pos < 0) continue;
      const boundary = pos === 0 || /[\s\-_./]/.test(c.text[pos - 1] || '');
      const score = lower === q ? 6 : pos === 0 ? 5 : boundary ? 4 : 3;
      if (!best || score > best.score) best = {text: c.text, sub: c.sub, score, pos};
    }
    if (best) rows.push({...best, ext: x, qLen: q.length});
  }
  return rows.sort((a, b) => b.score - a.score || a.ext.name.localeCompare(b.ext.name)).slice(0, 2);
}
function markedText(text, ranges, escape) {
  let end = 0, html = '';
  for (const hit of [...ranges].sort((a, b) => a.start - b.start || b.end - a.end)) {
    if (hit.end <= end) continue;
    const start = Math.max(end, hit.start);
    html += escape(text.slice(end, start)) + '<mark>' + escape(text.slice(start, hit.end)) + '</mark>';
    end = hit.end;
  }
  return html + escape(text.slice(end));
}