-- Post-load guard for supplied drops (9 Dec 2026, :49 intake run).
--
-- Why: two agreeing reader passes prove the text was READ correctly, not that the SHEET is right. AL-KO ETI sister sheets
-- print misprints that both passes copy faithfully (a number column shifted one row, 7x48 / 12x48 sleeves swapped,
-- DIN 980 / 985 / 6925 nuts on the same number, one-digit look-alikes of existing parts with the same name).
--
-- How: build the drops with "review_state": "unreviewed" so ingest_supplied_drops_v1() loads the rows (status 'staged')
-- but does not publish; run the check below against rv_private.parts; set status = 'held' on rows that contradict;
-- then set review_state = 'reviewed' and call rv_private.publish_supplied_document_v1(sha) per document (it only
-- publishes rows still 'staged'). Finally copy the publish result into supplied_drops_v1.result.
--
-- Parameters: :key_id (drop key of this run), :publisher (manufacturers.name).
with docs as (
  select d.sha256 from rv_private.supplied_documents_v1 d
  join rv_private.supplied_drops_v1 s on left(d.sha256, 16) = s.name
  where s.key_id = :'key_id' and d.review_state = 'unreviewed'),
m as (select id from rv_private.manufacturers where name = :'publisher'),
r as (
  select r.document_sha256, r.n, r.number, r.description as name, p.name as db
  from rv_private.supplied_document_rows_v1 r join docs on docs.sha256 = r.document_sha256
  left join rv_private.parts p on p.exact_number = r.number and p.manufacturer_id = (select id from m) and p.variant = ''
  where r.status = 'staged'),
t as (
  select r.*,
    -- DIN norm, metric thread / length and NxN dimensions printed vs stored
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(name, ' ', '')), 'DIN(\d+)', 'g') x) dp,
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(coalesce(db, ''), ' ', '')), 'DIN(\d+)', 'g') x) dd,
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(name, ' ', '')), '(?<![A-Z])M(\d+(?:X\d+(?:,\d+)?)?)', 'g') x) mp,
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(coalesce(db, ''), ' ', '')), '(?<![A-Z])M(\d+(?:X\d+(?:,\d+)?)?)', 'g') x) md,
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(name, ' ', '')), '(\d+(?:,\d+)?X\d+(?:,\d+)?)', 'g') x) xp,
    (select array_agg(distinct x[1] order by x[1]) from regexp_matches(upper(replace(coalesce(db, ''), ' ', '')), '(\d+(?:,\d+)?X\d+(?:,\d+)?)', 'g') x) xd,
    -- object class (German / English keywords, first match wins)
    (select k from (values (1,'nipple','nippel|nipple'),(2,'handbrake','handbrems|hand ?brake'),(3,'damper','dämpfer|damper|shock|stossd'),
      (4,'bellows','balg|bellows'),(5,'eye','zugöse|towing eye|öse'),(6,'washer','scheibe|washer|federring|spring ring'),(7,'nut','mutter|\mnut'),
      (8,'screw','schraube|\mbolt|screw'),(9,'tube','zugrohr|draw ?tube|shaft|rohr'),(10,'lever','hebel|lever|crank'),(11,'bush','buchse|bush|spacer|lager'),
      (12,'plate','platte|plate'),(13,'cable','seil|cable|bowden'),(14,'spring','feder|spring|cylinder'),(15,'pin','splint|bolzen|\mpin')) v(o, k, re)
      where r.name ~* v.re order by o limit 1) cp,
    (select k from (values (1,'nipple','nippel|nipple'),(2,'handbrake','handbrems|hand ?brake'),(3,'damper','dämpfer|damper|shock|stossd'),
      (4,'bellows','balg|bellows'),(5,'eye','zugöse|towing eye|öse'),(6,'washer','scheibe|washer|federring|spring ring'),(7,'nut','mutter|\mnut'),
      (8,'screw','schraube|\mbolt|screw'),(9,'tube','zugrohr|draw ?tube|shaft|rohr'),(10,'lever','hebel|lever|crank'),(11,'bush','buchse|bush|spacer|lager'),
      (12,'plate','platte|plate'),(13,'cable','seil|cable|bowden'),(14,'spring','feder|spring|cylinder'),(15,'pin','splint|bolzen|\mpin')) v(o, k, re)
      where r.db ~* v.re order by o limit 1) cd
  from r),
pat as (  -- one-edit neighbours of every NEW number (substitution, deletion, insertion)
  select t.number, x.s from t cross join lateral (
    select overlay(t.number placing '_' from i for 1) s from generate_series(1, length(t.number)) i
    union select overlay(t.number placing '' from i for 1) from generate_series(1, length(t.number)) i
    union select left(t.number, i) || '_' || substr(t.number, i + 1) from generate_series(0, length(t.number)) i) x
  where t.db is null),
nb as (
  select pat.number, string_agg(distinct p.exact_number || ' ' || left(p.name, 40), '; ') near
  from pat join rv_private.parts p on p.manufacturer_id = (select id from m) and p.exact_number like pat.s and p.exact_number <> pat.number
  group by pat.number)
select case when db is null then 'NEW ' else 'CHK ' end || left(document_sha256, 6) || ' ' || t.number || ' | ' || name || ' | '
       || coalesce(db, coalesce('near: ' || nb.near, '')) as review_line
from t left join nb on nb.number = t.number
where db is null
   or (dp is not null and dd is not null and dp <> dd)
   or (mp is not null and md is not null and mp <> md)
   or (xp is not null and xd is not null and replace(xp::text, '.', ',') <> replace(xd::text, '.', ','))
   or (cp is not null and cd is not null and cp <> cd)
order by 1;
-- Review every line by eye: hold a CHK row when the printed spec contradicts the stored part; hold a NEW row when a
-- neighbour has an identical description (no distinguishing size / ratio / side printed). Keep the rest.
