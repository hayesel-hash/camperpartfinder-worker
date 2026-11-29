-- Category sweep additions (29 Nov 2026 20:10).
insert into rv_private.drive_priority_makers_v1 (maker, pattern, priority, note) values
 ('NBK Parts', '\mnbk\M', 2, 'Water heater/furnace parts stated as replacement for Suburban/Atwood numbers'),
 ('Fasco / Genteq', '\mfasco\M|\mgenteq\M', 3, 'A/C motor makers; Coleman/Dometic motor numbers'),
 ('Optronics', '\moptronics\M', 3, 'Lighting; cross references to Bargman etc.'),
 ('Marshall Excelsior / JR / MB Sturgis', 'marshall[ -]?excelsior|\mmec\M.*(rv|lpg)|\mjr products\M|\msturgis\M', 4, 'LP regulators; replacement by model'),
 ('JC Refrigeration / Dutch Aire', 'jc[ -]?refrigeration|dutch[ -]?aire|\mpines rv\M', 5, 'Replacement cooling units by fridge model')
on conflict (maker) do update set pattern=excluded.pattern, priority=excluded.priority, note=excluded.note;
