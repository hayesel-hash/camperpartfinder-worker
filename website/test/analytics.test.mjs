import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {shell, VERCEL_ANALYTICS} from '../api/_lib/render.mjs';

const SRC = '<script defer src="/_vercel/insights/script.js"></script>';

test('every rendered page loads Vercel Web Analytics once, inside <head>', () => {
  const html = shell({title: 'T', description: 'D', canonical: 'https://camperpartfinder.com/x/', body: '<p>x</p>'});
  const head = html.slice(0, html.indexOf('</head>'));
  assert.equal(head.split(SRC).length - 1, 1);
  assert.ok(head.includes(VERCEL_ANALYTICS));
});

test('the homepage template loads Vercel Web Analytics once, inside <head>', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const head = html.slice(0, html.indexOf('</head>'));
  assert.equal(head.split(SRC).length - 1, 1);
});
