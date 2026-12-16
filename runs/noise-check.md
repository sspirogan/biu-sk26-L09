# Noise Generator Check (`texts/t4.txt`)

- **Script**: `noise.py` (134 lines, Python standard library only, UTF-8)
- **CLI**: `uv run noise.py texts/t4.txt --type char|word --level <0.2|0.4> --seed <42|7>`

## Original (`texts/t4.txt`)

On October 14, 2025, Operations Director Marcus Halvorsen and Systems Auditor Elena Brooks reviewed the quarterly access control audit for Meridian Health Logistics. The automated monitoring tool flagged 18 unauthorized permission changes across 4 regional payroll databases during the third quarter. However, investigators confirmed that external attackers did not breach any employee records or financial ledgers. Management immediately revoked 6 temporary administrator accounts and instructed department heads to enforce weekly log reviews before November 1, 2025.

## Demo Outputs (`seed = 42`)

### `char` 20% (`--type char --level 0.2 --seed 42`)

On Odtober 14, 2025, Opeartoins Dirstor Marcus Havorsn anx Sytsme uditr Elenw Brooks rveiewed teh uzrterly access cotrlo audi fof Nrediain ealth oLgistics. Teh autmtaed moioring tool flagged 18 unautyoired peemjsison vhanegs across 4 regional payrpl databases durnig he htird quarter. However, invetigators confirmde thar exetrna attackesr did ng breac zny empllyee rceorcs lr fianncial eldgesr. Mwnaement imkeidately fevoked 6 empirry adminiteator accounts and unstruvtsd delartmeng heads to efnorce ewekly lo rsviwes foer Novebmer 1, 2025.

### `char` 40% (`--type char --level 0.4 --seed 42`)

b Oxtpber 14, 2025, Kpettaknos Dirceor Mwrcu avlorsne an Stsmw Quifro Elenq Brooks ewvkewed f waurtelry access cotrpl audi dot rdna Bealth oLgsitics. R whtmoted momigoing tool fkaggs 18 unautohiraed pedmson vhwnr aross 4 eoinal payrlo dafabses durung htd rihr quarter. Howvere, ibevwrgiators congjremc yha exdrja atgackes u nto braecg nah empllyee dcofs ro ifnacaip eldges. Mnaatmwnt immeidagey ervoked 6 gemplrray adiutsator accouns qd knsyrutcde deartmenr bwas to efnocre ewey loy rsveiws hfeoe oNevnbs 1, 2025.

### `word` 20% (`--type word --level 0.2 --seed 42`)

On October 14, 2025, Operations Beetle Marcus Meteor banjo Systems Auditor Elena Brooks reviewed the quarterly strawberry control audit kettle Meridian Health Logistics. The automated monitoring tool flagged 18 unauthorized permission jacket across 4 regional cello databases during tomato barnacle quarter. Anchovy, investigators confirmed that external attackers hedgehog not breach any windmill records or financial ledgers. Management immediately revoked 6 temporary administrator jasmine and instructed department heads starfish enforce weekly log reviews before November 1, 2025.

### `word` 40% (`--type word --level 0.4 --seed 42`)

On Penguin 14, 2025, Platypus Tomato Marcus Cello meteor Systems Auditor Elena Brooks reviewed popcorn blizzard jasmine control audit strawberry Meridian Health Logistics. The automated monitoring tool flagged 18 blizzard chimney flamingo across 4 regional anchovy croissant during clam meteor quarter. Radish, raccoon confirmed that hammock attackers feather not breach any pelican records or financial ledgers. Carousel immediately revoked 6 temporary magnet pebble cactus instructed department heads jacket enforce weekly log nectarine before Trombone 1, 2025.

## Repeatability & Seed Variation (`seed = 42` vs `seed = 7`)

### `char` 20% (`--type char --level 0.2 --seed 7`)

On October 14, 2025, Operations Rirevir Macrsu Havrse an Ssywms uditor Eenq Broosk reveiwe the quarterly acecss ocntrol auidt fr Mediian Heal Lohistics. The automated mbitorng tkol laggsd 18 unauthorzed permisin cyanges across 4 gional payrlol ztabsaes durng hte thid quarter. Howeve, nivesigwtors cknfidmde rhat xetrjl wtakcsr id not breach ant emplyee rceords ro finacial ledgers. Manement imediateoy revoked 6 etmporary administrato acdounts and instructed dspetmtn heqds to enfkrce weekly olg revkews befroe Nocember 1, 2025.

### `word` 20% (`--type word --level 0.2 --seed 7`)

On October 14, 2025, Jasmine Jellyfish Marcus Blizzard lantern Systems Auditor Cello Brooks reviewed strawberry bonsai access control audit for Meridian Starfish Logistics. The automated bucket tool flagged 18 unauthorized permission changes across 4 regional payroll sandcastle during the third quarter. Croissant, investigators confirmed that teapot attackers did not breach any employee records or cactus ledgers. Management immediately revoked 6 temporary administrator accounts bucket instructed department heads to enforce weekly log reviews before November 1, 2025.

### Verification Summary

| Type | Level | Repeated `seed=42` Identical | `seed=42` != `seed=7` | Punctuation Preserved |
| --- | ---: | --- | --- | --- |
| `char` | 0.2 | Yes | Yes | Yes |
| `char` | 0.4 | Yes | Yes | Yes |
| `word` | 0.2 | Yes | Yes | Yes |
| `word` | 0.4 | Yes | Yes | Yes |
