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
function matchField(field, token) {
  const pos = field.lower.indexOf(token);
  if (pos >= 0) {
    const strength = field.lower === token ? 5 : (pos === 0 ? 4 : 3);
    return {field, score:strength * field.weight, start:pos, end:pos + token.length};
  }
  if (/^[a-z]{4,}$/.test(token)) {
    const hit = field.words.find(({word}) => oneEdit(word, token));
    if (hit) return {field, score:field.weight, start:hit.start, end:hit.start + hit.word.length};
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
function searchSkills(index, query, domain, category, tag) {
  const phrase = query.toLowerCase().trim();
  // Keep CJK phrases intact for substring matches and split Latin identifiers at hyphens.
  const tokens = [...new Set(phrase.match(/[a-z0-9]+|[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]+|[\p{L}\p{M}]+/gu) || [])];
  const results = [];
  for (const {skill, fields} of index) {
    if ((domain && skill.domain !== domain) || (category && skill.category !== category) ||
        (tag && !skill.tags.includes(tag))) continue;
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
  return results.sort((a, b) => b.score - a.score);
}
// Suggest rows for the catalog search box: one row per skill, the best of
// {slug, zh title, en title}. Prefix and word-boundary hits outrank the rest.
function suggestRows(skills, i18n, lang, query) {
  const q = query.toLowerCase().trim();
  if (q.length < 2) return [];
  const rows = [];
  for (const s of skills) {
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
  return rows.sort((a, b) => b.score - a.score || a.skill.name.localeCompare(b.skill.name)).slice(0, 8);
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
