// Deploy in the project that already holds SCRAPINGDOG_API_KEY.
const digest = "__BROKER_AUTH_SHA256__";
const origin = "https://api.scrapingdog.com";
const asinPattern = /^[A-Z0-9]{10}$/;
const text = (value: unknown): string =>
  typeof value === "string" ? value.trim().slice(0, 600) : "";

async function provider(path: string, params: Record<string, string>, timeout: number) {
  const key = Deno.env.get("SCRAPINGDOG_API_KEY");
  if (!key) return { status: 503, reason: "missing_provider_secret" };
  try {
    const url = origin + path + "?" + new URLSearchParams({ ...params, api_key: key });
    const response = await fetch(url, { signal: AbortSignal.timeout(timeout), redirect: "error" });
    if (!response.ok) {
      const body = (await response.text()).slice(0, 2048);
      const status = response.status;
      const reason =
        status === 401 ? "provider_auth" :
        status === 403 ? "provider_quota" :
        status === 404 ? "product_not_found" :
        status === 410 ? "upstream_retrieval" :
        status === 429 ? "rate_limited" :
        /captcha|blocked|robot/i.test(body) ? "upstream_block" :
        /invalid|required parameter|malformed/i.test(body) ? "invalid_parameters" :
        status === 400 && /something went wrong|could not (retrieve|fetch|scrape)|upstream/i.test(body)
          ? "provider_retrieval_400" :
        status >= 500 ? "provider_failure" : "unclassified_http_error";
      const retryAfter = response.headers.get("retry-after") ?? "";
      const seconds = /^\d+$/.test(retryAfter)
        ? Number(retryAfter)
        : Math.ceil((Date.parse(retryAfter) - Date.now()) / 1000);
      return { status, reason, retry_after: Math.max(0, seconds || 0) };
    }
    try {
      return { status: response.status, data: await response.json() };
    } catch {
      return { status: response.status, reason: "invalid_json" };
    }
  } catch (error) {
    return { status: 0, reason: error instanceof DOMException &&
      ["TimeoutError", "AbortError"].includes(error.name) ? "timeout" : "transport" };
  }
}

async function account() {
  const response = await provider("/account", {}, 3000);
  const data = response.data;
  if (!data) return { status: response.status, reason: response.reason ?? "account_unavailable" };
  const integer = (value: unknown): number =>
    typeof value === "number" ? value :
      typeof value === "string" && /^\d+$/.test(value) ? Number(value) : NaN;
  const used = integer(data.requestUsed ?? data.request_used);
  const limit = integer(data.requestLimit ?? data.request_limit);
  const active = integer(data.threadCount ?? data.concurrentRequests ?? data.thread_count);
  const concurrency = integer(data.concurrency_limit ?? data.concurrencyLimit);
  if (![used, limit, active, concurrency].every(Number.isSafeInteger) ||
      used < 0 || limit < used || active < 0 || concurrency < 2) {
    return { status: 503, reason: "account_limits_unconfirmed",
      used: Number.isSafeInteger(used) ? used : null,
      limit: Number.isSafeInteger(limit) ? limit : null,
      active: Number.isSafeInteger(active) ? active : null,
      concurrency: Number.isSafeInteger(concurrency) ? concurrency : null,
      provider_status: response.status };
  }
  return { status: 200, used, limit, active, concurrency, remaining: limit - used };
}

Deno.serve(async (request: Request) => {
  const token = request.headers.get("x-cpf-amazon-runner") ?? "";
  if (request.method !== "POST" || !/^[a-f0-9]{64}$/.test(token)) {
    return new Response(null, { status: 401 });
  }
  const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(token)));
  if (Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("") !== digest) {
    return new Response(null, { status: 401 });
  }
  const job = await request.json().catch(() => null);
  if (job?.kind === "account") return Response.json(await account());
  const isSearch = job?.kind === "search" && typeof job.query === "string" &&
    job.query.trim().length >= 5 && job.query.length <= 180;
  const isProduct = job?.kind === "verify" && typeof job.asin === "string" &&
    asinPattern.test(job.asin);
  if ((!isSearch && !isProduct) || !Number.isSafeInteger(job.reserve_floor) ||
      job.reserve_floor < 40000) {
    return Response.json({ status: 400, reason: "invalid_job", skipped: true });
  }
  let before = await account();
  if (before.active === -1) {
    await new Promise(resolve => setTimeout(resolve, 400));
    before = await account();
  }
  if (before.status !== 200 || before.remaining <= job.reserve_floor ||
      before.active >= before.concurrency - 2) {
    return Response.json({ status: before.status, account: before, skipped: true,
      reason: before.reason ?? (before.remaining <= job.reserve_floor ? "account_reserve" : "account_concurrency") });
  }
  const params = isSearch ? { domain: "com", page: "1", query: job.query } :
    { domain: "com", country: "us", asin: job.asin,
      ...(job.retry === true ? {} : {postal_code: "10001"}) };
  const response = await provider(isSearch ? "/amazon/search" : "/amazon/product",
    params as Record<string, string>, 65000);
  const after = await account();
  const metadata = { status: response.status, reason: response.reason,
    retry_after: response.retry_after, account: after, account_before: before,
    diagnostic_arm: isSearch ? null : job.retry === true ? "no_postal_code" : "10001" };
  if (!response.data) return Response.json(metadata);
  const raw = response.data;
  if (isSearch) {
    const rows = raw.results ?? raw[0]?.results ?? (Array.isArray(raw) ? raw : null);
    if (!Array.isArray(rows)) return Response.json({ ...metadata, reason: "unexpected_search_shape" });
    return Response.json({ ...metadata, results: rows.slice(0, 100).flatMap(row =>
      asinPattern.test(text(row?.asin)) ? [{ asin: row.asin, title: text(row.title),
        price: text(row.price_string ?? row.price), brand: text(row.brand) }] : []) });
  }
  const product = Array.isArray(raw) ? raw[0] : raw;
  if (!product || typeof product !== "object") {
    return Response.json({ ...metadata, reason: "unexpected_product_shape" });
  }
  const info = product.product_information ?? {};
  const fields = new Map(Object.entries(info).map(([key, value]) => [key.toLowerCase(), text(value)]));
  return Response.json({ ...metadata, product: {
    title: text(product.title),
    asins: [text(product.asin), fields.get("asin") ?? ""].filter(Boolean),
    brand: [text(product.brand).replace(/\s+store$/i, ""), fields.get("brand name") ?? "",
      fields.get("brand") ?? ""].filter(Boolean),
    manufacturer: fields.get("manufacturer") || text(product.manufacturer),
    numbers: [fields.get("manufacturer part number") ?? "", fields.get("item model number") ?? "",
      fields.get("model number") ?? "", text(product.manufacturer_part_number),
      text(product.model_number)].filter(Boolean),
    stock: text(product.availability_status),
    price: text(product.price),
  } });
});
