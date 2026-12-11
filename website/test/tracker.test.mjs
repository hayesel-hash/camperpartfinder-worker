// Engagement beacon: prerendered pages report once the visitor opens them; the homepage carries the beacon.
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {TRACKER_SCRIPT, injectTracker, shell} from '../api/_lib/render.mjs';

function runBeacon({prerendering = false, webdriver = false, pathname = '/parts/thetford/33368/'} = {}) {
  const sent = [], listeners = {};
  const document = {prerendering, referrer: 'https://www.google.com/', visibilityState: 'visible',
    addEventListener(name, fn) { (listeners[name] ||= []).push(fn); }};
  vm.runInNewContext(TRACKER_SCRIPT.replace(/^<script>/, '').replace(/<\/script>$/, ''), {
    document, navigator: {webdriver}, location: {pathname, origin: 'https://camperpartfinder.com'}, URL,
    addEventListener() {}, setTimeout() { return 1; }, clearTimeout() {},
    fetch(url, opts) { sent.push({url, ...JSON.parse(opts.body)}); return Promise.resolve(); }});
  return {sent, fire(name) { for (const fn of listeners[name] || []) fn(); }};
}

test('a normal view is reported with its referrer class', () => {
  assert.deepEqual(runBeacon().sent, [{url: '/api/engagement', path: '/parts/thetford/33368/', referrer: 'google', event: 'view'}]);
});
test('a prerendered page reports nothing until activated, then reports the view', () => {
  const b = runBeacon({prerendering: true});
  assert.equal(b.sent.length, 0);
  b.fire('prerenderingchange');
  assert.equal(b.sent[0]?.event, 'view');
});
test('automation-flagged browsers are ignored', () => assert.equal(runBeacon({webdriver: true}).sent.length, 0));
test('the homepage path is accepted', () => assert.equal(runBeacon({pathname: '/'}).sent[0].path, '/'));
test('injectTracker adds the beacon once, before </body>', () => {
  const once = injectTracker('<html><body><p>x</p></body></html>');
  assert.ok(once.endsWith(TRACKER_SCRIPT + '</body></html>'));
  assert.equal(injectTracker(once), once);
});
test('shell pages still carry the beacon', () => {
  assert.ok(shell({title: 't', description: 'd', canonical: 'https://camperpartfinder.com/', body: ''}).includes(TRACKER_SCRIPT));
});

test('tracker counts clicks on /go/amazon-us/ links as Amazon clicks with their ASIN', async () => {
  const {TRACKER_SCRIPT} = await import('../api/_lib/render.mjs');
  assert.ok(TRACKER_SCRIPT.includes('u.pathname.startsWith("/go/amazon-us/")'));
  assert.ok(TRACKER_SCRIPT.includes('send("amazon:US:"+u.searchParams.get("a"))'));
  new Function(TRACKER_SCRIPT.replace(/^<script>|<\/script>$/g, '')); // still parses
});

test('a trusted click on an Amazon button adds the referrer class and click time; contextmenu sets them without counting', () => {
  const listeners = {};
  const document = {prerendering: false, referrer: 'https://www.google.com/', visibilityState: 'visible',
    addEventListener(name, fn) { (listeners[name] ||= []).push(fn); }};
  const sent = [];
  vm.runInNewContext(TRACKER_SCRIPT.replace(/^<script>/, '').replace(/<\/script>$/, ''), {
    document, navigator: {webdriver: false}, location: {pathname: '/parts/thetford/33368/', origin: 'https://camperpartfinder.com'}, URL, Date,
    addEventListener() {}, setTimeout() { return 1; }, clearTimeout() {},
    fetch(url, opts) { sent.push(JSON.parse(opts.body)); return Promise.resolve(); }});
  const click = (type, href, isTrusted = true) => {
    const a = {href};
    for (const fn of listeners[type] || []) fn({type, isTrusted, button: 0, target: {closest: () => a}});
    return new URL(a.href);
  };
  const before = Date.now();
  const u = click('click', 'https://camperpartfinder.com/go/amazon-us/00000000-0000-4000-8000-000000000001/?a=B002XM5G70');
  assert.equal(u.searchParams.get('ref'), 'google');
  const t = parseInt(u.searchParams.get('c'), 36);
  assert.ok(t >= before && t <= Date.now() + 1);
  assert.ok(sent.some(e => e.event === 'amazon:US:B002XM5G70'));
  const n = sent.length;
  const r = click('contextmenu', 'https://camperpartfinder.com/go/amazon-uk/00000000-0000-4000-8000-000000000001/');
  assert.equal(r.searchParams.get('ref'), 'google');
  assert.equal(sent.length, n);
  const untrusted = click('click', 'https://camperpartfinder.com/go/amazon-us/00000000-0000-4000-8000-000000000001/?a=B002XM5G70', false);
  assert.equal(untrusted.searchParams.get('c'), null);
  const ebay = click('click', 'https://camperpartfinder.com/go/ebay/00000000-0000-4000-8000-000000000001/');
  assert.equal(ebay.searchParams.get('c'), null);
});
