# Zjednotené dáta a vzťahy medzi nimi

## Zistenia

- Nepreukázané: Keď je „čas prejazdu ÷ voľný“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „meškanie vlakov (medián)“ je v priemere o 1,81 min vyššie (95 % interval [-0,90; 4,44], n = 113 / 114).
- Nepreukázané: Keď je „čas prejazdu ÷ voľný“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „meškanie v Bratislave“ je v priemere o 0,78 min vyššie (95 % interval [-4,81; 6,57], n = 75 / 75).
- Nepreukázané: Keď je „pomalé body mesta“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „vlaky s meškaním ≥15 min“ je v priemere o 0,96 p. b. vyššie (95 % interval [-1,17; 3,08], n = 114 / 122).
- **Preukázateľné:** Keď je „obsadenosť vozňov“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „vlaky trate BA–KE/VR“ je v priemere o -3,43 min nižšie (95 % interval [-5,98; -1,01], n = 179 / 179).
- Nepreukázané: Keď je „čas prejazdu ÷ voľný“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „meškanie MHD“ je v priemere o -0,00 min nižšie (95 % interval [-0,30; 0,29], n = 14 / 10).
- Nepreukázané: Keď je „zrážky“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „čas prejazdu ÷ voľný“ je v priemere o 0,00 × vyššie (95 % interval [-0,00; 0,01], n = 156 / 168).
- Nepreukázané: Keď je „zrážky“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „meškanie vlakov (medián)“ je v priemere o -2,83 min nižšie (95 % interval [-8,39; 1,79], n = 203 / 207).
- **Preukázateľné:** Keď je „nárazy vetra“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „meškanie vlakov (medián)“ je v priemere o 3,20 min vyššie (95 % interval [0,79; 5,87], n = 193 / 194).
- Nepreukázané: Keď je „sneženie“ vyššie než obvykle (horný štvrtok oproti spodnému, po odstránení denného rytmu), „čas prejazdu ÷ voľný“ je v priemere o 0,00 × vyššie (95 % interval [-0,00; 0,01], n = 323 / 180).
- Vlak × deň (n = 651): obsadenosť pred odchodom a najväčšie meškanie vlaku majú Spearmanovo ρ = -0,05 (p = 0,177).
- Hodín, kde sú naraz vlaky, obsadenosť aj doprava: 410. Počasie: Open-Meteo (archív + predpoveď).

_Interval, ktorý neobsahuje nulu, znamená preukázateľný rozdiel; inak sa o vzťahu nedá povedať nič spoľahlivé. Ide o prieskumné zistenia, nie o príčinnosť._

## Pokrytie dát

| Zdroj | od | do | hodín s dátami |
|---|---|---|---|
| Vlaky – meškania | 2026-10-23 08:00 | 2026-12-03 21:00 | 770 |
| Vlaky – obsadenosť | 2026-10-20 13:00 | 2026-12-03 19:00 | 898 |
| Doprava BA | 2026-10-25 17:00 | 2026-12-03 17:00 | 613 |
| MHD BA | 2026-10-25 05:00 | 2026-10-27 20:00 | 51 |
| Počasie BA | 2026-10-20 02:00 | 2026-12-04 00:00 | 1080 |

Hodín, kde sú naraz vlaky (meškania), obsadenosť aj doprava: **410**.

### Medzery v zbere dát (viac ako 12 hodín)

| Zdroj | od | do | hodín | poznámka |
|---|---|---|---|---|
| MHD BA | 2026-10-27 21:00 | 2026-12-04 00:00 | 892 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Vlaky – meškania | 2026-10-28 08:00 | 2026-11-03 09:00 | 145 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Vlaky – meškania | 2026-11-22 14:00 | 2026-11-25 08:00 | 66 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Vlaky – obsadenosť | 2026-11-22 14:00 | 2026-11-25 08:00 | 66 | dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára |
| Doprava BA | 2026-12-02 15:00 | 2026-12-03 17:00 | 26 |  |
| Doprava BA | 2026-12-01 17:00 | 2026-12-02 14:00 | 21 |  |
| Doprava BA | 2026-12-01 01:00 | 2026-12-01 16:00 | 15 |  |
| Vlaky – obsadenosť | 2026-10-22 17:00 | 2026-10-23 07:00 | 14 |  |
| MHD BA | 2026-10-27 07:00 | 2026-10-27 20:00 | 13 |  |
| Doprava BA | 2026-11-30 12:00 | 2026-12-01 00:00 | 12 |  |
| Doprava BA | 2026-11-23 08:00 | 2026-11-23 20:00 | 12 |  |

## Čistenie dát

- meškania: riadkov v súbore: 131240
- meškania: agregované riadky (vyhodené): 23420
- meškania: riadky, kde sa pôvodné Meskanie_Minuty líšilo od textu (opravené): 19735
- meškania: riadky vyhodené pre zmenu času (DST): 80
- meškania: použité riadky: 107740
- obsadenosť: riadkov v súbore: 80372
- obsadenosť: riadky vyhodené pre zmenu času (DST): 77
- obsadenosť: použité riadky: 70329
- doprava: riadkov flow.csv: 5634
- doprava: riadkov incidents.csv: 21752
- MHD: riadkov v daily_hour.csv: 51
- MHD: riadky vyhodené pre zmenu času (DST): 0
- počasie: Open-Meteo (archív + predpoveď)

## Najsilnejšie vzťahy medzi zdrojmi

Zoradené podľa |ρ| **po odstránení denného rytmu** (hodnota mínus priemer pre danú hodinu a typ dňa – pracovný/víkend/sviatok). Zobrazené sú dvojice s aspoň 100 spoločnými hodinami. Stĺpec „bez počasia“ navyše odstraňuje lineárny vplyv zrážok, vetra, teploty a snehu.

| A | B | n | ρ surové | ρ bez rytmu | q | ρ bez počasia | q |
|---|---|---|---|---|---|---|---|
| uzavreté pruhy | teplota | 613 | -0,52 | -0,55 | 0,000 | – | – |
| vlaky s meškaním ≥15 min | nárazy vetra | 770 | 0,27 | 0,30 | 0,000 | – | – |
| diaľkové vlaky | teplota | 775 | -0,24 | -0,29 | 0,000 | – | – |
| uzavreté cesty | teplota | 613 | -0,29 | -0,28 | 0,000 | – | – |
| diaľkové vlaky | uzavreté pruhy | 454 | 0,18 | 0,25 | 0,000 | 0,19 | 0,001 |
| meškanie vlakov (priemer) | teplota | 770 | -0,24 | -0,22 | 0,000 | – | – |
| vlaky trate BA–KE/VR | nárazy vetra | 775 | 0,21 | 0,21 | 0,000 | – | – |
| meškanie vlakov (medián) | uzavreté pruhy | 452 | 0,10 | 0,21 | 0,000 | 0,16 | 0,016 |
| meškanie vlakov (medián) | teplota | 770 | -0,22 | -0,20 | 0,000 | – | – |
| diaľkové vlaky | nárazy vetra | 775 | 0,14 | 0,20 | 0,000 | – | – |
| meškanie vlakov (priemer) | uzavreté pruhy | 452 | 0,11 | 0,20 | 0,000 | 0,17 | 0,010 |
| obsadenosť vozňov | nárazy vetra | 898 | 0,18 | 0,20 | 0,000 | – | – |
| meškanie v Bratislave | uzavreté cesty | 298 | -0,29 | -0,18 | 0,012 | -0,20 | 0,010 |
| vlaky s meškaním ≥15 min | uzavreté pruhy | 452 | 0,06 | 0,18 | 0,001 | 0,15 | 0,018 |
| regionálne vlaky | zrážky | 646 | 0,05 | 0,17 | 0,000 | – | – |
| meškanie vlakov (medián) | nárazy vetra | 770 | 0,11 | 0,17 | 0,000 | – | – |
| vlaky trate BA–KE/VR | teplota | 775 | -0,09 | -0,16 | 0,000 | – | – |
| obsadenosť vozňov | uzavreté cesty | 543 | 0,06 | 0,15 | 0,003 | 0,20 | 0,000 |

Dvojice s menej než 100 spoločnými hodinami (92 dvojíc, zdroje: Doprava BA, MHD BA, Počasie BA, Vlaky – meškania, Vlaky – obsadenosť) nie sú v tabuľke; nájdeš ich v `korelacie.csv`.

## Veľkosť efektu

Rozdiel priemeru Y medzi hodinami s najvyšším a najnižším štvrtkom X (po odstránení denného rytmu), s 95 % bootstrap intervalom.

| X | Y | rozdiel | 95 % interval | n hore / dole | preukázateľné |
|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | 1,81 min | [-0,90; 4,44] | 113 / 114 | nie |
| čas prejazdu ÷ voľný | meškanie v Bratislave | 0,78 min | [-4,81; 6,57] | 75 / 75 | nie |
| pomalé body mesta | vlaky s meškaním ≥15 min | 0,96 p. b. | [-1,17; 3,08] | 114 / 122 | nie |
| obsadenosť vozňov | vlaky trate BA–KE/VR | -3,43 min | [-5,98; -1,01] | 179 / 179 | áno |
| čas prejazdu ÷ voľný | meškanie MHD | -0,00 min | [-0,30; 0,29] | 14 / 10 | nie |
| zrážky | čas prejazdu ÷ voľný | 0,00 × | [-0,00; 0,01] | 156 / 168 | nie |
| zrážky | meškanie vlakov (medián) | -2,83 min | [-8,39; 1,79] | 203 / 207 | nie |
| nárazy vetra | meškanie vlakov (medián) | 3,20 min | [0,79; 5,87] | 193 / 194 | áno |
| sneženie | čas prejazdu ÷ voľný | 0,00 × | [-0,00; 0,01] | 323 / 180 | nie |

## Stabilita v čase

Spearmanovo ρ po týždňoch (po odstránení rytmu; týždne s aspoň 24 hodinami).

| X | Y | týždňov | medián ρ | rozsah ρ | týždne s kladným ρ |
|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | 4 | -0,00 | -0,11 až 0,07 | 2 z 4 |
| čas prejazdu ÷ voľný | meškanie v Bratislave | 4 | -0,05 | -0,49 až 0,12 | 2 z 4 |
| pomalé body mesta | vlaky s meškaním ≥15 min | 4 | 0,04 | -0,00 až 0,09 | 3 z 4 |
| obsadenosť vozňov | vlaky trate BA–KE/VR | 7 | -0,12 | -0,30 až 0,37 | 3 z 7 |
| čas prejazdu ÷ voľný | meškanie MHD | 1 | -0,06 | -0,06 až -0,06 | 0 z 1 |
| zrážky | čas prejazdu ÷ voľný | 4 | -0,01 | -0,05 až 0,12 | 2 z 4 |
| zrážky | meškanie vlakov (medián) | 7 | 0,14 | -0,21 až 0,40 | 4 z 7 |
| nárazy vetra | meškanie vlakov (medián) | 7 | 0,19 | -0,29 až 0,64 | 6 z 7 |
| sneženie | čas prejazdu ÷ voľný | 4 | 0,01 | -0,02 až 0,14 | 2 z 4 |

## Vlak × deň: obsadenosť a meškanie podľa čísla vlaku

Spojenie podľa čísla vlaku a dňa: 651 dvojíc vlak × deň, 30 vlakov.

| Skupina | Meškanie | n | ρ | p |
|---|---|---|---|---|
| všetky dni | najväčšie | 651 | -0,05 | 0,177 |
| všetky dni | v cieli | 432 | -0,18 | 0,000 |
| pracovné dni | najväčšie | 473 | -0,04 | 0,363 |
| pracovné dni | v cieli | 321 | -0,21 | 0,000 |
| víkendy a sviatky | najväčšie | 178 | -0,03 | 0,715 |
| víkendy a sviatky | v cieli | 111 | -0,02 | 0,866 |

## Oneskorené vzťahy (lag)

Kladný lag = hodnota X spred *lag* hodín sa porovnáva s Y teraz. Zobrazený je lag s najväčším |ρ| (bez rytmu).

| X predchádza | Y nasleduje | lag [h] | n | ρ bez rytmu | ρ surové |
|---|---|---|---|---|---|
| čas prejazdu ÷ voľný | meškanie vlakov (medián) | -1 | 452 | 0,08 | -0,20 |
| čas prejazdu ÷ voľný | meškanie v Bratislave | 3 | 294 | 0,10 | 0,08 |
| pomalé body mesta | vlaky s meškaním ≥15 min | 3 | 450 | 0,11 | 0,37 |
| zdržanie z kolón | meškanie vlakov (medián) | -3 | 451 | 0,12 | -0,21 |
| obsadenosť vozňov | vlaky trate BA–KE/VR | 3 | 706 | -0,10 | -0,04 |
| čas prejazdu ÷ voľný | meškanie MHD | 2 | 35 | -0,11 | 0,03 |
| meškanie MHD | meškanie vlakov (medián) | 1 | 44 | 0,49 | 0,15 |
| zrážky | čas prejazdu ÷ voľný | -3 | 613 | 0,06 | 0,03 |
| zrážky | meškanie vlakov (medián) | -2 | 770 | 0,08 | -0,04 |

## Na čo si dať pozor

- Korelácia nie je príčinnosť; spoločný vplyv majú hodina dňa, deň v týždni, sviatky a počasie. Prvé tri sú v „bez rytmu“ odstránené, počasie v „bez počasia“.
- Pri veľa porovnaniach vzniknú niektoré silné vzťahy náhodou, preto sú uvedené q-hodnoty (Benjamini–Hochberg).
- Meškania vlakov sú len vzorka vlakov sledovaných zberačom. Hodinové mediány ovplyvňuje, ktoré vlaky sa práve sledovali; preto sú aj samostatné rady pre diaľkové, regionálne a bratislavské pozorovania a pre vlaky z grafov obsadenosti.
- Obsadenosť je odvodená: kapacita vozňa = najväčší počet voľných miest, aký sa kedy videl; ide o stav rezervácií v čase zberu pre budúci odchod.
- Čas v `databaza_meskani.csv`, `obsadenost_data.csv` a `daily_hour.csv` sa berie ako lokálny (Europe/Bratislava); `flow.csv`, `incidents.csv` a počasie sú v UTC.
- Dni voľna: víkendy a sviatky, ktoré sú dňom pracovného pokoja. Roku 2026 nie sú dňom pokoja 28. 10., 1. 9., 17. 11., 8. 5. ani 15. 9. Školské prázdniny sa neberú do úvahy, ak ich nezadáš cez `--volne-dni`.
- Hodiny okolo zmeny času (25. 10. 2026) sa nejednoznačne prevádzajú a vyraďujú sa.
