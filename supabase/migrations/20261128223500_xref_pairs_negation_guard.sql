-- xref_pairs_v1: a sentence that names exceptions or exclusions ("with exception of WF-8712...", "not compatible with",
-- "does not fit") yields no pairs, so excepted numbers are never read as replacements (28 Nov 2026; two RecPro latch
-- claims revoked for this).
do $do$
declare d text;
  o text := $o$  if s ~* '^\s*fits\M' then return; end if;$o$;
  n text := $n$  if s ~* '^\s*fits\M' then return; end if;
  if s ~* '(except|exclud|not compatible|not for use|does not fit|will not fit|won''t fit)' then return; end if;$n$;
begin
  d := pg_get_functiondef('rv_private.xref_pairs_v1(text)'::regprocedure);
  if position(o in d) = 0 then raise exception 'fits line not found'; end if;
  execute replace(d, o, n);
end
$do$;
revoke all on function rv_private.xref_pairs_v1(text) from public, anon, authenticated;
