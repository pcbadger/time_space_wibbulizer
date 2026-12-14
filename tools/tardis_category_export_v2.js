/*
 * Tardis wiki category exporter, version 2 (browser console script). Functions: tardisExportV2 and tardisExportTitlesV2 (the V2 names are on purpose, so a cached older copy cannot answer).
 *
 * What it does: you give it one or more category names. It walks every sub-category (to any depth) through the
 * wiki's own API, collects the story pages, asks Special:Export for them in batches (current revision only, no
 * templates), joins the batches into ONE XML file and downloads it. No copy and paste.
 *
 * How to use:
 *   1. Open https://tardis.fandom.com/wiki/Special:Export in your browser (same site, so no permission problems).
 *   2. Open the developer console (F12, then the Console tab). If the browser asks, type: allow pasting
 *   3. Paste this whole file and press Enter. Then run, for example:
 *        tardisExportV2(['Comic stories by Doctor'])
 *        tardisExportV2(['First Doctor audio stories', 'First Doctor comic stories'])
 *   4. Wait for "DONE" in the console; the file Tardis-categories-<time>.xml downloads by itself.
 *
 * Chunked downloads (14 Dec 2026): pages are exported 1000 at a time. After each 1000 the script builds that part, zips it
 * (Tardis-categories-<time>-part01.zip, part02, ...), downloads it, pauses (default 20 seconds), then carries on. If the wiki
 * rate-limits it, it waits and retries (using the Retry-After header when there is one) instead of failing. If it still
 * has to stop, it prints what is left and keeps the titles in window.tardisRemaining; carry on later with
 *        tardisExportTitlesV2(window.tardisRemaining)
 *   Your browser may ask once whether this site may download multiple files: allow it.
 *
 * Options (second argument): tardisExportV2(['Comic stories by Doctor'], {maxPages: 20000, chunk: 1000, pause: 20000, batch: 150, namespaces: [0], includeCategoryPages: false, dryRun: true})
 *   dryRun: true   only lists what it found (page counts per category) and downloads nothing. Use it first.
 *   namespaces     0 = ordinary pages (stories). Leave as [0] unless you want something else.
 *   includeCategoryPages  true also exports the category pages themselves (usually not wanted).
 *
 * It only reads public pages, the same data Special:Export gives you. It waits between requests to be polite.
 */
(function () {
  const API = location.origin + '/api.php';
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const log = (...a) => console.log('[tardisExportV2]', ...a);

  // wait before a retry: Retry-After if the wiki sends one, otherwise 15 s, 30 s, 45 s ... (rate limits clear if you wait)
  async function backoff(r, attempt, what) {
    const ra = Number((r.headers && r.headers.get && r.headers.get('Retry-After')) || 0);
    const wait = Math.max(ra * 1000, 15000 * (attempt + 1));
    log(what, 'status', r.status, '- waiting', Math.round(wait / 1000), 's then retrying (attempt', attempt + 1, 'of 8)');
    await sleep(wait);
  }

  async function api(params) {
    const q = new URLSearchParams(Object.assign({ format: 'json', formatversion: '2', origin: '*' }, params));
    for (let attempt = 0; attempt < 8; attempt++) {
      const r = await fetch(API + '?' + q.toString(), { credentials: 'same-origin' });
      if (r.ok) return r.json();
      await backoff(r, attempt, 'API');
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
    for (let attempt = 0; attempt < 8; attempt++) {
      const r = await fetch(location.origin + '/wiki/Special:Export', { method: 'POST', body, credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
      const t = await r.text();
      if (r.ok && t.indexOf('<mediawiki') !== -1) return t;
      await backoff(r, attempt, 'export');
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

  // ---- minimal zip writer (one entry, deflate when the browser can, otherwise stored) ----
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(u8) { let c = 0xFFFFFFFF; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  async function deflateRaw(u8) {
    if (typeof CompressionStream === 'undefined') return null;
    const cs = new CompressionStream('deflate-raw');
    const out = await new Response(new Blob([u8]).stream().pipeThrough(cs)).arrayBuffer();
    return new Uint8Array(out);
  }
  async function makeZip(name, text) {
    const raw = new TextEncoder().encode(text), nm = new TextEncoder().encode(name);
    const crc = crc32(raw); let data = await deflateRaw(raw), method = 8;
    if (!data) { data = raw; method = 0; }
    const d = new Date(), time = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1), date = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    const lh = new DataView(new ArrayBuffer(30));
    lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true); lh.setUint16(6, 0x0800, true); lh.setUint16(8, method, true);
    lh.setUint16(10, time, true); lh.setUint16(12, date, true); lh.setUint32(14, crc, true);
    lh.setUint32(18, data.length, true); lh.setUint32(22, raw.length, true); lh.setUint16(26, nm.length, true); lh.setUint16(28, 0, true);
    const cd = new DataView(new ArrayBuffer(46));
    cd.setUint32(0, 0x02014b50, true); cd.setUint16(4, 20, true); cd.setUint16(6, 20, true); cd.setUint16(8, 0x0800, true); cd.setUint16(10, method, true);
    cd.setUint16(12, time, true); cd.setUint16(14, date, true); cd.setUint32(16, crc, true);
    cd.setUint32(20, data.length, true); cd.setUint32(24, raw.length, true); cd.setUint16(28, nm.length, true); cd.setUint32(42, 0, true);
    const cdOffset = 30 + nm.length + data.length, cdSize = 46 + nm.length;
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, 1, true); end.setUint16(10, 1, true); end.setUint32(12, cdSize, true); end.setUint32(16, cdOffset, true);
    return new Blob([lh, nm, data, cd, nm, end], { type: 'application/zip' });
  }
  function save(name, blob) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  // export a list of titles in chunks of opt.chunk (default 1000): each chunk becomes one zip, then a pause
  async function exportInChunks(titles, opt, state) {
    const stamp = state.stamp;
    for (let c = 0; c < titles.length; c += opt.chunk) {
      const part = titles.slice(c, c + opt.chunk), xmls = [];
      try {
        for (let i = 0; i < part.length; i += opt.batch) {
          xmls.push(await exportBatch(part.slice(i, i + opt.batch)));
          log('part', state.part + 1, ': exported', Math.min(i + opt.batch, part.length), 'of', part.length);
          await sleep(800);
        }
      } catch (e) {
        window.tardisRemaining = titles.slice(c);
        log('STOPPED:', e.message, '- ', window.tardisRemaining.length, 'titles left in window.tardisRemaining; carry on later with tardisExportTitlesV2(window.tardisRemaining)');
        throw e;
      }
      state.part += 1;
      const xml = join(xmls), n = (xml.match(/<page>/g) || []).length;
      const base = 'Tardis-categories-' + stamp + '-part' + String(state.part).padStart(2, '0');
      save(base + '.zip', await makeZip(base + '.xml', xml));
      state.total += n;
      log('downloaded', base + '.zip', '(', n, 'pages; running total', state.total, ')');
      if (c + opt.chunk < titles.length) { log('pausing', Math.round(opt.pause / 1000), 's before the next 1000'); await sleep(opt.pause); }
    }
  }

  const DEFAULTS = { maxPages: 20000, chunk: 1000, pause: 20000, batch: 150, namespaces: [0], includeCategoryPages: false, dryRun: false };
  const stampNow = () => new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);

  window.tardisExportV2 = async function (cats, options) {
    const opt = Object.assign({}, DEFAULTS, options || {});
    if (!Array.isArray(cats) || !cats.length) { log('give it a list, e.g. tardisExportV2(["Comic stories by Doctor"])'); return; }
    log('walking categories', cats);
    const { pages, perCat } = await walk(cats, opt);
    log('found', pages.length, 'pages in', Object.keys(perCat).length, 'categories');
    if (opt.dryRun) { console.table(perCat); log('dry run: nothing downloaded;', Math.ceil(pages.length / opt.chunk), 'zip part(s) would be made'); return pages; }
    const state = { part: 0, total: 0, stamp: stampNow() };
    await exportInChunks(pages, opt, state);
    log('DONE:', state.total, 'pages in', state.part, 'zip file(s)');
    return pages;
  };
  // carry on with a list of titles (for example window.tardisRemaining after a stop)
  window.tardisExportTitlesV2 = async function (titles, options) {
    const opt = Object.assign({}, DEFAULTS, options || {});
    const state = { part: 0, total: 0, stamp: stampNow() };
    await exportInChunks(titles, opt, state);
    log('DONE:', state.total, 'pages in', state.part, 'zip file(s)');
  };
  log('V2 loaded (chunked zips, 1000 pages at a time). Try: tardisExportV2(["Comic stories by Doctor"], {dryRun: true})');
})();
