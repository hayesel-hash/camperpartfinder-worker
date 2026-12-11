
import {test} from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import handler from '../api/go.mjs';
import {AMAZON_MARKET_SCRIPT} from '../api/_lib/render.mjs';
import {sellerVia} from '../api/lookup.mjs';

test('UK click-out uses only the verified database part and tags only an activated browser navigation', async () => {
  const oldToken = process.env.CPF_PAGES_TOKEN, oldFetch = globalThis.fetch;
  process.env.CPF_PAGES_TOKEN = 'test-token-with-at-least-thirty-two-characters';
  const part = '00000000-0000-4000-8000-000000000042';
  let dbUrl = 'https://www.amazon.co.uk/dp/B00KARSP8C';
  let requestArgs;
  globalThis.fetch = async (url, options) => {
    assert.match(url, /\/cpf_go_v1$/);
    requestArgs = JSON.parse(options.body);
    return new Response(JSON.stringify({url:dbUrl}));
  };
  const run = async (headers,c) => {
    const out = {headers:{},statusCode:0};
    const res = {setHeader(k,v){out.headers[k]=v;},status(n){out.statusCode=n;return this;},end(){return this;},send(){return this;}};
    await handler({method:'GET',query:{s:'amazon-uk',p:part,c},headers},res);
    return out;
  };
  try {
    const headers = {'user-agent':'Mozilla/5.0 Chrome/130.0.0.0 Safari/537.36','sec-fetch-mode':'navigate','sec-fetch-user':'?1'};
    const human = await run(headers, Date.now().toString(36));
    assert.equal(requestArgs.p_part_id, part);
    assert.equal(requestArgs.p_store, 'amazon-uk');
    assert.equal(human.statusCode,302);
    assert.equal(human.headers.Location,dbUrl+'?tag=camperpartmatch-21');
    assert.equal(human.headers['Cache-Control'],'private, no-store');
    assert.equal((await run(headers)).headers.Location,dbUrl);
    const bot = await run({'user-agent':'Googlebot'}, Date.now().toString(36));
    assert.equal(bot.headers.Location,dbUrl);
    dbUrl='https://www.amazon.com/dp/B00KARSP8C';
    assert.equal((await run(headers)).statusCode,404);
  } finally {
    globalThis.fetch=oldFetch;
    if(oldToken===undefined) delete process.env.CPF_PAGES_TOKEN;
    else process.env.CPF_PAGES_TOKEN=oldToken;
  }
});

test('UK visitors do not get a US fallback and the exact UK offer remains visible', () => {
  const run=(zone,urls)=>{
    const removed=[];
    const ctx={Intl:{DateTimeFormat:()=>({resolvedOptions:()=>({timeZone:zone})})},
      document:{querySelectorAll:()=>urls.map(h=>({getAttribute:()=>h,remove:()=>removed.push(h)}))}};
    vm.runInNewContext(AMAZON_MARKET_SCRIPT.replace(/^<script>|<\/script>$/g,''),ctx);
    return removed;
  };
  const uk='/go/amazon-uk/part/', us='/go/amazon-us/part/?a=B00KARSP8C';
  assert.deepEqual(run('Europe/London',[uk,us]),[us]);
  assert.deepEqual(run('Europe/London',[us]),[us]);
  assert.deepEqual(run('Europe/London',[uk]),[]);
  assert.deepEqual(run('America/New_York',[uk,us]),[]);
});

test('JSON offers use the exact UK route only for verified UK rows', () => {
  const uk={store:'amazon-uk',host:'www.amazon.co.uk',market:'GB',checked_at:'2026-12-11',asin:'B00KARSP8C'};
  assert.match(sellerVia(uk,'part'),/\/go\/amazon-uk\/part\/$/);
  assert.equal(sellerVia({...uk,market:'US'},'part'),null);
});
