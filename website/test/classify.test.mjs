import {test} from 'node:test';
import assert from 'node:assert/strict';
import {agentOf, requestKind, referrerPlatform, originOf, countryOf, SEARCH_BOT} from '../api/_lib/classify.mjs';

test('AI platforms and crawlers are identified from the user agent', () => {
  assert.equal(agentOf('Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ChatGPT-User/1.0; +https://openai.com/bot)'), 'chatgpt-user');
  assert.equal(agentOf('Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)'), 'oai-searchbot');
  assert.equal(agentOf('Mozilla/5.0 (compatible; GPTBot/1.2)'), 'gptbot');
  assert.equal(agentOf('Mozilla/5.0 (compatible; Claude-User/1.0; +Claude-User@anthropic.com)'), 'claude-user');
  assert.equal(agentOf('Mozilla/5.0 (compatible; ClaudeBot/1.0; +claudebot@anthropic.com)'), 'claudebot');
  assert.equal(agentOf('Mozilla/5.0 (compatible; PerplexityBot/1.0)'), 'perplexitybot');
  assert.equal(agentOf('Mozilla/5.0 (Linux; Android 6.0.1) (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'), 'googlebot');
  assert.equal(agentOf('Mozilla/5.0 (compatible; bingbot/2.0)'), 'bingbot');
  assert.equal(agentOf('curl/8.5.0'), 'other-bot');
});

test('unidentifiable visitors stay unknown rather than being guessed', () => {
  assert.equal(agentOf(''), 'unknown');
  assert.equal(agentOf(undefined), 'unknown');
  assert.equal(agentOf('SomethingCustom/1.0'), 'unknown');
  assert.equal(agentOf('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1'), 'browser');
});

test('search-bot detection for the higher rate limit', () => {
  assert.ok(SEARCH_BOT.test('Googlebot/2.1'));
  assert.ok(SEARCH_BOT.test('Claude-User/1.0'));
  assert.ok(!SEARCH_BOT.test('Applebot-Extended/1.0'));
  assert.ok(!SEARCH_BOT.test('GPTBot/1.0'));
});

test('request kinds', () => {
  assert.equal(requestKind('/'), 'home');
  assert.equal(requestKind('/parts/'), 'brands');
  assert.equal(requestKind('/parts/wfco/'), 'brand');
  assert.equal(requestKind('/parts/wfco/8935/'), 'part');
  assert.equal(requestKind('/categories/water-systems/'), 'category');
  assert.equal(requestKind('/search/'), 'search');
  assert.equal(requestKind('/api/lookup/'), 'api-lookup');
  assert.equal(requestKind('/api/part'), 'other');
  assert.equal(requestKind('/go/recpro-store/x/'), 'go');
  assert.equal(requestKind('/sitemaps/grote.xml'), 'sitemap');
  assert.equal(requestKind('/style.css'), 'other');
});

test('referrer platforms, with unknown kept as unknown', () => {
  assert.equal(referrerPlatform('https://chatgpt.com/', 'https://camperpartfinder.com/parts/a/b/'), 'chatgpt');
  assert.equal(referrerPlatform('', 'https://camperpartfinder.com/parts/a/b/?utm_source=chatgpt.com'), 'chatgpt');
  assert.equal(referrerPlatform('https://claude.ai/chat/x', 'https://camperpartfinder.com/'), 'claude');
  assert.equal(referrerPlatform('https://www.perplexity.ai/search', 'https://camperpartfinder.com/'), 'perplexity');
  assert.equal(referrerPlatform('https://www.google.co.uk/', 'https://camperpartfinder.com/'), 'google');
  assert.equal(referrerPlatform('https://camperpartfinder.com/parts/', 'https://camperpartfinder.com/'), 'internal');
  assert.equal(referrerPlatform('https://www.irv2.com/forums/x', 'https://camperpartfinder.com/'), 'other:irv2.com');
  assert.equal(referrerPlatform('', 'https://camperpartfinder.com/'), 'unknown');
  assert.equal(referrerPlatform('not a url', 'https://camperpartfinder.com/'), 'unknown');
});

test('internal requests need the internal key or the internal user agent', () => {
  const h = (o) => (n) => o[n] || '';
  const env = {CPF_INTERNAL_KEY: 'k'.repeat(20)};
  assert.equal(originOf(h({'x-cpf-internal': 'k'.repeat(20)}), env), 'internal');
  assert.equal(originOf(h({'x-cpf-internal': 'wrong'}), env), 'external');
  assert.equal(originOf(h({'x-cpf-internal': 'short'}), {CPF_INTERNAL_KEY: 'short'}), 'external');
  assert.equal(originOf(h({'user-agent': 'CamperPartFinder-Internal/1 (release check)'}), {}), 'internal');
  assert.equal(originOf(h({}), env), 'external');
  assert.equal(countryOf(h({'x-vercel-ip-country': 'gb'})), 'GB');
  assert.equal(countryOf(h({})), '--');
});
