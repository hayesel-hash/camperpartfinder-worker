-- Word search for CamperPartMatch (owner request 7 Dec 2026: "not everyone will have the exact part number").
-- cpf_search_v1 keeps its exact part-number lookup and prefix suggestions. When no part has the exact number, it now
-- also matches the words typed against each part's maker, name and category (Postgres full-text, prefix matching,
-- all words must match), and returns up to 12 'matches', parts with a public page first. Logged as result 'word_match'.
-- Additive: one immutable helper, one tsquery builder, one GIN expression index, and a replaced cpf_search_v1.
-- Rollback: restore the previous cpf_search_v1 (git history of this repo's database/ or the 7 Dec DB snapshot) and
-- drop index rv_private.site_parts_v1_words_idx and the two helpers.

CREATE OR REPLACE FUNCTION rv_private.cpf_search_doc_v1(p_manufacturer text, p_number text, p_name text, p_category text)
 RETURNS tsvector LANGUAGE sql IMMUTABLE PARALLEL SAFE SET search_path TO ''
AS $$ select to_tsvector('simple'::regconfig, coalesce(p_manufacturer,'') || ' ' || coalesce(p_number,'') || ' '
        || coalesce(p_name,'') || ' ' || replace(coalesce(p_category,''), '_', ' ')) $$;

-- Words of 2+ letters/digits (max 6), each as a prefix, all required. Only alphanumerics reach to_tsquery.
CREATE OR REPLACE FUNCTION rv_private.cpf_words_query_v1(p_query text)
 RETURNS tsquery LANGUAGE sql IMMUTABLE PARALLEL SAFE SET search_path TO ''
AS $$
  select case when count(*) = 0 then null else to_tsquery('simple'::regconfig, string_agg(w || ':*', ' & ')) end
  from (select w from regexp_split_to_table(lower(coalesce(p_query,'')), '[^[:alnum:]]+') w
        where length(w) >= 2 limit 6) x
$$;

CREATE INDEX IF NOT EXISTS site_parts_v1_words_idx ON rv_private.site_parts_v1
  USING gin (rv_private.cpf_search_doc_v1(manufacturer, number, name, category));

CREATE OR REPLACE FUNCTION public.cpf_search_v1(p_token text, p_client_ip text, p_search_bot boolean, p_query text, p_manufacturer text, p_agent text, p_origin text, p_channel text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_norm text; v_parts jsonb; v_suggest jsonb; v_matches jsonb; v_tsq tsquery; v_result text; v_brand text; v_cat text; v_n int;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  v_norm := left(rv_private.cpf_norm_v1(p_query), 40);
  if length(v_norm) < 2 then return jsonb_build_object('error', 'query_too_short', 'query', left(p_query, 70)); end if;
  if not rv_private.cpf_rate_ok_v1(p_client_ip, p_search_bot, 'search') then return jsonb_build_object('error', 'rate_limited'); end if;

  select jsonb_agg(rv_private.cpf_part_json_v1(sp.part_id) order by sp.has_page desc, sp.manufacturer), count(*),
         min(sp.manufacturer), min(sp.category)
    into v_parts, v_n, v_brand, v_cat
  from (select * from rv_private.site_parts_v1
        where norm = v_norm and (coalesce(p_manufacturer, '') = '' or brand_slug = rv_private.cpf_slug_v1(p_manufacturer))
        limit 25) sp;

  if v_n = 0 then
    select jsonb_agg(jsonb_build_object('manufacturer', s.manufacturer, 'number', s.number, 'name', s.name,
             'page_url', case when s.has_page then '/parts/' || s.brand_slug || '/' || s.number_slug || '/' end)
             order by s.has_page desc, length(s.norm), s.norm)
      into v_suggest
    from (select * from rv_private.site_parts_v1 where length(v_norm) >= 4 and norm like v_norm || '%' and norm <> v_norm
          order by has_page desc, length(norm), norm limit 10) s;
    -- Word search: only when the query contains a letter (pure numbers are handled by the exact/prefix lookups).
    if left(coalesce(p_query, ''), 70) ~ '[[:alpha:]]' then
      v_tsq := rv_private.cpf_words_query_v1(left(p_query, 70));
      if v_tsq is not null then
        select jsonb_agg(jsonb_build_object('manufacturer', m.manufacturer, 'number', m.number, 'name', m.name,
                 'page_url', case when m.has_page then '/parts/' || m.brand_slug || '/' || m.number_slug || '/' end)
                 order by m.has_page desc, m.rank desc, m.manufacturer, m.number)
          into v_matches
        from (select sp.*, ts_rank(rv_private.cpf_search_doc_v1(sp.manufacturer, sp.number, sp.name, sp.category), v_tsq) rank
              from rv_private.site_parts_v1 sp
              where rv_private.cpf_search_doc_v1(sp.manufacturer, sp.number, sp.name, sp.category) @@ v_tsq
                and (coalesce(p_manufacturer, '') = '' or sp.brand_slug = rv_private.cpf_slug_v1(p_manufacturer))
              order by sp.has_page desc, rank desc limit 12) m;
      end if;
    end if;
    v_result := case when v_matches is not null then 'word_match' else 'not_found' end;
  elsif exists (select 1 from jsonb_array_elements(v_parts) x(p), jsonb_array_elements(x.p->'alternatives') a(alt)
                where a.alt->>'trust' = 'verified') then
    v_result := 'verified_alternatives';
  else
    v_result := 'identity_only';
  end if;

  insert into rv_private.site_searches_daily_v1 (day, q_norm, result, manufacturer, category, agent, origin, channel, n)
  values (current_date, v_norm, v_result, case when v_n > 1 and v_brand is not null then 'multiple' else coalesce(v_brand, 'none') end,
          coalesce(v_cat, 'none'), rv_private.cpf_label_v1(p_agent), rv_private.cpf_label_v1(p_origin, 12),
          rv_private.cpf_label_v1(p_channel, 12), 1)
  on conflict (day, q_norm, result, manufacturer, category, agent, origin, channel)
  do update set n = rv_private.site_searches_daily_v1.n + 1;

  return jsonb_build_object('query', left(p_query, 70), 'normalized', v_norm, 'result', v_result,
    'parts', coalesce(v_parts, '[]'::jsonb), 'suggestions', coalesce(v_suggest, '[]'::jsonb),
    'matches', coalesce(v_matches, '[]'::jsonb));
end $function$;

-- 7 Dec 2026 evening: migration cpf_search_match_total adds "match_total" (count of all word matches, same filter as matches)
-- to public.cpf_search_v1 output.
