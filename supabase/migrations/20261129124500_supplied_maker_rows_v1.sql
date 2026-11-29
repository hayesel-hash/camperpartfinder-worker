-- Supplied-documents lane: rows of a SECOND maker printed in an already-registered supplied document.
--
-- Why: rv_private.supplied_documents_v1 is keyed by the document SHA-256 with one publisher, so a multi-maker
-- distributor split (Frankana Freiko, Movera, Berger, ...) could load only one maker's numbers. Larry's 27 Nov decision
-- ("distributor catalogues count as a source: a maker's number printed under that maker's name is that maker's part")
-- covers every maker in such a catalogue; this adds per-maker rows without touching the v1 tables or functions.
--
-- Rules kept from v1: the document must already be registered and reviewed (its two extraction passes agreed); rows come
-- from the same reader run and gates; evidence keeps the document SHA-256 and PDF page; one source row per maker
-- (publisher = that maker, metadata kind distributor_catalogue); the maker must differ from the document's publisher
-- (same maker -> the v1 lane). Additive only: v1 never reads this table.

create table if not exists rv_private.supplied_document_maker_rows_v1 (
  document_sha256 text not null references rv_private.supplied_documents_v1(sha256),
  publisher text not null references rv_private.manufacturers(name),
  source_id text not null references rv_private.sources(id),
  page integer not null check (page > 0),
  n integer not null check (n > 0),
  number text not null check (number ~ '^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$'),
  description text not null check (length(btrim(description)) > 1),
  section text not null default '',
  status text not null default 'staged' check (status in ('staged', 'published', 'held')),
  part_id uuid references rv_private.parts(id),
  drop_name text not null,
  created_at timestamptz not null default now(),
  primary key (document_sha256, publisher, page, n)
);

comment on table rv_private.supplied_document_maker_rows_v1 is
  'Supplied-documents lane, second (third, ...) maker rows of a registered multi-maker supplied document. '
  'Loaded by load_supplied_maker_drop_v1, published by publish_supplied_maker_rows_v1. Migration 20261129124500.';

-- Drop format (encrypted like v1 drops, base64(IV || AES-256-CBC(json)), key in supplied_drop_keys_v1):
--   {"doc": <sha256>, "publisher": <manufacturer name>, "source_id": <sources.id>, "review_state": "reviewed",
--    "sections": {"0": ""}, "rows": "page|n|number|description|section\n..."}
create or replace function rv_private.load_supplied_maker_drop_v1(p_name text, p_request_id bigint, p_key_id text)
returns jsonb
language plpgsql
set search_path to 'pg_catalog'
as $function$
declare resp record; raw bytea; plain jsonb; k text; d record; doc text; pub text; src text; n integer;
begin
  select r.status_code, r.content into resp from net._http_response r where r.id = p_request_id;
  if not found then return jsonb_build_object('error', 'no response yet for request '||p_request_id); end if;
  if resp.status_code is distinct from 200 then return jsonb_build_object('error', 'http '||resp.status_code); end if;
  select key_hex into k from rv_private.supplied_drop_keys_v1 where id = p_key_id;
  if k is null then return jsonb_build_object('error', 'unknown key '||p_key_id); end if;
  raw := decode(resp.content, 'base64');
  plain := convert_from(extensions.decrypt_iv(substring(raw from 17), decode(k, 'hex'), substring(raw from 1 for 16),
                                              'aes-cbc/pad:pkcs'), 'UTF8')::jsonb;
  doc := plain->>'doc'; pub := plain->>'publisher'; src := plain->>'source_id';
  if left(p_name, 16) <> left(doc, 16) then raise exception 'drop name does not match document hash'; end if;
  select * into d from rv_private.supplied_documents_v1 where sha256 = doc;
  if not found then return jsonb_build_object('error', 'document not registered', 'doc', doc); end if;
  if d.review_state <> 'reviewed' or plain->>'review_state' is distinct from 'reviewed' then
    return jsonb_build_object('error', 'document or drop not reviewed', 'doc', doc);
  end if;
  if pub = d.publisher then return jsonb_build_object('error', 'same maker as the document publisher: use the v1 lane'); end if;
  if not exists (select 1 from rv_private.manufacturers where name = pub) then
    return jsonb_build_object('error', 'unknown manufacturer '||coalesce(pub, 'null'));
  end if;
  if not exists (select 1 from rv_private.sources where id = src and publisher = pub) then
    return jsonb_build_object('error', 'source missing or its publisher is not '||coalesce(pub, 'null'));
  end if;
  insert into rv_private.supplied_document_maker_rows_v1(document_sha256, publisher, source_id, page, n, number,
                                                         description, section, status, drop_name)
  select doc, pub, src, split_part(l, '|', 1)::int, split_part(l, '|', 2)::int, split_part(l, '|', 3),
         split_part(l, '|', 4), coalesce(plain->'sections'->>split_part(l, '|', 5), ''),
         case when split_part(l, '|', 4) ~* 'not for order' then 'held' else 'staged' end, p_name
    from regexp_split_to_table(plain->>'rows', E'\n') l
   where l ~ '^\d+\|\d+\|[A-Z0-9]'
  on conflict do nothing;
  get diagnostics n = row_count;
  return jsonb_build_object('doc', doc, 'publisher', pub, 'source_id', src, 'rows_loaded', n);
end;
$function$;

create or replace function rv_private.publish_supplied_maker_rows_v1(p_doc text, p_publisher text)
returns jsonb
language plpgsql
set search_path to 'pg_catalog'
as $function$
declare d record; r record; mid uuid; pid uuid; ev uuid; made integer := 0; linked integer := 0;
begin
  select * into d from rv_private.supplied_documents_v1 where sha256 = p_doc and review_state = 'reviewed';
  if not found then return '{"error":"document not reviewed"}'::jsonb; end if;
  select id into mid from rv_private.manufacturers where name = p_publisher;
  if mid is null then return '{"error":"unknown manufacturer"}'::jsonb; end if;
  for r in
    select distinct on (number) * from rv_private.supplied_document_maker_rows_v1
     where document_sha256 = p_doc and publisher = p_publisher and status = 'staged'
     order by number, page, n
  loop
    ev := null;
    insert into rv_private.evidence(source_id, source_record_key, document_version, url, pdf_page, printed_page,
                                    position, quote, sha256, hash_kind, observed_at)
    select r.source_id, 'p'||r.page||'n'||r.n, p_doc, s.url, r.page, r.page::text,
           'item '||r.n||' on page '||r.page, left(r.number||' | '||r.description, 300), p_doc, 'sha256-pdf', d.created_at
      from rv_private.sources s where s.id = r.source_id
    on conflict (source_id, source_record_key, document_version) do nothing
    returning id into ev;
    if ev is null then
      select id into ev from rv_private.evidence
       where source_id = r.source_id and source_record_key = 'p'||r.page||'n'||r.n and document_version = p_doc;
    end if;
    pid := null;
    select id into pid from rv_private.parts where manufacturer_id = mid and exact_number = r.number and variant = '';
    if pid is null then
      insert into rv_private.parts(manufacturer_id, exact_number, variant, name, category, state)
      values (mid, r.number, '', left(btrim(r.description), 200),
        case
          when lower(r.section||' '||r.description) ~ 'refrigerat|fridge|freezer|kühlschrank' then 'refrigeration'
          when lower(r.description) ~ 'toilet|waste|black tank|grey tank|gray tank|macerator' then 'sanitation'
          when lower(r.description) ~ 'furnace|water heater|heater|aquahot|thermostat|heat duct|register' then 'heating'
          when lower(r.section||' '||r.description) ~ 'plumbing|water|pump|faucet|shower|valve|drain|pex|fitting' then 'water'
          when lower(r.section||' '||r.description) ~ 'chassis|axle|suspension|brake|hub|tire|wheel|hitch|coupler|jack|bearing|spring|aks|reibbelag|rangier|mover' then 'running_gear'
          when lower(r.description) ~ 'window|door|hatch|latch|lock|screen|stay|fenster|dachhaube|haube' then 'windows_doors'
          when lower(r.section) ~ 'exterior shell|interior shell|furniture' or lower(r.description) ~ 'trim|molding|moulding|extrusion|panel|wrap|skin|sheet|decal|nameplate' then 'body_trim'
          else 'external_equipment' end,
        'published')
      returning id into pid;
      made := made + 1;
      insert into rv_private.audit_events(action, part_id, reason)
      values ('automated_supplied_identity_publish', pid,
              p_publisher||' number printed in '||d.title||' (supplied document, second maker); evidence '||ev::text);
    else
      linked := linked + 1;
    end if;
    insert into rv_private.identity_evidence(part_id, evidence_id, reviewer)
    values (pid, ev, 'supplied-document-maker-rows-v1') on conflict do nothing;
    update rv_private.supplied_document_maker_rows_v1 set status = 'published', part_id = pid
     where document_sha256 = p_doc and publisher = p_publisher and number = r.number;
  end loop;
  return jsonb_build_object('publisher', p_publisher, 'new_parts', made, 'existing_parts_evidenced', linked);
end;
$function$;
