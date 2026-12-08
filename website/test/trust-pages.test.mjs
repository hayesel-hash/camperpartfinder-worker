// About/Contact pages and operator details (Larry, 8 Dec 2026): affiliate networks review these before approval.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {PAGES, OPERATOR, CONTACT_EMAIL} from '../static-pages.mjs';
import {renderSiteSitemap} from '../api/_lib/render.mjs';

test('about and contact pages exist and name the operator and email', () => {
  for (const k of ['about/index.html', 'contact/index.html', 'terms/index.html', 'privacy/index.html']) {
    assert.ok(PAGES[k], k);
    assert.ok(PAGES[k].body.includes(OPERATOR), k + ' names the operator');
    assert.ok(PAGES[k].body.includes('mailto:' + CONTACT_EMAIL), k + ' links the contact email');
  }
});

test('contact email is a real camperpartfinder.com address', () => {
  assert.match(CONTACT_EMAIL, /^[a-z0-9._-]+@camperpartfinder\.com$/i);
});

test('privacy page discloses Vercel Web Analytics and terms disclose Amazon Associates', () => {
  assert.match(PAGES['privacy/index.html'].body, /Vercel Web Analytics/);
  assert.doesNotMatch(PAGES['privacy/index.html'].body, /third-party analytics/);
  assert.match(PAGES['terms/index.html'].body, /as an Amazon Associate we earn from qualifying purchases/i);
});

test('footers and site sitemap link About and Contact', async () => {
  const home = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const render = await readFile(new URL('../api/_lib/render.mjs', import.meta.url), 'utf8');
  for (const s of [home, render]) { assert.ok(s.includes('href="/about/"')); assert.ok(s.includes('href="/contact/"')); }
  const xml = renderSiteSitemap({origin: 'https://camperpartfinder.com', categories: [], brands: []});
  assert.ok(xml.includes('https://camperpartfinder.com/about/') && xml.includes('https://camperpartfinder.com/contact/'));
});
