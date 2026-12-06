-- Pages for parts whose only alternatives are retailer/distributor-stated (Larry, 29 Nov 2026:
-- "Yes, give them pages"). The page already labels them "Seller-stated · not verified by either manufacturer".
alter table rv_private.site_policy_v1 add column if not exists pages_for_seller_stated_only boolean not null default true;

do $do$
declare def text; old_cond text; new_cond text;
begin
  def := pg_get_functiondef('rv_private.cpf_refresh_site_v1'::regproc);
  old_cond := 'where agg.citable_verified >= pol.min_verified_alternatives';
  new_cond := 'where (agg.citable_verified >= pol.min_verified_alternatives or (pol.pages_for_seller_stated_only and agg.citable_seller >= 1))';
  if position(old_cond in def) = 0 then raise exception 'refresh function changed: condition not found'; end if;
  def := replace(def, old_cond, new_cond);
  def := replace(def, 'count(*) filter (where l.trust = ''verified'' and l.citable) citable_verified,',
                      'count(*) filter (where l.trust = ''verified'' and l.citable) citable_verified,
           count(*) filter (where l.trust <> ''verified'' and l.citable) citable_seller,');
  -- a seller-only part shows its own alternatives, so the own-replacement rule counts seller links too
  def := replace(def, 'or agg.own_replacements >= 1)', 'or agg.own_replacements >= 1 or (pol.pages_for_seller_stated_only and agg.citable_verified = 0))');
  execute def;
end $do$;
