// CamperPartFinder eBay matcher (29 Nov 2026, ClaudeL).
//
// Deployed in the BoatPartMatch Supabase project (xsbdogruzwuoyqbwegnw) because the shared eBay developer keys and
// the eBay Partner Network campaign live there (EBAY_CLIENT_ID, EBAY_CLIENT_SECRET, EBAY_CAMPAIGN_ID). It reads and
// writes nothing in that project: everything goes through token-gated RPCs in the CamperPartFinder database
// (supabase/migrations/20261129190000_cpf_ebay_v1.sql), which also decides which listings are the exact product.
//
// Called twice an hour by cron cpf-ebay-matcher-v1 in the CamperPartFinder database with header x-cpf-ebay-token.
// A request without a valid token is refused before any eBay call is made.
// Shared allowance: the run stops when eBay reports fewer than RESERVE Browse calls left today, so the marine site
// keeps priority. No eBay user data is stored (no seller names or feedback).
// Source: github.com/hayesel-hash/camperpartfinder-worker supabase/functions/cpf-ebay-matcher/index.ts

const CPF_URL = "https://dlijhukwzlqwtmiynncg.supabase.co";
const CPF_KEY = "sb_publishable_VHIpj0BfWUCCHKVMqSfNvQ_i5F0YTou"; // public by design; the RPCs need the token too
const RESERVE = 1200;

async function cpf(fn: string, args: Record<string, unknown>) {
  const res = await fetch(`${CPF_URL}/rest/v1/rpc/${fn}`, {
    method: "POST",
    headers: {"content-type": "application/json", apikey: CPF_KEY, authorization: `Bearer ${CPF_KEY}`},
    body: JSON.stringify(args),
    signal: AbortSignal.timeout(20000),
  });
  if (!res.ok) throw new Error(`cpf_${fn}_${res.status}`);
  const text = await res.text();
  return text ? JSON.parse(text) : null;
}

let token: {value: string; expires: number} | null = null;
async function appToken(): Promise<string> {
  if (token && token.expires > Date.now() + 60_000) return token.value;
  const id = Deno.env.get("EBAY_CLIENT_ID"), secret = Deno.env.get("EBAY_CLIENT_SECRET");
  if (!id || !secret) throw new Error("missing_ebay_credentials");
  const res = await fetch("https://api.ebay.com/identity/v1/oauth2/token", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded", Authorization: "Basic " + btoa(`${id}:${secret}`)},
    body: "grant_type=client_credentials&scope=" + encodeURIComponent("https://api.ebay.com/oauth/api_scope"),
    signal: AbortSignal.timeout(15000),
  });
  const j = await res.json().catch(() => ({}));
  if (!res.ok || !j.access_token) throw new Error("ebay_oauth_failed_" + res.status);
  token = {value: j.access_token, expires: Date.now() + (j.expires_in ?? 7200) * 1000};
  return token.value;
}

// Browse calls left in eBay's current window for this app (shared with the marine site); null if eBay won't say.
async function browseRemaining(): Promise<{remaining: number; limit: number} | null> {
  try {
    const res = await fetch("https://api.ebay.com/developer/analytics/v1_beta/rate_limit/?api_context=buy&api_name=browse", {
      headers: {Authorization: "Bearer " + await appToken()}, signal: AbortSignal.timeout(15000),
    });
    if (!res.ok) return null;
    const j = await res.json();
    let best: {remaining: number; limit: number} | null = null;
    for (const api of j.rateLimits ?? []) for (const r of api.resources ?? []) {
      if (!/browse/i.test(String(r.name ?? ""))) continue;
      for (const rate of r.rates ?? []) {
        if (typeof rate.remaining !== "number") continue;
        if (!best || rate.remaining < best.remaining) best = {remaining: rate.remaining, limit: rate.limit ?? 0};
      }
    }
    return best;
  } catch { return null; }
}

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const numberRegex = (norm: string) =>
  new RegExp("(?<![A-Z0-9])" + norm.split("").map(esc).join("[\\s\\-./]?") + "(?![A-Z0-9])", "i");

type Part = {part_id: string; manufacturer: string; number: string; norm: string; query: string; market: string};

async function search(part: Part, campaign: string) {
  const country = part.market === "EBAY_GB" ? "GB" : "US";
  const url = "https://api.ebay.com/buy/browse/v1/item_summary/search?limit=50&q=" + encodeURIComponent(part.query) +
    "&filter=" + encodeURIComponent(`buyingOptions:{FIXED_PRICE},itemLocationCountry:${country}`);
  const res = await fetch(url, {
    headers: {Authorization: "Bearer " + await appToken(), "X-EBAY-C-MARKETPLACE-ID": part.market,
      "X-EBAY-C-ENDUSERCTX": `affiliateCampaignId=${campaign},affiliateReferenceId=cpf${part.part_id.replace(/-/g, "").slice(0, 20)}`},
    signal: AbortSignal.timeout(20000),
  });
  if (res.status === 429) throw new Error("rate_limited");
  const j = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`browse_${res.status}`);
  const items: any[] = j.itemSummaries ?? [];
  const numRe = numberRegex(part.norm);
  const offers = [];
  for (const it of items) {
    const title: string = it.title ?? "";
    if (!numRe.test(title)) continue;
    if (/for parts|not working/i.test(it.condition ?? "")) continue;
    offers.push({item_id: it.itemId, title, price: it.price?.value ?? "", currency: it.price?.currency ?? null,
      condition: it.condition ?? null, image_url: it.image?.imageUrl ?? null,
      item_url: it.itemWebUrl ?? null, affiliate_url: it.itemAffiliateWebUrl ?? null});
  }
  return {results: items.length, offers};
}

async function itemDetail(marketplace: string, itemId: string) {
  const res = await fetch("https://api.ebay.com/buy/browse/v1/item/" + encodeURIComponent(itemId) + "?fieldgroups=PRODUCT", {
    headers: {Authorization: "Bearer " + await appToken(), "X-EBAY-C-MARKETPLACE-ID": marketplace},
    signal: AbortSignal.timeout(20000),
  });
  if (res.status === 429) throw new Error("rate_limited");
  const j = await res.json().catch(() => ({}));
  if (!res.ok) return {error: `item_${res.status}`};
  const aspects = (j.localizedAspects ?? []).filter((a: any) => a?.name && a?.value).slice(0, 40)
    .map((a: any) => ({name: String(a.name).slice(0, 80), value: String(a.value).slice(0, 200)}));
  return {brand: j.brand ?? j.product?.brand ?? null, mpn: j.mpn ?? j.product?.mpns?.[0] ?? null,
    gtin: j.gtin ?? j.product?.gtins?.[0] ?? null, aspects};
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return Response.json({error: "POST required"}, {status: 405});
  const t = req.headers.get("x-cpf-ebay-token") ?? "";
  if (!/^[a-f0-9]{64}$/.test(t)) return Response.json({error: "unauthorized"}, {status: 401});
  const body = await req.json().catch(() => ({}));
  const summary: Record<string, unknown> = {parts: 0, search_calls: 0, candidates: 0, detail_calls: 0, errors: 0,
    statuses: {} as Record<string, number>, stopped: null as string | null};
  const tally = (s: Record<string, number> | undefined) => {
    for (const [k, v] of Object.entries(s ?? {})) (summary.statuses as Record<string, number>)[k] = ((summary.statuses as Record<string, number>)[k] ?? 0) + v;
  };

  // The token is checked by the database before eBay is touched.
  let batch: any;
  try { batch = await cpf("cpf_ebay_batch_v1", {p_token: t, p_limit: Math.min(Math.max(Number(body.limit ?? 6), 0), 20)}); }
  catch (e) { return Response.json({error: String(e instanceof Error ? e.message : e)}, {status: 503}); }
  if (!batch || batch.error) return Response.json({error: batch?.error ?? "batch_failed"}, {status: batch?.error === "forbidden" ? 401 : 503});

  const campaign = Deno.env.get("EBAY_CAMPAIGN_ID") ?? "";
  try { if (!/^\d{6,12}$/.test(campaign)) throw new Error("missing_ebay_campaign_id"); await appToken(); }
  catch (e) { summary.stopped = String(e instanceof Error ? e.message : e); await cpf("cpf_ebay_run_done_v1", {p_token: t, p_summary: summary}).catch(() => {}); return Response.json(summary, {status: 503}); }

  const quota = await browseRemaining();
  summary.browse_remaining = quota?.remaining ?? null;
  summary.browse_limit = quota?.limit ?? null;
  if (quota && quota.remaining < RESERVE) summary.stopped = "shared_allowance_reserve";

  for (const part of (batch.parts ?? []) as Part[]) {
    if (summary.stopped) break;
    summary.parts = (summary.parts as number) + 1;
    try {
      summary.search_calls = (summary.search_calls as number) + 1;
      const r = await search(part, campaign);
      summary.candidates = (summary.candidates as number) + r.offers.length;
      const saved = await cpf("cpf_ebay_save_v1", {p_token: t, p_part_id: part.part_id, p_marketplace: part.market,
        p_results: r.results, p_offers: r.offers, p_error: null});
      tally(saved?.statuses);
    } catch (e) {
      const msg = String(e instanceof Error ? e.message : e).slice(0, 250);
      summary.errors = (summary.errors as number) + 1;
      if (msg === "rate_limited" || msg.startsWith("ebay_oauth")) { summary.stopped = msg; break; }
      await cpf("cpf_ebay_save_v1", {p_token: t, p_part_id: part.part_id, p_marketplace: part.market,
        p_results: null, p_offers: null, p_error: msg}).catch(() => {});
    }
  }

  const detailCap = Math.min(Math.max(Number(body.details ?? batch.details ?? 12), 0), 40);
  if (!summary.stopped && detailCap) {
    const queue = await cpf("cpf_ebay_detail_queue_v1", {p_token: t, p_limit: detailCap}).catch(() => null);
    for (const q of (queue?.items ?? []) as {marketplace: string; item_id: string}[]) {
      try {
        summary.detail_calls = (summary.detail_calls as number) + 1;
        const d: any = await itemDetail(q.marketplace, q.item_id);
        const saved = await cpf("cpf_ebay_detail_save_v1", {p_token: t, p_marketplace: q.marketplace, p_item_id: q.item_id,
          p_brand: d.brand ?? null, p_mpn: d.mpn ?? null, p_gtin: d.gtin ?? null, p_aspects: d.aspects ?? null, p_error: d.error ?? null});
        tally(saved?.statuses);
      } catch (e) {
        const msg = String(e instanceof Error ? e.message : e);
        summary.errors = (summary.errors as number) + 1;
        if (msg === "rate_limited") { summary.stopped = msg; break; }
      }
    }
  }
  summary.have_before_run = batch.have ?? null;
  summary.target = batch.target ?? null;
  await cpf("cpf_ebay_run_done_v1", {p_token: t, p_summary: summary}).catch(() => {});
  return Response.json(summary);
});
