# Zjednotené dáta a vzťahy medzi nimi

## Zistenia

- Nepreukázané: V hodinách, keď je „čas prejazdu ÷ voľný“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „meškanie vlakov (medián)“ v priemere o 0,57 min vyššie (95 % interval [-1,85; 2,96], n = 117 / 117 hodín).
- Nepreukázané: V hodinách, keď je „čas prejazdu ÷ voľný“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „meškanie v Bratislave“ v priemere o 0,50 min nižšie (95 % interval [-5,49; 4,55], n = 77 / 78 hodín).
- Nepreukázané: V hodinách, keď je „pomalé body mesta“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „vlaky s meškaním ≥15 min“ v priemere o 0,62 p. b. vyššie (95 % interval [-1,44; 2,52], n = 120 / 121 hodín).
- **Preukázateľné:** V hodinách, keď je „obsadenosť vozňov“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „vlaky trate BA–KE/VR“ v priemere o 3,77 min nižšie (95 % interval [-5,74; -1,83], n = 230 / 230 hodín).
- Nepreukázané: V hodinách, keď je „zrážky“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „čas prejazdu ÷ voľný“ v priemere o 0,01 × vyššie (95 % interval [0,00; 0,01], n = 161 / 161 hodín).
- **Preukázateľné:** V hodinách, keď je „zrážky“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „meškanie vlakov (medián)“ v priemere o 2,66 min nižšie (95 % interval [-4,85; -0,47], n = 245 / 249 hodín).
- **Preukázateľné:** V hodinách, keď je „nárazy vetra“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „meškanie vlakov (medián)“ v priemere o 3,51 min vyššie (95 % interval [1,55; 5,63], n = 244 / 244 hodín).
- Nepreukázané: V hodinách, keď je „sneženie“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú hodinu dňa, typ dňa a týždeň), je „čas prejazdu ÷ voľný“ v priemere o 0,00 × vyššie (95 % interval [0,00; 0,01], n = 231 / 174 hodín).
- Vlak × deň (n = 806): obsadenosť pred odchodom a najväčšie meškanie vlaku majú Spearmanovo ρ = -0,09 (p = 0,013).
- Vlak × deň, v rámci toho istého vlaku (n = 520): keď je vlak plnší než jeho obvyklá obsadenosť, meškanie v cieli má ρ = -0,05 (p = 0,272).
- Pozor: hodinový vzťah obsadenosti a meškania vlakov z grafov zrejme vyplýva zo zloženia vlakov (niektoré vlaky sú stále plnšie aj presnejšie); v rámci toho istého vlaku zmizne.
- Hodín, kde sú naraz vlaky, obsadenosť aj doprava: 426. Počasie: Open-Meteo (archív + predpoveď).

_Interval, ktorý neobsahuje nulu, znamená preukázateľný rozdiel; inak sa o vzťahu nedá povedať nič spoľahlivé. Ide o prieskumné zistenia, nie o príčinnosť._

## Pokrytie dát

| Zdroj | od | do | hodín s dátami |
|---|---|---|---|
| Vlaky – meškania | 2026-10-23 08:00 | 2026-12-14 12:00 | 975 |
| Vlaky – obsadenosť | 2026-10-20 13:00 | 2026-12-16 02:00 | 1159 |
| Doprava BA | 2026-10-25 17:00 | 2026-12-15 15:00 | 637 |
| MHD BA | 2026-10-25 05:00 | 2026-10-27 20:00 | 51 |
| Počasie BA | 2026-10-20 02:00 | 2026-12-17 00:00 | 1392 |

Hodín, kde sú naraz vlaky (meškania), obsadenosť aj doprava: **426**.

### Medzery v zbere dát (viac ako 12 hodín)

| Zdroj | od | do | hodín | poznámka |
|---|---|---|---|---|
| MHD BA | 2026-10-27 21:00 | 2026-12-17 00:00 | 1204 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Vlaky – meškania | 2026-10-28 08:00 | 2026-11-03 09:00 | 145 |  |
| Vlaky – obsadenosť | 2026-11-22 14:00 | 2026-11-25 08:00 | 66 |  |
| Vlaky – meškania | 2026-11-22 14:00 | 2026-11-25 08:00 | 66 |  |
| Vlaky – meškania | 2026-12-14 13:00 | 2026-12-17 00:00 | 60 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Doprava BA | 2026-12-15 16:00 | 2026-12-17 00:00 | 33 |  |
| Vlaky – obsadenosť | 2026-12-06 06:00 | 2026-12-07 09:00 | 27 |  |
| Vlaky – meškania | 2026-12-06 06:00 | 2026-12-07 09:00 | 27 |  |
| Doprava BA | 2026-12-02 15:00 | 2026-12-03 17:00 | 26 |  |
| Vlaky – meškania | 2026-12-13 10:00 | 2026-12-14 08:00 | 22 |  |
| Vlaky – obsadenosť | 2026-12-16 03:00 | 2026-12-17 00:00 | 22 |  |
| Doprava BA | 2026-12-01 17:00 | 2026-12-02 14:00 | 21 |  |
| Doprava BA | 2026-12-14 18:00 | 2026-12-15 15:00 | 21 |  |
| Doprava BA | 2026-12-11 13:00 | 2026-12-12 06:00 | 17 |  |

## Čistenie dát

- meškania: riadkov v súbore: 157606
- meškania: agregované riadky (vyhodené): 29480
- meškania: riadky, kde sa pôvodné Meskanie_Minuty líšilo od textu (opravené): 22815
- meškania: riadky vyhodené pre zmenu času (DST): 80
- meškania: použité riadky: 128046
- obsadenosť: riadkov v súbore: 107978
- obsadenosť: riadky vyhodené pre zmenu času (DST): 77
- obsadenosť: použité riadky: 94130
- doprava: riadkov flow.csv: 5850
- doprava: riadkov incidents.csv: 22768
- MHD: riadkov v daily_hour.csv: 51
- MHD: riadky vyhodené pre zmenu času (DST): 0
- počasie: Open-Meteo (archív + predpoveď)

## Najsilnejšie vzťahy medzi zdrojmi

Zoradené podľa |ρ| **po odstránení denného rytmu a týždenného trendu** (hodnota mínus priemer pre danú hodinu a typ dňa – pracovný/víkend/sviatok – a mínus priemer príslušného týždňa; to vyradí pomalé zmeny, napr. dlhodobé uzávierky). Zobrazené sú dvojice s aspoň 100 spoločnými hodinami. Stĺpec „bez počasia“ navyše odstraňuje lineárny vplyv zrážok, vetra, teploty a snehu.

| A | B | n | ρ surové | ρ bez rytmu a trendu | q | ρ bez počasia | q |
|---|---|---|---|---|---|---|---|
| uzavreté pruhy | teplota | 637 | -0,52 | -0,31 | 0,000 | – | – |
| obsadenosť vozňov | uzavreté cesty | 563 | 0,06 | 0,24 | 0,000 | 0,24 | 0,000 |
| počet kolón | zrážky | 637 | 0,07 | 0,23 | 0,000 | – | – |
| zdržanie z incidentov | zrážky | 637 | 0,07 | 0,22 | 0,000 | – | – |
| počet kolón | zrážky za 3 h | 637 | 0,08 | 0,22 | 0,000 | – | – |
| regionálne vlaky | sneženie | 791 | -0,03 | -0,22 | 0,000 | – | – |
| zdržanie z kolón | zrážky | 637 | 0,06 | 0,22 | 0,000 | – | – |
| dĺžka kolón | zrážky | 637 | 0,08 | 0,21 | 0,000 | – | – |
| zdržanie z incidentov | zrážky za 3 h | 637 | 0,07 | 0,20 | 0,000 | – | – |
| zdržanie z kolón | zrážky za 3 h | 637 | 0,08 | 0,20 | 0,000 | – | – |
| dĺžka kolón | zrážky za 3 h | 637 | 0,09 | 0,19 | 0,000 | – | – |
| diaľkové vlaky | zdržanie z incidentov | 470 | -0,06 | 0,18 | 0,001 | 0,16 | 0,005 |
| regionálne vlaky | vozne ≥80 % obsadené | 735 | -0,14 | -0,17 | 0,000 | -0,17 | 0,000 |
| diaľkové vlaky | zdržanie z kolón | 470 | -0,09 | 0,17 | 0,002 | 0,15 | 0,010 |
| vlaky trate BA–KE/VR | zdržanie z incidentov | 470 | 0,20 | 0,16 | 0,003 | 0,14 | 0,016 |
| obsadenosť vozňov | teplota | 1159 | 0,15 | 0,16 | 0,000 | – | – |
| vlaky trate BA–KE/VR | zdržanie z kolón | 470 | 0,16 | 0,16 | 0,005 | 0,13 | 0,025 |
| uzavreté pruhy | nárazy vetra | 637 | -0,09 | -0,16 | 0,001 | – | – |

Dvojice s menej než 100 spoločnými hodinami (92 dvojíc, zdroje: Doprava BA, MHD BA, Počasie BA, Vlaky – meškania, Vlaky – obsadenosť) nie sú v tabuľke; nájdeš ich v `korelacie.csv`.

## Veľkosť efektu

Rozdiel priemeru Y medzi hodinami s najvyššou a najnižšou štvrtinou X (po odstránení denného rytmu a týždenného trendu), s 95 % bootstrap intervalom.

| X | Y | rozdiel | 95 % interval | n hore / dole | preukázateľné |
|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | 0,57 min | [-1,85; 2,96] | 117 / 117 | nie |
| čas prejazdu ÷ voľný | meškanie v Bratislave | -0,50 min | [-5,49; 4,55] | 77 / 78 | nie |
| pomalé body mesta | vlaky s meškaním ≥15 min | 0,62 p. b. | [-1,44; 2,52] | 120 / 121 | nie |
| obsadenosť vozňov | vlaky trate BA–KE/VR | -3,77 min | [-5,74; -1,83] | 230 / 230 | áno |
| zrážky | čas prejazdu ÷ voľný | 0,01 × | [0,00; 0,01] | 161 / 161 | nie |
| zrážky | meškanie vlakov (medián) | -2,66 min | [-4,85; -0,47] | 245 / 249 | áno |
| nárazy vetra | meškanie vlakov (medián) | 3,51 min | [1,55; 5,63] | 244 / 244 | áno |
| sneženie | čas prejazdu ÷ voľný | 0,00 × | [0,00; 0,01] | 231 / 174 | nie |

## Stabilita v čase

Spearmanovo ρ po týždňoch (po odstránení denného rytmu a týždenného trendu; týždne s aspoň 24 hodinami).

| X | Y | týždňov | medián ρ | rozsah ρ | týždne s kladným ρ |
|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | 4 | 0,02 | -0,09 až 0,07 | 2 z 4 |
| čas prejazdu ÷ voľný | meškanie v Bratislave | 4 | -0,06 | -0,43 až 0,10 | 2 z 4 |
| pomalé body mesta | vlaky s meškaním ≥15 min | 4 | 0,05 | -0,01 až 0,09 | 3 z 4 |
| obsadenosť vozňov | vlaky trate BA–KE/VR | 8 | -0,16 | -0,29 až 0,35 | 3 z 8 |
| zrážky | čas prejazdu ÷ voľný | 4 | -0,02 | -0,04 až 0,12 | 1 z 4 |
| zrážky | meškanie vlakov (medián) | 8 | 0,09 | -0,24 až 0,32 | 5 z 8 |
| nárazy vetra | meškanie vlakov (medián) | 8 | 0,12 | -0,30 až 0,56 | 6 z 8 |
| sneženie | čas prejazdu ÷ voľný | 4 | 0,08 | -0,02 až 0,15 | 3 z 4 |

## Vlak × deň: obsadenosť a meškanie podľa čísla vlaku

Spojenie podľa čísla vlaku a dňa: 806 dvojíc vlak × deň, 32 vlakov.

| Skupina | Meškanie | n | ρ | p |
|---|---|---|---|---|
| v rámci toho istého vlaku (odchýlka od jeho priemeru) | najväčšie | 806 | -0,03 | 0,407 |
| v rámci toho istého vlaku (odchýlka od jeho priemeru) | v cieli | 520 | -0,05 | 0,272 |
| všetky dni | najväčšie | 806 | -0,09 | 0,013 |
| všetky dni | v cieli | 520 | -0,17 | 0,000 |
| pracovné dni | najväčšie | 597 | -0,08 | 0,066 |
| pracovné dni | v cieli | 393 | -0,20 | 0,000 |
| víkendy a sviatky | najväčšie | 209 | -0,09 | 0,179 |
| víkendy a sviatky | v cieli | 127 | -0,02 | 0,843 |

## Oneskorené vzťahy (lag)

Kladný lag = hodnota X spred *lag* hodín sa porovnáva s Y teraz. Zobrazený je lag s najväčším |ρ| (bez rytmu a trendu).

| X predchádza | Y nasleduje | lag [h] | n | ρ bez rytmu a trendu | ρ surové | spoľahlivosť |
|---|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | 0 | 468 | -0,03 | -0,16 | bežná |
| čas prejazdu ÷ voľný | meškanie v Bratislave | -2 | 307 | 0,07 | 0,26 | bežná |
| pomalé body mesta | vlaky s meškaním ≥15 min | 3 | 466 | 0,06 | 0,37 | bežná |
| zdržanie z kolón | meškanie vlakov (medián) | -3 | 469 | 0,18 | -0,22 | bežná |
| obsadenosť vozňov | vlaky trate BA–KE/VR | 3 | 903 | -0,17 | -0,02 | bežná |
| čas prejazdu ÷ voľný | meškanie MHD | 1 | 36 | -0,22 | -0,13 | nízka (n < 100) |
| meškanie MHD | meškanie vlakov (medián) | -2 | 45 | 0,50 | 0,37 | nízka (n < 100) |
| zrážky | čas prejazdu ÷ voľný | -2 | 637 | 0,09 | 0,05 | bežná |
| zrážky | meškanie vlakov (medián) | 0 | 975 | -0,06 | -0,03 | bežná |

## Na čo si dať pozor

- Korelácia nie je príčinnosť; spoločný vplyv majú hodina dňa, deň v týždni, sviatky a počasie. Hodina dňa, typ dňa a týždenný trend sú odstránené v „bez rytmu a trendu“, počasie v „bez počasia“.
- Pri veľa porovnaniach vzniknú niektoré silné vzťahy náhodou, preto sú uvedené q-hodnoty (Benjamini–Hochberg).
- Meškania vlakov sú len vzorka vlakov sledovaných zberačom. Hodinové mediány ovplyvňuje, ktoré vlaky sa práve sledovali; preto sú aj samostatné rady pre diaľkové, regionálne a bratislavské pozorovania a pre vlaky z grafov obsadenosti.
- Obsadenosť je odvodená: kapacita vozňa = najväčší počet voľných miest, aký sa kedy videl; ide o stav rezervácií v čase zberu pre budúci odchod.
- Čas v `databaza_meskani.csv`, `obsadenost_data.csv` a `daily_hour.csv` sa berie ako lokálny (Europe/Bratislava); `flow.csv`, `incidents.csv` a počasie sú v UTC.
- Dni voľna: víkendy a sviatky, ktoré sú dňom pracovného pokoja. Roku 2026 nie sú dňom pokoja 28. 10., 1. 9., 17. 11., 8. 5. ani 15. 9. Školské prázdniny sa neberú do úvahy, ak ich nezadáš cez `--volne-dni`.
- Hodiny okolo zmeny času (25. 10. 2026) sa nejednoznačne prevádzajú a vyraďujú sa.
