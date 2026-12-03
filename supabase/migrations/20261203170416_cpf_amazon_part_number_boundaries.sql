create or replace function rv_private.cpf_amazon_number_in(title text, part_number text) returns boolean
language sql immutable strict set search_path='' as $$
  select lower(title) ~ (
    '(^|[^a-z0-9])' || case when part_number ~ '[0-9]' then '(?<![a-z0-9][./_-])' else '' end ||
    '(' || rv_private.cpf_amazon_norm(part_number) || '|' ||
    regexp_replace(trim(both ' ' from regexp_replace(lower(part_number),'[^a-z0-9]+',' ','g')),
      ' +','[ ./_-]*','g') || ')' ||
    case when part_number ~ '[0-9]' then '(?![./_-][a-z0-9])' else '' end || '([^a-z0-9]|$)')
$$;;