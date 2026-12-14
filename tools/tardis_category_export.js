/*
 * Tardis wiki category exporter (browser console script).
 *
 * What it does: you give it one or more category names. It walks every sub-category (to any depth) through the
 * wiki's own API, collects the story pages, asks Special:Export for them in batches (current revision only, no
 * templates), joins the batches into ONE XML file and downloads it. No copy and paste.
 *
 * How to use:
 *   1. Open https://tardis.fandom.com/wiki/Special:Export in your browser (same site, so no permission problems).
 *   2. Open the developer console (F12, then the Console tab). If the browser asks, type: allow pasting
 *   3. Paste this whole file and press Enter. Then run, for example:
 *        tardisExport(['Comic stories by Doctor'])
 *        tardisExport(['First Doctor audio stories', 'First Doctor comic stories'])
 *   4. Wait for "DONE" in the console; the file Tardis-categories-<time>.xml downloads by itself.
 *
 * Options (second argument): tardisExport(['Comic stories by Doctor'], {maxPages: 3000, batch: 150, namespaces: [0], includeCategoryPages: false, dryRun: true})
 *   dryRun: true   only lists what it found (page counts per category) and downloads nothing. Use it first.
 *   namespaces     0 = ordinary pages (stories). Leave as [0] unless you want something else.
 *   includeCategoryPages  true also exports the category pages themselves (usually not wanted).
 *
 * It only reads public pages, the same data Special:Export gives you. It waits between requests to be polite.
 */
(function () {
  const API = location.origin + '/api.php';
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const log = (...a) => console.log('[tardisExport]', ...a);

  async function api(params) {
    const q = new URLSearchParams(Object.assign({ format: 'json', formatversion: '2', origin: '*' }, params));
    for (let attempt = 0; attempt < 4; attempt++) {
      const r = await fetch(API + '?' + q.toString(), { credentials: 'same-origin' });
      if (r.ok) return r.json();
      log('API status', r.status, '- retrying');
      await sleep(1500 * (attempt + 1));
    }
    throw new Error('API kept failing for ' + q.toString());
  }

  // all members of one category: {pages: [...titles], subcats: [...category titles]}
  async function members(cat, namespaces) {
    const out = { pages: [], subcats: [] };
    let cont = {};
    do {
      const d = await api(Object.assign({ action: 'query', list: 'categorymembers', cmtitle: cat, cmlimit: '500', cmtype: 'page|subcat', cmprop: 'title|type|ns' }, cont));
      for (const m of d.query.categorymembers) {
        if (m.type === 'subcat') out.subcats.push(m.title);
        else if (namespaces.includes(m.ns)) out.pages.push(m.title);
      }
      cont = d.continue || null;
      if (cont) await sleep(250);
    } while (cont);
    return out;
  }

  async function walk(rootCats, opt) {
    const seen = new Set(), pages = new Set(), perCat = {};
    const queue = rootCats.map(c => (c.startsWith('Category:') ? c : 'Category:' + c.replace(/_/g, ' ')));
    while (queue.length) {
      const cat = queue.shift();
      if (seen.has(cat)) continue;
      seen.add(cat);
      const m = await members(cat, opt.namespaces);
      perCat[cat] = m.pages.length;
      m.pages.forEach(p => pages.add(p));
      m.subcats.forEach(s => { if (!seen.has(s)) queue.push(s); });
      if (opt.includeCategoryPages) m.subcats.forEach(s => pages.add(s));
      log('category', cat, '->', m.pages.length, 'pages,', m.subcats.length, 'sub-categories; total so far', pages.size);
      if (pages.size > opt.maxPages) throw new Error('More than maxPages (' + opt.maxPages + ') pages found. Narrow the category or raise maxPages.');
      await sleep(250);
    }
    return { pages: [...pages].sort(), perCat };
  }

  // Special:Export for a batch of titles; returns the XML text
  async function exportBatch(titles) {
    const body = new URLSearchParams();
    body.set('title', 'Special:Export');
    body.set('pages', titles.join('\n'));
    body.set('curonly', '1');          // current revision only
    body.set('action', 'submit');      // no 'templates' field, so templates are not included
    for (let attempt = 0; attempt < 4; attempt++) {
      const r = await fetch(location.origin + '/wiki/Special:Export', { method: 'POST', body, credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
      const t = await r.text();
      if (r.ok && t.indexOf('<mediawiki') !== -1) return t;
      log('export status', r.status, '- retrying');
      await sleep(2000 * (attempt + 1));
    }
    throw new Error('Special:Export kept failing for a batch starting ' + titles[0]);
  }

  // join several exports into one: keep the first header (siteinfo) and every <page>...</page>
  function join(xmls) {
    const head = xmls[0].slice(0, xmls[0].indexOf('<page>') === -1 ? xmls[0].indexOf('</mediawiki>') : xmls[0].indexOf('<page>'));
    let body = '';
    for (const x of xmls) {
      const a = x.indexOf('<page>'), b = x.lastIndexOf('</page>');
      if (a !== -1 && b !== -1) body += x.slice(a, b + '</page>'.length) + '\n';
    }
    return head + body + '</mediawiki>\n';
  }

  function download(name, text) {
    const url = URL.createObjectURL(new Blob([text], { type: 'application/xml' }));
    const a = document.createElement('a');
    a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  window.tardisExport = async function (cats, options) {
    const opt = Object.assign({ maxPages: 6000, batch: 150, namespaces: [0], includeCategoryPages: false, dryRun: false }, options || {});
    if (!Array.isArray(cats) || !cats.length) { log('give it a list, e.g. tardisExport(["Comic stories by Doctor"])'); return; }
    log('walking categories', cats);
    const { pages, perCat } = await walk(cats, opt);
    log('found', pages.length, 'pages in', Object.keys(perCat).length, 'categories');
    if (opt.dryRun) { console.table(perCat); log('dry run: nothing downloaded'); return pages; }
    const xmls = [];
    for (let i = 0; i < pages.length; i += opt.batch) {
      const chunk = pages.slice(i, i + opt.batch);
      xmls.push(await exportBatch(chunk));
      log('exported', Math.min(i + opt.batch, pages.length), 'of', pages.length);
      await sleep(800);
    }
    const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
    const xml = join(xmls);
    log('pages in the file:', (xml.match(/<page>/g) || []).length);
    download('Tardis-categories-' + stamp + '.xml', xml);
    log('DONE');
    return pages;
  };
  log('ready. Try: tardisExport(["Comic stories by Doctor"], {dryRun: true})');
})();
