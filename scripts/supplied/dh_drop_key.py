"""Agree a supplied-drop key with the database without the key ever being printed (Diffie-Hellman, RFC 3526 group 14).

Why: drops are encrypted before they go to the public supplied-drops branch and the key lives only in
rv_private.supplied_drop_keys_v1. Printing a local key to paste it into SQL was refused by a session's permission check
(27 Nov), and encrypting server-side means typing the whole drop JSON into SQL. With this exchange only public values
cross the transcript; both sides derive the same key.

  1. python3 -I dh_drop_key.py init <dir>            -> writes <dir>/dh_private.json, prints the SQL to run (contains A)
  2. run that SQL (execute_sql); it creates key <key_id> server-side and returns b_pub and md5(key_hex)
  3. python3 -I dh_drop_key.py derive <dir> <b_pub>  -> writes <dir>/drop_key_hex.txt, prints md5(key_hex) to compare
  4. encrypt drops with the key file (base64(IV || AES-256-CBC(json)), e.g. as in make_drops2.py), push, register with
     key_id, fetch + ingest as usual.
"""
import hashlib
import json
import os
import secrets
import sys

P = int(("FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74020BBEA63B139B22514A08798E3404DD"
         "EF9519B3CD3A431B302B0A6DF25F14374FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
         "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF0598DA48361C55D39A69163FA8FD24CF5F"
         "83655D23DCA3AD961C62F356208552BB9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
         "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF6955817183995497CEA956AE515D2261898FA0510"
         "15728E5A8AACAA68FFFFFFFFFFFFFFFF"), 16)

SQL = """with recursive
pr as materialized (
  select {p}::numeric p, {a_pub}::numeric a_pub,
         (select trunc(sum(get_byte(x.r, i)::numeric * trunc(power(256::numeric, i))))
            from (select extensions.gen_random_bytes(32) r) x, generate_series(0, 31) i) b),
e1(base, ex, acc) as (
  select 2::numeric, (select b from pr), 1::numeric
  union all
  select mod(base * base, (select p from pr)), div(ex, 2),
         case when mod(ex, 2) = 1 then mod(acc * base, (select p from pr)) else acc end from e1 where ex > 0),
e2(base, ex, acc) as (
  select (select a_pub from pr), (select b from pr), 1::numeric
  union all
  select mod(base * base, (select p from pr)), div(ex, 2),
         case when mod(ex, 2) = 1 then mod(acc * base, (select p from pr)) else acc end from e2 where ex > 0),
ins as (
  insert into rv_private.supplied_drop_keys_v1 (id, key_hex)
  select '{key_id}', encode(sha256(convert_to(trunc(acc)::text, 'UTF8')), 'hex') from e2 where ex = 0
  returning md5(key_hex) key_md5)
select (select trunc(acc)::text from e1 where ex = 0) b_pub, (select key_md5 from ins) key_md5;"""


def init(d, key_id):
    os.makedirs(d, exist_ok=True)
    a = secrets.randbits(256)
    json.dump({"a": a, "key_id": key_id}, open(os.path.join(d, "dh_private.json"), "w"))
    print(SQL.format(p=P, a_pub=pow(2, a, P), key_id=key_id))


def derive(d, b_pub):
    a = json.load(open(os.path.join(d, "dh_private.json")))["a"]
    key_hex = hashlib.sha256(str(pow(int(b_pub), a, P)).encode()).hexdigest()
    open(os.path.join(d, "drop_key_hex.txt"), "w").write(key_hex)
    print("md5(key_hex) =", hashlib.md5(key_hex.encode()).hexdigest())


if __name__ == "__main__":
    if sys.argv[1] == "init":
        init(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "drops-dh")
    else:
        derive(sys.argv[2], sys.argv[3])
