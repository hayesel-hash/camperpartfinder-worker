// Photo search (8 Dec 2026): one photo, read on the visitor's own phone, no AI and no running cost.
// 1. The tile opens the camera (a plain link to ChatGPT stays as the no-JavaScript fallback).
// 2. The photo is read in the browser: barcodes (BarcodeDetector where the browser has it) and printed text
//    (Tesseract, served from our own /vendor/tesseract/, loaded only when a photo is taken).
//    Barcodes use the browser's own reader where there is one, otherwise ZXing from /vendor/barcode/.
// 3. The numbers read are checked against our parts (/api/photo-match/). One match: open its page.
// 4. No match: the same photo goes to ChatGPT through the phone's share menu, with the question filled in
//    (also copied to the clipboard, as some apps drop shared text). Nothing is uploaded to us.
// Shared by BoatPartMatch and CamperPartFinder; everything site-specific comes from the tile's data attributes.

export const NUMBER_TOKEN = /[A-Z0-9][A-Z0-9./-]{0,24}[A-Z0-9]/g;

// Candidate part numbers from OCR text: tokens with at least two digits, plus adjacent pairs joined
// (a number printed as "18 3104" or split across a line break). Longest and most digit-heavy first.
export function candidatesFromText(text) {
  const clean = String(text || '').toUpperCase().replace(/[|\\_]/g, ' ').replace(/[–—]/g, '-');
  const lines = clean.split(/\n+/);
  const out = new Map();
  const add = (raw) => {
    const t = raw.replace(/^[./-]+|[./-]+$/g, '');
    const norm = t.replace(/[^A-Z0-9]/g, '');
    if (norm.length < 4 || norm.length > 24) return;
    const digits = (norm.match(/[0-9]/g) || []).length;
    if (digits < 2) return;
    if (/^(19|20)\d\d$/.test(norm)) return; // a bare year
    if (!out.has(norm)) out.set(norm, {raw: t, norm, score: digits * 2 + norm.length + (/[A-Z]/.test(norm) && digits >= 3 ? 3 : 0)});
  };
  for (const line of lines) {
    const tokens = line.match(NUMBER_TOKEN) || [];
    tokens.forEach(add);
    for (let i = 0; i + 1 < tokens.length; i++) if (tokens[i].length <= 8 && tokens[i + 1].length <= 8 && /[0-9]/.test(tokens[i]) && /[0-9]/.test(tokens[i + 1])) add(tokens[i] + '-' + tokens[i + 1]);
  }
  return [...out.values()].sort((a, b) => b.score - a.score).slice(0, 15).map((c) => c.raw);
}

// Barcode numbers (EAN-8, UPC-A, EAN-13, GTIN-14) with a valid check digit.
export function isGtin(s) {
  const d = String(s || '');
  if (!/^(\d{8}|\d{12,14})$/.test(d)) return false;
  const digits = d.split('').map(Number);
  const check = digits.pop();
  const sum = digits.reverse().reduce((acc, n, i) => acc + n * (i % 2 === 0 ? 3 : 1), 0);
  return (10 - (sum % 10)) % 10 === check;
}
export function gtinsFromText(text) {
  const found = String(text || '').replace(/[^0-9\s]/g, ' ').replace(/(\d)\s(?=\d)/g, '$1').match(/\d{8,14}/g) || [];
  return [...new Set(found.filter(isGtin))].slice(0, 5);
}

// Downscale the photo: much faster to read on a phone, and Tesseract does its own thresholding.
async function prepare(file, doc) {
  const bmp = await createImageBitmap(file);
  const scale = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
  const canvas = doc.createElement('canvas');
  canvas.width = Math.round(bmp.width * scale); canvas.height = Math.round(bmp.height * scale);
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  ctx.drawImage(bmp, 0, 0, canvas.width, canvas.height);
  return {bmp, canvas};
}

// Native barcode reader where the browser has one (Chrome on Android); otherwise the ZXing reader (about 1 MB,
// served from /vendor/barcode/ and loaded only when a photo is taken), which covers iPhones too.
let ponyfillPromise = null;
function barcodePonyfill(doc, win) {
  if (!ponyfillPromise) {
    ponyfillPromise = new Promise((resolve, reject) => {
      const s = doc.createElement('script');
      s.src = '/vendor/barcode/ponyfill.js'; s.async = true;
      s.onload = () => {
        const api = win.BarcodeDetectionAPI;
        if (!api) return reject(new Error('no barcode reader'));
        api.setZXingModuleOverrides({locateFile: (path, prefix) => (path.endsWith('.wasm') ? '/vendor/barcode/zxing_reader.wasm' : prefix + path)});
        resolve(api.BarcodeDetector);
      };
      s.onerror = () => reject(new Error('barcode reader failed to load'));
      doc.head.append(s);
    }).catch((e) => { ponyfillPromise = null; throw e; });
  }
  return ponyfillPromise;
}
async function readBarcodes(bmp, doc, win) {
  const want = ['ean_13', 'ean_8', 'upc_a', 'upc_e', 'code_128', 'code_39'];
  try {
    if ('BarcodeDetector' in win) {
      const formats = await win.BarcodeDetector.getSupportedFormats();
      const use = want.filter((f) => formats.includes(f));
      if (use.length) {
        const codes = await new win.BarcodeDetector({formats: use}).detect(bmp);
        if (codes.length) return codes.map((c) => String(c.rawValue || '').trim()).filter(Boolean);
      }
    }
    const Detector = await barcodePonyfill(doc, win);
    const codes = await new Detector({formats: want}).detect(bmp);
    return codes.map((c) => String(c.rawValue || '').trim()).filter(Boolean);
  } catch { return []; }
}

let workerPromise = null;
function ocrWorker(win) {
  if (!workerPromise) {
    workerPromise = (async () => {
      const mod = await import('/vendor/tesseract/tesseract.esm.min.js');
      const T = mod.default || mod;
      const worker = await T.createWorker('eng', 1, {
        workerPath: '/vendor/tesseract/worker.min.js',
        corePath: '/vendor/tesseract/',
        langPath: '/vendor/tesseract/lang',
        gzip: true,
        workerBlobURL: false,
      });
      await worker.setParameters({tessedit_pageseg_mode: '11'});
      return worker;
    })().catch((e) => { workerPromise = null; throw e; });
  }
  return workerPromise;
}

async function readText(canvas, win) {
  const worker = await ocrWorker(win);
  const {data} = await worker.recognize(canvas);
  return data?.text || '';
}

const withTimeout = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);

export function setupPhotoSearch(doc = document, win = window) {
  const tile = doc.querySelector('[data-photo-search]');
  if (!tile || !win.File || !win.createImageBitmap) return; // old browsers keep the plain ChatGPT link
  const prompt = tile.dataset.prompt || '';
  const chatUrl = tile.getAttribute('href');
  const input = doc.createElement('input');
  input.type = 'file'; input.accept = 'image/*'; input.setAttribute('capture', 'environment'); input.hidden = true;
  doc.body.append(input);

  const panel = doc.createElement('div');
  panel.className = 'ps-panel'; panel.hidden = true; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'true'); panel.setAttribute('aria-label', 'Photo search');
  panel.innerHTML = '<div class="ps-box"><button type="button" class="ps-close" aria-label="Close">×</button><img class="ps-thumb" alt=""><div class="ps-body" aria-live="polite"></div></div>';
  doc.body.append(panel);
  const body = panel.querySelector('.ps-body');
  const thumb = panel.querySelector('.ps-thumb');
  const close = () => { panel.hidden = true; doc.body.classList.remove('ps-open'); input.value = ''; };
  panel.querySelector('.ps-close').addEventListener('click', close);
  panel.addEventListener('click', (e) => { if (e.target === panel) close(); });
  doc.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panel.hidden) close(); });

  const el = (tag, cls, text) => { const n = doc.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  let currentFile = null;

  // Saves the photo so it can be attached in ChatGPT on the web (a camera
  // capture is not always kept in the phone's gallery).
  function savePhoto(file) {
    try {
      const ext = (file.type.split('/')[1] || 'jpg').replace('jpeg', 'jpg');
      const a = doc.createElement('a');
      a.href = URL.createObjectURL(file); a.download = 'part-photo.' + ext; a.hidden = true;
      doc.body.append(a); a.click(); a.remove();
      return true;
    } catch { return false; }
  }

  function showSending(read) {
    body.replaceChildren();
    body.append(el('h2', null, 'We couldn’t clearly identify the part from that photo'));
    body.append(el('p', 'ps-lead', 'ChatGPT can identify it for you:'));
    if (read.length && /psdebug/.test(win.location.search)) body.append(el('p', 'ps-read', 'We read: ' + read.slice(0, 4).join(', ')));

    // 1. ChatGPT in the browser: works without the app (photos need a ChatGPT sign-in).
    const web = el('button', 'ps-share ps-web'); web.type = 'button';
    web.append(el('span', null, 'Ask ChatGPT in your browser'), el('small', null, 'Sign-in needed for photos'));
    web.addEventListener('click', () => {
      const saved = currentFile ? savePhoto(currentFile) : false;
      win.navigator.clipboard?.writeText(prompt).catch(() => {});
      win.open(chatUrl, '_blank', 'noopener');
      note.textContent = saved
        ? 'ChatGPT has opened with the question typed in, and your photo has been saved to your phone. In ChatGPT, tap + (attach), choose part-photo, then send.'
        : 'ChatGPT has opened with the question typed in. In ChatGPT, tap + (attach), add your photo, then send.';
    });
    body.append(web);

    // 2. The ChatGPT app, through the phone's share menu (only where the browser can share photos).
    const files = currentFile ? [currentFile] : [];
    if (files.length && win.navigator.canShare?.({files})) {
      const app = el('button', 'ps-app'); app.type = 'button';
      app.append(el('span', null, 'Send to the ChatGPT app'), el('small', null, 'Then pick ChatGPT from the list'));
      app.addEventListener('click', async () => {
        try { await win.navigator.clipboard?.writeText(prompt); } catch { /* clipboard is a bonus */ }
        try { await win.navigator.share({files, text: prompt, title: 'Identify this part'}); }
        catch (e) { if (e?.name !== 'AbortError') note.textContent = 'Sharing didn’t work on this phone. Use “Ask ChatGPT in your browser” instead.'; }
      });
      body.append(app);
    }

    const note = el('p', 'ps-note', 'ChatGPT identifies the part from your photo and finds it on our site. The question is also copied, in case ChatGPT doesn’t fill it in.');
    body.append(note);
    const again = el('button', 'ps-again', 'Try another photo'); again.type = 'button';
    again.addEventListener('click', () => input.click());
    body.append(again);
  }

  function showMatches(matches) {
    body.replaceChildren();
    if (matches.length === 1) {
      const m = matches[0];
      body.append(el('h2', null, 'Found it: ' + m.manufacturer + ' ' + m.number));
      if (m.name) body.append(el('p', 'ps-read', m.name));
      body.append(el('p', 'ps-note', 'Opening the part page…'));
      win.location.assign(m.page_url);
      return;
    }
    body.append(el('h2', null, matches.length + ' possible matches'));
    const list = el('ul', 'ps-list');
    for (const m of matches) {
      const li = el('li'); const a = el('a', null, m.manufacturer + ' ' + m.number + (m.name ? ' · ' + m.name : ''));
      a.href = m.page_url; li.append(a); list.append(li);
    }
    body.append(list);
    body.append(el('p', 'ps-note', 'Check the number on your part matches before you buy.'));
  }

  tile.addEventListener('click', (e) => { e.preventDefault(); input.click(); });
  input.addEventListener('change', async () => {
    const file = input.files?.[0];
    if (!file) return;
    currentFile = file;
    panel.hidden = false; doc.body.classList.add('ps-open');
    try { thumb.src = URL.createObjectURL(file); } catch { thumb.removeAttribute('src'); }
    body.replaceChildren(el('h2', null, 'Reading your photo…'), el('p', 'ps-note', 'Looking for a part number or barcode. This takes a few seconds.'));
    let numbers = [], gtins = [];
    try {
      const {bmp, canvas} = await prepare(file, doc);
      const [codes, text] = await Promise.all([withTimeout(readBarcodes(bmp, doc, win), 15000).catch(() => []), withTimeout(readText(canvas, win), 25000).catch(() => '')]);
      gtins = [...new Set([...codes.filter(isGtin), ...gtinsFromText(text)])].slice(0, 5);
      numbers = [...new Set([...codes.filter((c) => !isGtin(c)), ...candidatesFromText(text)])].slice(0, 15);
      if (/psdebug/.test(win.location.search)) win.console.info('photo-search', JSON.stringify({codes, text, numbers, gtins}));
    } catch { /* unreadable image: fall through to ChatGPT */ }
    if (!numbers.length && !gtins.length) return showSending([]);
    try {
      const res = await win.fetch('/api/photo-match/', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({numbers, gtins})});
      const data = await res.json();
      const matches = Array.isArray(data?.matches) ? data.matches : [];
      if (matches.length) return showMatches(matches);
    } catch { /* search unavailable: still offer ChatGPT */ }
    showSending([...gtins, ...numbers]);
  });
}

if (typeof document !== 'undefined') setupPhotoSearch();
