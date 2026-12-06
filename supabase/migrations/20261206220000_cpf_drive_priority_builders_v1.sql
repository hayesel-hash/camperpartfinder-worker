-- Builder groups added to the Drive intake priority list (Larry, 6 Dec 2026 21:09).
insert into rv_private.drive_priority_makers_v1 (maker, pattern, priority, note) values
 ('Hymer / Erwin Hymer Group', '\mhymer\M|\mdethleffs\M|b(ü|u)rstner|\mcarado\M|\msunlight\M|\meriba\M|\mlmc\M|\mlaika\M|niesmann|\melddis\M', 2, 'Builder spares catalogues; look for superseded numbers and named component makers'),
 ('Knaus Tabbert', '\mknaus\M|\mtabbert\M|\mweinsberg\M|\mmorelo\M|t@b', 2, 'Builder spares catalogues'),
 ('Hobby / Fendt', '\mhobby\M|\mfendt\M', 2, 'Builder spares catalogues'),
 ('Trigano group', '\mtrigano\M|\madria\M|\mchausson\M|\mbenimar\M|\mchallenger\M|roller[ -]?team|mclouis|auto[ -]?trail', 3, 'Builder spares catalogues'),
 ('Swift / Bailey / UK builders', '\mswift\M|\mbailey\M|\mcoachman\M|auto[ -]?sleeper|\mlunar\M', 2, 'UK builder spares catalogues'),
 ('Rapido / Pilote / Pössl / Carthago', '\mrapido\M|\mpilote\M|\mfrankia\M|p(ö|o)ssl|\mcarthago\M|eura[ -]?mobil|\mwestfalia\M', 3, 'Builder spares catalogues'),
 ('Thor family (US)', '\mjayco\M|\mkeystone\M|\mheartland\M|thor motor coach|\mentegra\M|\mtiffin\M|\mdutchmen\M', 3, 'US builder parts lists'),
 ('Forest River family', 'forest[ -]?river|\mcoachmen\M|prime[ -]?time|\mpalomino\M|\mrockwood\M|\mflagstaff\M', 3, 'US builder parts lists'),
 ('Winnebago family', '\mgrand design\M|\mnewmar\M', 3, 'US builder parts lists'),
 ('REV / Gulf Stream', '\mfleetwood\M|holiday rambler|american coach|gulf[ -]?stream', 4, 'US builder parts lists')
on conflict (maker) do update set pattern=excluded.pattern, priority=excluded.priority, note=excluded.note;
