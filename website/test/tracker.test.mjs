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
