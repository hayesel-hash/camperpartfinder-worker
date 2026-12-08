import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';

test('homepage AI photo search button opens ChatGPT with the generic camper-part prompt, above the search box', async () => {
  const home = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const m = home.match(/<a class="photo-search" href="(https:\/\/chatgpt\.com\/\?q=[^"]+)" target="_blank" rel="noopener noreferrer">AI photo search<\/a>/);
  assert.ok(m, 'button present');
  const q = new URL(m[1]).searchParams.get('q');
  assert.match(q, /photo of a caravan, motorhome or RV part I need to replace/);
  assert.match(q, /camperpartfinder\.com/);
  assert.ok(home.indexOf('class="ai-photo"') < home.indexOf('class="search"'), 'above the search box');
});
