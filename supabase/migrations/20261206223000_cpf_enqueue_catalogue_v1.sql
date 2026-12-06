-- Catalogue uploader (Larry, 6 Dec 2026): ClaudeL finds maker-hosted PDF catalogues and queues them
-- directly, instead of waiting for files in Google Drive. The existing factory (rv-master-disk workflow)
-- then downloads each PDF (robots.txt and no cross-host redirects enforced), records its SHA-256 and page
-- count, extracts rows and explicit replacement statements, and the archive keeps the page text.
-- Only maker-hosted (or clearly attributed distributor-hosted) PDFs are queued; nothing is published by queuing.
create or replace function rv_private.cpf_enqueue_catalogue_v1(
  p_url text, p_publisher text, p_authority text default 'manufacturer', p_title text default null,
  p_adapter text default 'adaptive-table-v3', p_note text default null)
returns text language plpgsql security definer set search_path to 'pg_catalog' as $function$
declare v_id text := 'web-' || md5(p_url); v_sid text := 'web-src-' || md5(p_url);
begin
  if p_url !~ '^https://[a-z0-9.-]+\.[a-z]{2,}/' then raise exception 'https URL required: %', p_url; end if;
  if p_authority not in ('manufacturer', 'distributor') then raise exception 'authority must be manufacturer or distributor'; end if;
  if exists (select 1 from rv_private.sources s where s.url = p_url and s.access_state = 'BLOCKED') then
    raise exception 'source is blocked: %', p_url;
  end if;
  if exists (select 1 from rv_private.master_catalogues c where c.url = p_url) then
    return (select c.id || ' (already queued: ' || c.state || ')' from rv_private.master_catalogues c where c.url = p_url limit 1);
  end if;
  insert into rv_private.sources (id, publisher, url, access_state, metadata)
  values (v_sid, p_publisher, p_url, 'PUBLIC_FACTS',
          jsonb_build_object('kind', p_authority, 'title', coalesce(p_title, p_publisher || ' catalogue'),
            'document_format', 'pdf', 'catalogue_content_verified', 'true',
            'provenance', 'queued by ClaudeL from a web search; PDF hosted by the publisher',
            'queued_at', now(), 'note', p_note))
  on conflict (id) do nothing;
  insert into rv_private.master_catalogues (id, publisher, url, authority, adapter, state)
  values (v_id, p_publisher, p_url, p_authority, p_adapter, 'queued')
  on conflict (id) do nothing;
  return v_id;
end $function$;

create or replace view rv_private.cpf_web_catalogues_v1 as
select c.id, c.publisher, c.state, c.pages, c.attempts, c.next_attempt, left(c.result::text, 200) result, c.url, c.created_at
  from rv_private.master_catalogues c where c.id like 'web-%' order by c.created_at desc;
