-- More priority makers (29 Nov 2026 evening): UK/EU aftermarket, seals and bearings, base-vehicle parts.
insert into rv_private.drive_priority_makers_v1 (maker, pattern, priority, note) values
 ('ProPlus', '\mpro[ -]?plus\M', 2, 'NL trailer parts; shoe sets named against AL-KO/Knott article numbers'),
 ('Whale', '\mwhale\M', 3, 'Pumps stated as replacing Truma part numbers'),
 ('Sargent', '\msargent\M', 3, 'UK power units; replacement units'),
 ('Reich', '\mreich\M', 4, 'DE pumps, taps, movers'),
 ('Comet', '\mcomet\M', 5, 'DE pumps'),
 ('Carbest', '\mcarbest\M', 5, 'Reimo own-brand replacement parts'),
 ('Leisurewize', 'leisure[ -]?wize|street[ -]?wize', 5, 'UK replacement pumps and spares'),
 ('NB Parts', '\mnb[ -]?parts\M', 5, 'DE trailer parts listing original numbers'),
 ('Dexter seal cross reference', 'dexter.*seal.*cross|seal[ -]?cross[ -]?reference', 1, 'Dexter own seal chart'),
 ('National (Federal-Mogul / Timken)', '\mnational\M.*(seal|oil|bearing)', 2, 'Seal interchange'),
 ('Timken', '\mtimken\M', 2, 'Bearing and seal catalogues'),
 ('SKF / Chicago Rawhide', '\mskf\M|chicago[ -]?rawhide|\mcr[ -]seals?\M', 2, 'Seal and bearing interchange'),
 ('NOK', '\mnok\M', 2, 'Seals'),
 ('NTN / Koyo / BCA', '\mntn\M|\mkoyo\M|\mbca\M.*bearing', 3, 'Bearings by ABMA designation'),
 ('Mann-Filter', 'mann[ -]?filter|\mmann\M', 3, 'Base vehicle filters with OE numbers'),
 ('Mahle', '\mmahle\M|\mknecht\M', 3, 'Base vehicle filters with OE numbers'),
 ('Bosch', '\mbosch\M', 3, 'Filters, wipers, brake parts with OE numbers'),
 ('Purflux / UFI / Fram', '\mpurflux\M|\mufi\M|\mfram\M', 3, 'Filters with OE numbers'),
 ('Ferodo / TRW / Brembo / Textar', '\mferodo\M|\mtrw\M|\mbrembo\M|\mtextar\M', 3, 'Brake parts with OE numbers')
on conflict (maker) do update set pattern=excluded.pattern, priority=excluded.priority, note=excluded.note;
