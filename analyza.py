#!/usr/bin/env python3
"""
analyza.py (v2) - zjednotenie dat z repozitarov lalasonycierny a analyza vztahov.

Zdroje:
  idos-meskanie   data/databaza_meskani.csv      meskania vlakov (IDOS)
  idos-grafy      data/obsadenost_data.csv       volne miesta vo vozonoch (ZSSK)
  ba-livetraffic  data/flow.csv, incidents.csv   doprava v Bratislave (TomTom)
  mhd-stats       stats/data/daily_hour.csv      MHD agregaty po hodinach
  Open-Meteo      (internet)                     pocasie v Bratislave (hodinovo)
  kalendar        (vypocet)                      vikendy a sviatky SR (dni pracovneho pokoja)

Co skript robi:
  1. stiahne (git clone/pull) repozitare a stiahne pocasie,
  2. vycisti data (agregovane riadky, opravene minuty meskania, zmena casu),
  3. zjednoti vsetko do jednej hodinovej tabulky (UTC) + tabulku "vlak x den",
  4. korelacie (Spearman): surove, bez denneho rytmu (hodina x typ dna) a navyse bez vplyvu pocasia,
  5. velkost efektu (rozdiel v jednotkach + 95 % interval spolahlivosti), stabilita po tyzdnoch, oneskorene vztahy,
  6. priestorova analyza (9 bodov dopravy), spojenie meskanie <-> obsadenost podla cisla vlaku,
  7. grafy, CSV, report.md, zistenia.md, meta.json, slovnik_stlpcov.csv.

Pouzitie:
  python analyza.py                       # repozitare do ./repos, vystup do ./vystup
  python analyza.py --out docs            # vystup do docs/ (GitHub Pages)
  python analyza.py --no-fetch            # nepouzivat git (repozitare uz stiahnute)
  python analyza.py --no-weather          # bez pocasia
  python analyza.py --weather-file w.csv  # pocasie z vlastneho CSV (time,temp_c,precip_mm,snow_cm,wind_gust_kmh)
  python analyza.py --volne-dni 2026-10-29,2026-10-30   # dalsie dni volna (napr. skolske prazdniny)

Opravy dat:
  - z databaza_meskani.csv sa vyhodia agregovane riadky ("mesk\u00e1 5-14 min\u00fat; ...; 4.32 %"),
  - meskanie sa prepocita z textu (stlpec Meskanie_Minuty pri "+ 81 min\u00fat= 1 hod, 21 min."
    pripocita hodiny druhy raz).

Poziadavky: pip install pandas numpy scipy matplotlib
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

# Jednotny vzhlad grafov (ladí s docs/index.html): citelne pismo, jemna mriezka,
# bez horneho/praveho ramu. Pozadie zostava biele, aby grafy sedeli aj v tmavom rezime stranky.
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.labelsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "axes.edgecolor": "#b6c2cf", "axes.labelcolor": "#17202b",
    "text.color": "#17202b", "xtick.color": "#3c4a59", "ytick.color": "#3c4a59",
    "axes.grid": True, "grid.color": "#d7dfea", "grid.linewidth": 0.6, "grid.alpha": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": True, "legend.facecolor": "white", "legend.edgecolor": "#d7dfea",
})
COLOR_WORKDAY = "#2563eb"   # pracovny den
COLOR_OFFDAY = "#dc2626"    # vikend / sviatok

GH_USER = "lalasonycierny"
REPOS = ["idos-meskanie", "idos-grafy", "ba-livetraffic", "mhd-stats"]
LAT, LON = 48.1486, 17.1077  # Bratislava

# stlpec: (kratky nazov, dlhy nazov s jednotkou, zdroj, jednotka, popis)
DICT = {
    "delay_median": ("meškanie vlakov (medián)", "Vlaky: medián meškania [min]", "vlaky_meskania", "min",
                     "Medián meškania všetkých sledovaných vlakov v danej hodine."),
    "delay_mean_cap180": ("meškanie vlakov (priemer)", "Vlaky: priemer meškania, strop 180 [min]", "vlaky_meskania", "min",
                          "Priemer meškania, kde sa meškanie nad 180 minút zarátava ako 180."),
    "delay_share_ge15": ("vlaky s meškaním ≥15 min", "Vlaky: podiel s meškaním ≥15 min [%]", "vlaky_meskania", "p. b.",
                         "Podiel pozorovaní vlakov s meškaním aspoň 15 minút."),
    "delay_long_median": ("diaľkové vlaky", "Diaľkové vlaky (Ex, EC, IC, R): medián meškania [min]", "vlaky_meskania", "min",
                          "Medián meškania len pre Ex, EC, IC, R, RJ, EN."),
    "delay_os_median": ("regionálne vlaky", "Regionálne vlaky (Os, Sp, Zr, REx): medián meškania [min]", "vlaky_meskania", "min",
                        "Medián meškania pre ostatné (regionálne) vlaky."),
    "delay_corridor_median": ("vlaky trate BA–KE/VR", "Vlaky z grafov obsadenosti: medián meškania [min]", "vlaky_meskania", "min",
                              "Medián meškania len pre vlaky, ktoré sú aj v dátach obsadenosti (Ex 603 – 653)."),
    "delay_ba_median": ("meškanie v Bratislave", "Vlaky pri bratislavských staniciach: medián meškania [min]", "vlaky_meskania", "min",
                        "Medián meškania z pozorovaní, kde je poloha vlaku v Bratislave."),
    "occ_mean": ("obsadenosť vozňov", "Vozne: priemerná obsadenosť [%]", "vlaky_obsadenost", "%",
                 "Odhad: (najväčší počet voľných miest − aktuálne voľné) ÷ najväčší počet. Ide o stav rezervácií, nie o jazdu."),
    "occ_share_ge80": ("vozne ≥80 % obsadené", "Vozne: podiel ≥80 % obsadených [%]", "vlaky_obsadenost", "p. b.",
                       "Podiel vozňov s odhadovanou obsadenosťou aspoň 80 %."),
    "traffic_tt_ratio": ("čas prejazdu ÷ voľný", "Doprava: čas prejazdu ÷ voľný čas [×]", "doprava_BA", "×",
                         "Priemer cez 9 bodov mesta; 1,0 = voľná cesta, 1,5 = o polovicu dlhšie."),
    "traffic_speed_ratio": ("rýchlosť ÷ voľná", "Doprava: rýchlosť ÷ voľná rýchlosť [×]", "doprava_BA", "×",
                            "Priemer cez 9 bodov mesta; nižšie = pomalšia doprava."),
    "traffic_slow_pct": ("pomalé body mesta", "Doprava: podiel bodov s časom ≥1,25× [%]", "doprava_BA", "p. b.",
                         "Podiel zo 9 bodov mesta, kde je čas prejazdu aspoň o 25 % dlhší ako pri voľnej ceste."),
    "inc_delay_s": ("zdržanie z incidentov", "Doprava: súčet zdržania z incidentov [s]", "doprava_BA", "s",
                    "Súčet zdržania všetkých aktívnych incidentov (nehody, kolóny, uzávierky)."),
    "jam_delay_s": ("zdržanie z kolón", "Doprava: súčet zdržania z kolón [s]", "doprava_BA", "s",
                    "Súčet zdržania z incidentov typu kolóna."),
    "n_jams": ("počet kolón", "Doprava: počet kolón", "doprava_BA", "ks", "Počet aktívnych kolón."),
    "jam_len_km": ("dĺžka kolón", "Doprava: celková dĺžka kolón [km]", "doprava_BA", "km", "Súčet dĺžok aktívnych kolón."),
    "n_road_closed": ("uzavreté cesty", "Doprava: počet uzávierok ciest", "doprava_BA", "ks", "Počet aktívnych úplných uzávierok."),
    "n_lane_closed": ("uzavreté pruhy", "Doprava: počet uzavretých pruhov", "doprava_BA", "ks", "Počet aktívnych uzávierok pruhov."),
    "mhd_delay_min": ("meškanie MHD", "MHD: priemerné meškanie [min]", "mhd_BA", "min", "Priemerné meškanie spojov MHD v danej hodine."),
    "mhd_pct_on_time": ("MHD načas", "MHD: podiel spojov načas [%]", "mhd_BA", "p. b.", "Podiel pozorovaní načas."),
    "mhd_pct_5plus": ("MHD meškanie ≥5 min", "MHD: podiel s meškaním ≥5 min [%]", "mhd_BA", "p. b.", "Podiel pozorovaní s meškaním aspoň 5 minút."),
    "mhd_vehicles": ("vozidlá MHD v prevádzke", "MHD: priemerný počet vozidiel v prevádzke", "mhd_BA", "ks", "Priemerný počet vozidiel v službe."),
    "precip_mm": ("zrážky", "Počasie: zrážky [mm/h]", "pocasie_BA", "mm", "Hodinový úhrn zrážok (Open-Meteo)."),
    "precip_3h_mm": ("zrážky za 3 h", "Počasie: zrážky za posledné 3 hodiny [mm]", "pocasie_BA", "mm", "Kĺzavý súčet zrážok za 3 hodiny."),
    "snow_cm": ("sneženie", "Počasie: sneženie [cm/h]", "pocasie_BA", "cm", "Hodinový prírastok snehu."),
    "wind_gust_kmh": ("nárazy vetra", "Počasie: nárazy vetra [km/h]", "pocasie_BA", "km/h", "Maximálne nárazy vetra v 10 m."),
    "temp_c": ("teplota", "Počasie: teplota [°C]", "pocasie_BA", "°C", "Teplota vzduchu v 2 m."),
}
SHORT = {k: v[0] for k, v in DICT.items()}
LABELS = {k: v[1] for k, v in DICT.items()}
UNITS = {k: v[3] for k, v in DICT.items()}
COL2SRC = {k: v[2] for k, v in DICT.items()}
TRAIN_COLS = ["delay_median", "delay_mean_cap180", "delay_share_ge15", "delay_long_median", "delay_os_median",
              "delay_corridor_median", "delay_ba_median", "occ_mean", "occ_share_ge80"]
TRAFFIC_COLS = [c for c, v in DICT.items() if v[2] == "doprava_BA"]
MHD_COLS = [c for c, v in DICT.items() if v[2] == "mhd_BA"]
WEATHER_COLS = [c for c, v in DICT.items() if v[2] == "pocasie_BA"]
WEATHER_CONTROL = ["precip_mm", "wind_gust_kmh", "temp_c", "snow_cm"]
SOURCE_NAMES = {"vlaky_meskania": "Vlaky – meškania", "vlaky_obsadenost": "Vlaky – obsadenosť",
                "doprava_BA": "Doprava BA", "mhd_BA": "MHD BA", "pocasie_BA": "Počasie BA"}
COVERAGE_METRIC = {"vlaky_meskania": "delay_median", "vlaky_obsadenost": "occ_mean", "doprava_BA": "traffic_tt_ratio",
                   "mhd_BA": "mhd_delay_min", "pocasie_BA": "precip_mm"}

LONG_TYPES = {"Ex", "EC", "IC", "RJ", "EN", "R"}
OCC_TRAIN_RE = r"(?:Ex|EC|R|Os|REx|IC|Zr|Sp)\s*(\d{2,5})"

# (X predchadza, Y nasleduje) pre oneskorene vztahy
LAG_PAIRS = [
    ("traffic_tt_ratio", "delay_median"), ("traffic_tt_ratio", "delay_ba_median"),
    ("traffic_slow_pct", "delay_share_ge15"), ("jam_delay_s", "delay_median"),
    ("occ_mean", "delay_corridor_median"), ("traffic_tt_ratio", "mhd_delay_min"),
    ("mhd_delay_min", "delay_median"), ("precip_mm", "traffic_tt_ratio"), ("precip_mm", "delay_median"),
]
LAGS = range(-3, 4)
# dvojice pre velkost efektu a stabilitu
EFFECT_PAIRS = [
    ("traffic_tt_ratio", "delay_median"), ("traffic_tt_ratio", "delay_ba_median"),
    ("traffic_slow_pct", "delay_share_ge15"), ("occ_mean", "delay_corridor_median"),
    ("traffic_tt_ratio", "mhd_delay_min"), ("precip_mm", "traffic_tt_ratio"),
    ("precip_mm", "delay_median"), ("wind_gust_kmh", "delay_median"), ("snow_cm", "traffic_tt_ratio"),
]


# --------------------------------------------------------------------------- git
def fetch_repos(base: Path, update: bool) -> None:
    base.mkdir(parents=True, exist_ok=True)
    for name in REPOS:
        path = base / name
        url = f"https://github.com/{GH_USER}/{name}.git"
        if path.exists():
            if update:
                print(f"[git] pull {name}")
                subprocess.run(["git", "-C", str(path), "pull", "--ff-only"], check=False)
        else:
            print(f"[git] clone {name}")
            subprocess.run(["git", "clone", "--depth", "1", url, str(path)], check=True)


# --------------------------------------------------------------------------- kalendar
def easter(y: int) -> date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    day = ((h + l_ - 7 * m + 114) % 31) + 1
    return date(y, month, day)


def sk_days_off(year: int) -> set:
    """Sviatky, ktore su na Slovensku dnom pracovneho pokoja.
    28. 10., 1. 9. a 17. 11. dnom pokoja nie su; 8. 5. a 15. 9. boli v roku 2026 docasne zrusene."""
    s = {date(year, 1, 1), date(year, 1, 6), date(year, 5, 1), date(year, 7, 5), date(year, 8, 29),
         date(year, 11, 1), date(year, 12, 24), date(year, 12, 25), date(year, 12, 26)}
    e = easter(year)
    s |= {e - timedelta(days=2), e + timedelta(days=1)}
    if year != 2026:
        s |= {date(year, 5, 8), date(year, 9, 15)}
    return s


# --------------------------------------------------------------------------- casy
def local_naive_to_utc(s: pd.Series, tz: str, log: dict, key: str) -> pd.Series:
    """Naivny lokalny cas -> UTC. Nejednoznacne (zmena casu) a neexistujuce hodiny sa vyhodia."""
    loc = s.dt.tz_localize(tz, ambiguous="NaT", nonexistent="NaT")
    log[f"{key}: riadky vyhodené pre zmenu času (DST)"] = int(loc.isna().sum() - s.isna().sum())
    return loc.dt.tz_convert("UTC")


# --------------------------------------------------------------------------- vlaky: meskania
def parse_delay_minutes(text: pd.Series) -> pd.Series:
    """Meskanie v minutach z textu ('+ 81 minut= 1 hod, 21 min.', 'v cieli meskal 8 min.', ...)."""
    s = text.fillna("")
    plus = s.str.extract(r"\+\s*(\d+)\s*min")[0]
    other = s.str.extract(r"(\d+)\s*min")[0]
    out = pd.to_numeric(plus.fillna(other), errors="coerce")
    out[s.str.contains("načas", regex=False)] = 0
    return out


def load_delay_rows(base: Path, tz: str, log: dict) -> pd.DataFrame:
    df = pd.read_csv(base / "idos-meskanie" / "data" / "databaza_meskani.csv", sep=";", encoding="utf-8-sig")
    log["meškania: riadkov v súbore"] = len(df)
    is_agg = df["Vlak"].str.startswith("mešká", na=False) & df["Meskanie_Text"].str.endswith("%", na=False)
    log["meškania: agregované riadky (vyhodené)"] = int(is_agg.sum())
    df = df[~is_agg].copy()
    df["delay_min"] = parse_delay_minutes(df["Meskanie_Text"])
    log["meškania: riadky, kde sa pôvodné Meskanie_Minuty líšilo od textu (opravené)"] = int(
        (df["delay_min"] != pd.to_numeric(df["Meskanie_Minuty"], errors="coerce")).sum())
    df = df.dropna(subset=["delay_min"])
    ts = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["ts_utc"] = local_naive_to_utc(ts, tz, log, "meškania")
    df = df.dropna(subset=["ts_utc"])
    df["hour_utc"] = df["ts_utc"].dt.floor("h")
    tr = df["Vlak"].str.extract(r"^\s*([A-Za-z]+)\s*(\d{1,5})")
    df["typ"], df["cislo"] = tr[0], tr[1]
    df["final"] = df["Meskanie_Text"].str.startswith("v cieli", na=False)
    df["ba"] = df["Stanica_Poloha"].str.contains("Bratislava", na=False)
    log["meškania: použité riadky"] = len(df)
    return df


def _hourly_stat(sub: pd.DataFrame, name: str, min_trains: int) -> pd.Series:
    g = sub.groupby("hour_utc")
    med = g["delay_min"].median()
    n = g["Vlak"].nunique()
    return med[n >= min_trains].rename(name)


def hourly_delays(d: pd.DataFrame, corridor: set) -> pd.DataFrame:
    g = d.groupby("hour_utc")
    n_trains = g["Vlak"].nunique()
    ok = n_trains >= 8
    base = pd.DataFrame({
        "delay_n": g.size(),
        "delay_median": g["delay_min"].median(),
        "delay_mean_cap180": g["delay_min"].apply(lambda x: x.clip(upper=180).mean()),
        "delay_share_ge15": g["delay_min"].apply(lambda x: (x >= 15).mean() * 100),
    })
    base.loc[~ok.reindex(base.index, fill_value=False), ["delay_median", "delay_mean_cap180", "delay_share_ge15"]] = np.nan
    parts = [
        base,
        _hourly_stat(d[d["typ"].isin(LONG_TYPES)], "delay_long_median", 5),
        _hourly_stat(d[~d["typ"].isin(LONG_TYPES)], "delay_os_median", 5),
        _hourly_stat(d[d["cislo"].isin(corridor)], "delay_corridor_median", 3),
        _hourly_stat(d[d["ba"]], "delay_ba_median", 5),
    ]
    return pd.concat(parts, axis=1)


# --------------------------------------------------------------------------- vlaky: obsadenost
def load_occupancy(base: Path, tz: str, log: dict) -> pd.DataFrame:
    df = pd.read_csv(base / "idos-grafy" / "data" / "obsadenost_data.csv", encoding="utf-8-sig")
    log["obsadenosť: riadkov v súbore"] = len(df)
    cap = df.groupby(["vlak", "vozen"])["volne"].transform("max")
    keep = cap >= 10
    df = df[keep].copy()
    df["cap"] = cap[keep]
    df["occ_pct"] = ((df["cap"] - df["volne"]) / df["cap"] * 100).clip(0, 100)
    ts = pd.to_datetime(df["cas"], errors="coerce")
    df["ts_utc"] = local_naive_to_utc(ts, tz, log, "obsadenosť")
    df = df.dropna(subset=["ts_utc"])
    df["hour_utc"] = df["ts_utc"].dt.floor("h")
    df["cislo"] = df["vlak"].str.findall(OCC_TRAIN_RE).str[-1]
    log["obsadenosť: použité riadky"] = len(df)
    return df


def hourly_occupancy(o: pd.DataFrame) -> pd.DataFrame:
    g = o.groupby("hour_utc")["occ_pct"]
    out = pd.DataFrame({"occ_n": g.size(), "occ_mean": g.mean(),
                        "occ_share_ge80": g.apply(lambda x: (x >= 80).mean() * 100)})
    return out[out["occ_n"] >= 5]


# --------------------------------------------------------------------------- vlak x den
def train_day_table(dl: pd.DataFrame, do: pd.DataFrame, days_off: set) -> pd.DataFrame:
    """Spojenie meskania a obsadenosti podla cisla vlaku a dna (relacny join)."""
    nums = set(do["cislo"].dropna())
    d = dl[dl["cislo"].isin(nums)].copy()
    g = d.groupby(["Datum", "cislo"])
    td = pd.DataFrame({"delay_max": g["delay_min"].max().clip(upper=600), "delay_obs": g.size()})
    fin = d[d["final"]].sort_values("ts_utc").groupby(["Datum", "cislo"])["delay_min"].last().rename("delay_final")
    td = td.join(fin)
    last = do.sort_values("ts_utc").groupby(["den", "vlak", "vozen"]).tail(1)
    occ = last.groupby(["den", "cislo"]).agg(occ_last=("occ_pct", "mean"), n_cars=("vozen", "nunique"))
    occ.index.names = ["Datum", "cislo"]
    td = td.join(occ, how="inner").reset_index().rename(columns={"Datum": "date"})
    dt = pd.to_datetime(td["date"])
    td["is_off"] = [int(x.weekday() >= 5 or x.date() in days_off) for x in dt]
    return td


def train_day_correlations(td: pd.DataFrame, min_n: int) -> pd.DataFrame:
    rows = []
    # v ramci vlaku: odchylka od priemeru toho isteho vlaka (a typu dna) - odstrani, ze niektore vlaky su stale
    # plnsie aj presnejsie
    w = td.copy()
    for c in ["occ_last", "delay_max", "delay_final"]:
        w[c] = w[c] - w.groupby(["cislo", "is_off"])[c].transform("mean")
    for y in ["delay_max", "delay_final"]:
        s_ = w[["occ_last", y]].dropna()
        if len(s_) >= min_n and s_["occ_last"].nunique() > 2 and s_[y].nunique() > 2:
            rho, p = stats.spearmanr(s_["occ_last"], s_[y])
        else:
            rho, p = np.nan, np.nan
        rows.append({"skupina": "v rámci toho istého vlaku (odchýlka od jeho priemeru)", "meskanie": y,
                     "n_vlak_den": len(s_), "rho": rho, "p": p})
    for label, sub in [("všetky dni", td), ("pracovné dni", td[td["is_off"] == 0]),
                       ("víkendy a sviatky", td[td["is_off"] == 1])]:
        for y in ["delay_max", "delay_final"]:
            s = sub[["occ_last", y]].dropna()
            if len(s) >= min_n and s["occ_last"].nunique() > 2 and s[y].nunique() > 2:
                rho, p = stats.spearmanr(s["occ_last"], s[y])
            else:
                rho, p = np.nan, np.nan
            rows.append({"skupina": label, "meskanie": y, "n_vlak_den": len(s), "rho": rho, "p": p})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- doprava
def hourly_traffic(base: Path, log: dict) -> pd.DataFrame:
    d = base / "ba-livetraffic" / "data"
    f = pd.read_csv(d / "flow.csv")
    log["doprava: riadkov flow.csv"] = len(f)
    f = f[f["confidence"] >= 0.5].copy()
    f["ts"] = pd.to_datetime(f["ts"], utc=True)
    f["tt_ratio"] = (f["cur_tt"] / f["free_tt"].replace(0, np.nan)).clip(0.5, 5)
    f["speed_ratio"] = (f["cur"] / f["free"].replace(0, np.nan)).clip(0, 1.5)
    f["slow"] = (f["tt_ratio"] >= 1.25).astype(float) * 100
    snap = f.groupby("ts").agg(traffic_tt_ratio=("tt_ratio", "mean"), traffic_speed_ratio=("speed_ratio", "mean"),
                               traffic_slow_pct=("slow", "mean"))
    pts = f.pivot_table(index="ts", columns="point", values="tt_ratio")
    pts.columns = ["tp_" + str(c) for c in pts.columns]
    snap = snap.join(pts)

    inc = pd.read_csv(d / "incidents.csv")
    log["doprava: riadkov incidents.csv"] = len(inc)
    inc["ts"] = pd.to_datetime(inc["ts"], utc=True)
    inc["cat"] = pd.to_numeric(inc["cat"], errors="coerce")
    inc["delay_s"] = pd.to_numeric(inc["delay_s"], errors="coerce").fillna(0)
    inc["length_m"] = pd.to_numeric(inc["length_m"], errors="coerce").fillna(0)
    cnt = inc.groupby(["ts", "cat"]).size().unstack(fill_value=0).reindex(snap.index, fill_value=0)
    jam = inc[inc["cat"] == 6].groupby("ts").agg(jam_delay_s=("delay_s", "sum"), jam_len_m=("length_m", "sum"))
    jam = jam.reindex(snap.index, fill_value=0)
    snap["inc_delay_s"] = inc.groupby("ts")["delay_s"].sum().reindex(snap.index, fill_value=0)
    snap["jam_delay_s"] = jam["jam_delay_s"]
    snap["jam_len_km"] = jam["jam_len_m"] / 1000
    snap["n_jams"] = cnt[6] if 6 in cnt else 0
    snap["n_road_closed"] = cnt[8] if 8 in cnt else 0
    snap["n_lane_closed"] = cnt[7] if 7 in cnt else 0
    snap.index = snap.index.floor("h")
    return snap.groupby(level=0).mean()


# --------------------------------------------------------------------------- MHD
def hourly_mhd(base: Path, tz: str, log: dict) -> pd.DataFrame:
    df = pd.read_csv(base / "mhd-stats" / "stats" / "data" / "daily_hour.csv")
    log["MHD: riadkov v daily_hour.csv"] = len(df)
    ts = pd.to_datetime(df["date"] + " " + df["hour"].astype(str).str.zfill(2) + ":00")
    df["hour_utc"] = local_naive_to_utc(ts, tz, log, "MHD")
    df = df.dropna(subset=["hour_utc"]).set_index("hour_utc")
    return df.rename(columns={"avg_delay_min": "mhd_delay_min", "pct_on_time": "mhd_pct_on_time",
                              "pct_5plus": "mhd_pct_5plus", "vehicles_service_avg": "mhd_vehicles"})[
        ["mhd_delay_min", "mhd_pct_on_time", "mhd_pct_5plus", "mhd_vehicles"]]


# --------------------------------------------------------------------------- pocasie
def parse_openmeteo(js: dict) -> pd.DataFrame:
    h = js["hourly"]
    idx = pd.to_datetime(h["time"], utc=True)
    df = pd.DataFrame({"temp_c": h["temperature_2m"], "precip_mm": h["precipitation"],
                       "snow_cm": h["snowfall"], "wind_gust_kmh": h["wind_gusts_10m"]}, index=idx)
    return df.dropna(how="all")


def _get_json(url: str, params: dict, tries: int = 3) -> dict:
    full = url + "?" + urllib.parse.urlencode(params)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(full, headers={"User-Agent": "analyza/2.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def fetch_weather(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Archiv (ERA5) pre starsie dni + predpoved s past_days pre poslednych ~14 dni (archiv meska par dni)."""
    hourly = "temperature_2m,precipitation,snowfall,wind_gusts_10m"
    base = {"latitude": LAT, "longitude": LON, "hourly": hourly, "timezone": "UTC"}
    today = datetime.now(timezone.utc).date()
    frames = []
    arch_end = min(end.date(), today - timedelta(days=6))
    if start.date() <= arch_end:
        js = _get_json("https://archive-api.open-meteo.com/v1/archive",
                       {**base, "start_date": start.date().isoformat(), "end_date": arch_end.isoformat()})
        frames.append(parse_openmeteo(js))
    if end.date() > arch_end:
        js = _get_json("https://api.open-meteo.com/v1/forecast", {**base, "past_days": 14, "forecast_days": 1})
        frames.append(parse_openmeteo(js))
    out = frames[0]
    for f in frames[1:]:
        out = out.combine_first(f)
    return out.sort_index()


def load_weather(args, start: pd.Timestamp, end: pd.Timestamp, out_dir: Path, log: dict):
    """Vrati (DataFrame alebo None, stav)."""
    cache = out_dir / "weather_ba.csv"
    if args.no_weather:
        return None, "vypnuté (--no-weather)"
    if args.weather_file:
        w = pd.read_csv(args.weather_file)
        w.index = pd.to_datetime(w.pop("time"), utc=True)
        return w, f"zo súboru {args.weather_file}"
    old = None
    if cache.exists():
        old = pd.read_csv(cache)
        old.index = pd.to_datetime(old.pop("time"), utc=True)
    try:
        new = fetch_weather(start, end)
        w = new.combine_first(old) if old is not None else new
        w.index.name = "time"
        w.to_csv(cache, encoding="utf-8")
        return w, "Open-Meteo (archív + predpoveď)"
    except Exception as e:  # noqa: BLE001
        print(f"[pocasie] nepodarilo sa stiahnut: {e}", file=sys.stderr)
        if old is not None:
            return old, "Open-Meteo (z uloženej kópie, sťahovanie zlyhalo)"
        return None, "nedostupné (sťahovanie zlyhalo)"


# --------------------------------------------------------------------------- zjednotenie
def build_unified(parts: list, weather, tz: str, extra_off: set) -> pd.DataFrame:
    uni = pd.concat(parts, axis=1, sort=True)
    if weather is not None:
        uni = uni.join(weather[[c for c in ["temp_c", "precip_mm", "snow_cm", "wind_gust_kmh"] if c in weather]], how="outer")
    full = pd.date_range(uni.index.min(), uni.index.max(), freq="h", tz="UTC")
    uni = uni.reindex(full)
    uni.index.name = "hour_utc"
    if "precip_mm" in uni:
        uni["precip_3h_mm"] = uni["precip_mm"].rolling(3, min_periods=3).sum()
    loc = uni.index.tz_convert(tz)
    years = set(loc.year)
    off = set(extra_off)
    for y in years:
        off |= sk_days_off(y)
    uni.insert(0, "hour_local", loc.strftime("%Y-%m-%d %H:%M"))
    uni.insert(1, "hod", loc.hour)
    uni.insert(2, "weekday", loc.dayofweek)
    uni.insert(3, "is_off", [int(d.weekday() >= 5 or d in off) for d in loc.date])
    uni.insert(4, "week", loc.tz_localize(None).to_period("W").astype(str))
    return uni


# --------------------------------------------------------------------------- statistika
def resid_rhythm(uni: pd.DataFrame, cols) -> pd.DataFrame:
    """Hodnota minus priemer pre danu hodinu dna a typ dna (pracovny / volno), potom minus tyzdenny priemer
    (odstrani pomale zmeny medzi tyzdnami, napr. dlhodobe uzavierky)."""
    keys = [uni["hod"], uni["is_off"]]
    out = {}
    for c in cols:
        if c in uni:
            r = uni[c] - uni.groupby(keys)[c].transform("mean")
            out[c] = r - r.groupby(uni["week"]).transform("mean")
    return pd.DataFrame(out)


def spearman(a: pd.Series, b: pd.Series, min_n: int):
    sub = pd.concat([a, b], axis=1).dropna()
    if len(sub) < min_n or sub.iloc[:, 0].nunique() < 3 or sub.iloc[:, 1].nunique() < 3:
        return len(sub), np.nan, np.nan
    rho, p = stats.spearmanr(sub.iloc[:, 0], sub.iloc[:, 1])
    return len(sub), float(rho), float(p)


def partial_spearman(x: pd.Series, y: pd.Series, W: pd.DataFrame, min_n: int):
    """Spearman po odstraneni linearneho vplyvu pocasia (W) z oboch premennych."""
    sub = pd.concat([x.rename("x"), y.rename("y"), W], axis=1).dropna()
    if len(sub) < min_n:
        return len(sub), np.nan, np.nan
    Wm = sub[list(W.columns)]
    Wm = Wm.loc[:, Wm.std() > 0]
    if Wm.shape[1] == 0:
        return len(sub), np.nan, np.nan
    A = np.column_stack([np.ones(len(sub)), ((Wm - Wm.mean()) / Wm.std()).values])

    def res(v):
        beta, *_ = np.linalg.lstsq(A, v, rcond=None)
        return v - A @ beta

    rx, ry = res(sub["x"].values), res(sub["y"].values)
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return len(sub), np.nan, np.nan
    rho, p = stats.spearmanr(rx, ry)
    return len(sub), float(rho), float(p)


def bh_qvalues(p: pd.Series) -> pd.Series:
    """Benjamini-Hochberg: upravene p-hodnoty pri viacnasobnom testovani."""
    s = p.dropna().sort_values()
    m = len(s)
    if m == 0:
        return p.copy()
    q = (s * m / np.arange(1, m + 1))[::-1].cummin()[::-1].clip(upper=1)
    return q.reindex(p.index)


def cross_correlations(uni: pd.DataFrame, rz: pd.DataFrame, min_n: int) -> pd.DataFrame:
    cols = [c for c in DICT if c in uni.columns and uni[c].notna().any()]
    wc = [c for c in WEATHER_CONTROL if c in rz.columns and rz[c].notna().any()]
    W = rz[wc] if wc else None
    rows = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            if COL2SRC[a] == COL2SRC[b]:
                continue
            n1, r1, p1 = spearman(uni[a], uni[b], min_n)
            n2, r2, p2 = spearman(rz[a], rz[b], min_n)
            if W is not None and "pocasie_BA" not in (COL2SRC[a], COL2SRC[b]):
                n3, r3, p3 = partial_spearman(rz[a], rz[b], W, min_n)
            else:
                n3, r3, p3 = 0, np.nan, np.nan
            rows.append({"a": a, "b": b, "zdroj_a": COL2SRC[a], "zdroj_b": COL2SRC[b],
                         "n_surove": n1, "rho_surove": r1, "p_surove": p1,
                         "n_rytmus": n2, "rho_rytmus": r2, "p_rytmus": p2,
                         "n_pocasie": n3, "rho_pocasie": r3, "p_pocasie": p3})
    res = pd.DataFrame(rows)
    if res.empty:
        return res
    for k in ["surove", "rytmus", "pocasie"]:
        res[f"q_{k}"] = bh_qvalues(res[f"p_{k}"])
    return res


def lag_correlations(uni: pd.DataFrame, rz: pd.DataFrame, min_n: int) -> pd.DataFrame:
    rows = []
    for x, y in LAG_PAIRS:
        if x not in uni or y not in uni:
            continue
        for lag in LAGS:
            n1, r1, p1 = spearman(uni[x].shift(lag), uni[y], min_n)
            n2, r2, p2 = spearman(rz[x].shift(lag), rz[y], min_n)
            rows.append({"x_predchadza": x, "y_nasleduje": y, "lag_hodin": lag, "n_surove": n1, "rho_surove": r1,
                         "p_surove": p1, "n_rytmus": n2, "rho_rytmus": r2, "p_rytmus": p2})
    return pd.DataFrame(rows)


def effect_sizes(rz: pd.DataFrame, min_group: int = 20, n_boot: int = 2000, seed: int = 42) -> pd.DataFrame:
    """Horny vs. spodny stvrtok X (po odstraneni rytmu): rozdiel priemerov Y + 95 % bootstrap interval."""
    rng = np.random.default_rng(seed)
    rows = []
    for x, y in EFFECT_PAIRS:
        if x not in rz or y not in rz:
            continue
        sub = pd.concat([rz[x].rename("x"), rz[y].rename("y")], axis=1).dropna()
        if len(sub) < 3 * min_group:
            continue
        q25, q75 = sub["x"].quantile(0.25), sub["x"].quantile(0.75)
        if q75 <= q25:
            continue
        hi, lo = sub.loc[sub["x"] >= q75, "y"].values, sub.loc[sub["x"] <= q25, "y"].values
        if len(hi) < min_group or len(lo) < min_group:
            continue
        diff = hi.mean() - lo.mean()
        bh = rng.choice(hi, (n_boot, len(hi))).mean(axis=1)
        bl = rng.choice(lo, (n_boot, len(lo))).mean(axis=1)
        ci = np.percentile(bh - bl, [2.5, 97.5])
        rows.append({"x": x, "y": y, "n_hore": len(hi), "n_dole": len(lo), "rozdiel": diff,
                     "ci_dolna": ci[0], "ci_horna": ci[1], "jednotka_y": UNITS[y],
                     "preukazne": bool(ci[0] > 0 or ci[1] < 0)})
    return pd.DataFrame(rows)


def weekly_stability(uni: pd.DataFrame, rz: pd.DataFrame, tz: str, min_n: int = 24) -> pd.DataFrame:
    wk = uni.index.tz_convert(tz).tz_localize(None).to_period("W").astype(str)
    rows = []
    for x, y in EFFECT_PAIRS:
        if x not in rz or y not in rz:
            continue
        sub = pd.concat([rz[x].rename("x"), rz[y].rename("y"), pd.Series(wk, index=uni.index, name="w")], axis=1).dropna()
        for w, g in sub.groupby("w"):
            n, rho, p = spearman(g["x"], g["y"], min_n)
            if not np.isnan(rho):
                rows.append({"x": x, "y": y, "tyzden": w, "n": n, "rho": rho})
    return pd.DataFrame(rows)


def spatial_correlations(uni: pd.DataFrame, rz: pd.DataFrame, min_n: int) -> pd.DataFrame:
    tp = [c for c in uni.columns if c.startswith("tp_")]
    rzp = resid_rhythm(uni, tp)
    rows = []
    for p_ in tp:
        for t in ["delay_median", "delay_ba_median", "mhd_delay_min"]:
            if t not in rz:
                continue
            n, rho, pv = spearman(rzp[p_], rz[t], min_n)
            rows.append({"bod": p_[3:], "cieľ": t, "n": n, "rho_rytmus": rho, "p": pv})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- pokrytie
def coverage(uni: pd.DataFrame, tz: str):
    rows, gaps = {}, []
    end = uni.index.max()
    for src, col in COVERAGE_METRIC.items():
        if col not in uni or not uni[col].notna().any():
            continue
        valid = uni[col].notna()
        days = pd.Series(valid.values.astype(int), index=uni.index.tz_convert(tz).tz_localize(None)).groupby(
            lambda t: t.date()).sum()
        rows[src] = days
        idx = uni.index[valid]
        d = idx.to_series().diff()
        for t, dt in d[d > pd.Timedelta(hours=12)].items():
            gaps.append({"zdroj": src, "od": (t - dt + pd.Timedelta(hours=1)).tz_convert(tz), "do": t.tz_convert(tz),
                         "hodin": int(dt / pd.Timedelta(hours=1)) - 1})
        tail = (end - idx.max()) / pd.Timedelta(hours=1)
        if tail > 12:
            gaps.append({"zdroj": src, "od": (idx.max() + pd.Timedelta(hours=1)).tz_convert(tz),
                         "do": end.tz_convert(tz), "hodin": int(tail), "koniec": True})
    g = pd.DataFrame(gaps)
    if not g.empty:
        g["koniec"] = g["koniec"].fillna(False).astype(bool) if "koniec" in g else False
    return pd.DataFrame(rows).fillna(0).T, g


# --------------------------------------------------------------------------- grafy
def _lookup(res: pd.DataFrame, rho_col: str, q_col: str, n_col: str = "n_rytmus") -> dict:
    d = {}
    for r in res.itertuples(index=False):
        v = (getattr(r, rho_col), getattr(r, q_col), getattr(r, n_col))
        d[(r.a, r.b)] = v
        d[(r.b, r.a)] = v
    return d


def plot_heat(res, rows_cols, col_cols, rho_col, q_col, n_col, min_n, title, path) -> bool:
    if res.empty:
        return False
    lk = _lookup(res, rho_col, q_col, n_col)
    rows_cols = [c for c in rows_cols if any((c, o) in lk for o in col_cols)]
    col_cols = [c for c in col_cols if any((r, c) in lk for r in rows_cols)]
    if not rows_cols or not col_cols:
        return False
    M = np.full((len(rows_cols), len(col_cols)), np.nan)
    Q = np.full_like(M, np.nan)
    LOW = np.zeros_like(M, dtype=bool)
    for i, r in enumerate(rows_cols):
        for j, c in enumerate(col_cols):
            if (r, c) in lk:
                rho, q, n = lk[(r, c)]
                if n < min_n:  # malo spolocnych hodin: bunka sa nefarbi
                    LOW[i, j] = not np.isnan(rho)
                else:
                    M[i, j], Q[i, j] = rho, q
    if np.isnan(M).all():
        return False
    fig, ax = plt.subplots(figsize=(2.2 + 0.85 * len(col_cols), 1.8 + 0.5 * len(rows_cols)))
    im = ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.grid(False)
    ax.set_xticks(range(len(col_cols)), [SHORT[c] for c in col_cols], rotation=55, ha="right", fontsize=9)
    ax.set_yticks(range(len(rows_cols)), [SHORT[c] for c in rows_cols], fontsize=9)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if LOW[i, j]:
                ax.text(j, i, f"n < {min_n}", ha="center", va="center", fontsize=6.5, color="#888888")
            elif not np.isnan(M[i, j]):
                star = "*" if (not np.isnan(Q[i, j]) and Q[i, j] < 0.05) else ""
                ax.text(j, i, f"{M[i, j]:.2f}{star}", ha="center", va="center", fontsize=8,
                        color="white" if abs(M[i, j]) > 0.6 else "black")
    ax.set_title(title + f"\n* = q < 0,05 po oprave na viacnásobné testovanie; „n < {min_n}“ = málo spoločných hodín", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Spearmanovo ρ")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return True


def plot_typical_day(uni: pd.DataFrame, path: Path) -> bool:
    metrics = [c for c in ["delay_median", "delay_share_ge15", "occ_mean", "traffic_tt_ratio", "mhd_delay_min",
                           "precip_mm"] if c in uni and uni[c].notna().sum() > 24]
    if not metrics:
        return False
    ncol = 3
    nrow = int(np.ceil(len(metrics) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(12, 2.8 * nrow), squeeze=False)
    for ax, c in zip(axes.flat, metrics):
        for off, lab, col in [(0, "pracovný deň", COLOR_WORKDAY), (1, "víkend / sviatok", COLOR_OFFDAY)]:
            m = uni[uni["is_off"] == off].groupby("hod")[c].mean()
            if m.notna().any():
                ax.plot(m.index, m.values, "o-", ms=3, lw=1.6, label=lab, color=col)
                ax.fill_between(m.index, m.values, alpha=0.08, color=col)
        ax.set_title(LABELS[c], fontsize=9)
        ax.set_xlabel("hodina dňa (miestny čas)", fontsize=8)
        ax.grid(axis="y")
    for ax in list(axes.flat)[len(metrics):]:
        ax.axis("off")
    axes.flat[0].legend(fontsize=8)
    fig.suptitle("Typický deň: priemer podľa hodiny", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return True


def plot_coverage(cov: pd.DataFrame, path: Path) -> bool:
    if cov.empty:
        return False
    fig, ax = plt.subplots(figsize=(12, 0.7 * len(cov) + 1.5))
    im = ax.imshow(cov.values, aspect="auto", cmap="Greens", vmin=0, vmax=24)
    ax.grid(False)
    ax.set_yticks(range(len(cov)), [SOURCE_NAMES.get(i, i) for i in cov.index], fontsize=9)
    step = max(1, cov.shape[1] // 12)
    ax.set_xticks(range(0, cov.shape[1], step), [str(d)[5:] for d in cov.columns[::step]], rotation=45, fontsize=8)
    ax.set_title("Pokrytie dát: hodiny s dátami za deň (0–24)", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.8, label="hodín")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return True


def plot_timeseries(uni: pd.DataFrame, path: Path) -> bool:
    cols = [c for c in ["delay_median", "occ_mean", "traffic_tt_ratio", "mhd_delay_min", "precip_mm"]
            if c in uni and uni[c].notna().any()]
    if not cols:
        return False
    fig, axes = plt.subplots(len(cols), 1, figsize=(12, 2.0 * len(cols)), sharex=True)
    axes = np.atleast_1d(axes)
    x = uni.index.tz_convert(None)
    for ax, c in zip(axes, cols):
        ax.plot(x, uni[c].values, ".-", lw=0.7, ms=2.5)
        ax.set_ylabel(SHORT[c], fontsize=8)
        ax.grid(axis="y")
    fig.suptitle("Hodinové rady (čas v UTC)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return True


def plot_grid_map(uni: pd.DataFrame, rz: pd.DataFrame, spat: pd.DataFrame, path: Path) -> bool:
    tp = [c for c in uni.columns if c.startswith("tp_")]
    if not tp:
        return False
    panels = [("Priemerný čas prejazdu ÷ voľný", {c[3:]: uni[c].mean() for c in tp}, "YlOrRd", None)]
    for t in ["delay_median", "delay_ba_median"]:
        s = spat[spat["cieľ"] == t] if not spat.empty else spat
        if len(s) and s["rho_rytmus"].notna().any():
            panels.append((f"ρ s: {SHORT[t]}", dict(zip(s["bod"], s["rho_rytmus"])), "RdBu_r", (-0.5, 0.5)))
    fig, axes = plt.subplots(1, len(panels), figsize=(4.2 * len(panels), 4.2), squeeze=False)
    for ax, (title, vals, cmap, lim) in zip(axes[0], panels):
        M = np.full((3, 3), np.nan)
        for k, v in vals.items():
            r, c = (int(z) for z in k.split("-"))
            M[r, c] = v
        im = ax.imshow(M, origin="lower", cmap=cmap, vmin=None if lim is None else lim[0],
                       vmax=None if lim is None else lim[1])
        ax.grid(False)
        for r in range(3):
            for c in range(3):
                if not np.isnan(M[r, c]):
                    ax.text(c, r, f"{M[r, c]:.2f}", ha="center", va="center", fontsize=10)
        ax.set_xticks(range(3), ["západ", "stred", "východ"])
        ax.set_yticks(range(3), ["juh", "stred", "sever"])
        ax.set_title(title, fontsize=9)
        fig.colorbar(im, ax=ax, shrink=0.75)
    fig.suptitle("Doprava v Bratislave: 9 bodov mriežky (po odstránení denného rytmu a týždenného trendu)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return True


def plot_train_day(td: pd.DataFrame, path: Path) -> bool:
    s = td.dropna(subset=["occ_last", "delay_max"])
    if len(s) < 10:
        return False
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for off, lab, col in [(0, "pracovný deň", COLOR_WORKDAY), (1, "víkend / sviatok", COLOR_OFFDAY)]:
        g = s[s["is_off"] == off]
        ax.scatter(g["occ_last"], g["delay_max"].clip(upper=240), s=18, alpha=0.6, label=lab, color=col)
    ax.set_xlabel("obsadenosť vozňov krátko pred odchodom [%]")
    ax.set_ylabel("najväčšie meškanie vlaku v ten deň [min, max 240]")
    ax.set_title(f"Vlak × deň: obsadenosť vs. meškanie (n = {len(s)})", fontsize=10)
    ax.grid(axis="y")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return True


# --------------------------------------------------------------------------- texty
def fmt(x, nd=2):
    if x is None or pd.isna(x):
        return "–"
    if abs(x) < 0.5 * 10 ** (-nd):
        x = 0.0
    return f"{x:.{nd}f}".replace(".", ",")


def findings(uni, eff, tdc, cov_hours, weather_status) -> list:
    L = []
    if not eff.empty:
        for r in eff.itertuples():
            ci = f"[{fmt(r.ci_dolna)}; {fmt(r.ci_horna)}]"
            txt = (f"V hodinách, keď je „{SHORT[r.x]}“ vo svojej hornej štvrtine (oproti dolnej, vzhľadom na obvyklú "
                   f"hodinu dňa, typ dňa a týždeň), je „{SHORT[r.y]}“ v priemere o {fmt(abs(r.rozdiel))} {r.jednotka_y} "
                   f"{'vyššie' if r.rozdiel >= 0 else 'nižšie'} (95 % interval {ci}, n = {r.n_hore} / {r.n_dole} hodín).")
            L.append(("**Preukázateľné:** " if r.preukazne else "Nepreukázané: ") + txt)
    occ_hourly = (not eff.empty) and bool(((eff["x"] == "occ_mean") & eff["preukazne"]).any())
    if tdc is not None and not tdc.empty:
        r = tdc[(tdc["skupina"] == "všetky dni") & (tdc["meskanie"] == "delay_max")]
        if len(r) and not pd.isna(r.iloc[0]["rho"]):
            r = r.iloc[0]
            L.append(f"Vlak × deň (n = {int(r.n_vlak_den)}): obsadenosť pred odchodom a najväčšie meškanie vlaku majú "
                     f"Spearmanovo ρ = {fmt(r.rho)} (p = {fmt(r.p, 3)}).")
        w = tdc[(tdc["skupina"].str.startswith("v rámci")) & (tdc["meskanie"] == "delay_final")]
        if len(w) and not pd.isna(w.iloc[0]["rho"]):
            w = w.iloc[0]
            L.append(f"Vlak × deň, v rámci toho istého vlaku (n = {int(w.n_vlak_den)}): keď je vlak plnší než jeho obvyklá "
                     f"obsadenosť, meškanie v cieli má ρ = {fmt(w.rho)} (p = {fmt(w.p, 3)}).")
            if occ_hourly and not pd.isna(w.p) and w.p > 0.05:
                L.append("Pozor: hodinový vzťah obsadenosti a meškania vlakov z grafov zrejme vyplýva zo zloženia vlakov "
                         "(niektoré vlaky sú stále plnšie aj presnejšie); v rámci toho istého vlaku zmizne.")
    L.append(f"Hodín, kde sú naraz vlaky, obsadenosť aj doprava: {cov_hours}. Počasie: {weather_status}.")
    return L


def write_outputs(out, uni, res, lags, eff, weekly, spat, td, tdc, cov, gaps, log, tz, args, weather_status):
    full_ok = [c for c in ["delay_median", "occ_mean", "traffic_tt_ratio"] if c in uni]
    cov_hours = int(uni[full_ok].notna().all(axis=1).sum()) if full_ok else 0
    days = len(set(uni.index.tz_convert(tz).date))
    L = ["# Zjednotené dáta a vzťahy medzi nimi", ""]

    # --- zistenia
    fl = findings(uni, eff, tdc, cov_hours, weather_status)
    L += ["## Zistenia", ""] + [f"- {x}" for x in fl]
    L += ["", "_Interval, ktorý neobsahuje nulu, znamená preukázateľný rozdiel; inak sa o vzťahu nedá povedať nič "
          "spoľahlivé. Ide o prieskumné zistenia, nie o príčinnosť._", ""]
    (out / "zistenia.md").write_text("\n".join(f"- {x}" for x in fl) + "\n", encoding="utf-8")

    # --- pokrytie
    L += ["## Pokrytie dát", "", "| Zdroj | od | do | hodín s dátami |", "|---|---|---|---|"]
    for src, col in COVERAGE_METRIC.items():
        if col in uni and uni[col].notna().any():
            idx = uni.index[uni[col].notna()].tz_convert(tz)
            L.append(f"| {SOURCE_NAMES[src]} | {idx.min():%Y-%m-%d %H:%M} | {idx.max():%Y-%m-%d %H:%M} | {len(idx)} |")
    L += ["", f"Hodín, kde sú naraz vlaky (meškania), obsadenosť aj doprava: **{cov_hours}**.", ""]
    if not gaps.empty:
        L += ["### Medzery v zbere dát (viac ako 12 hodín)", "", "| Zdroj | od | do | hodín | poznámka |", "|---|---|---|---|---|"]
        for g in gaps.sort_values("hodin", ascending=False).head(14).itertuples():
            note = ""
            if bool(getattr(g, "koniec", False)) and g.hodin > 48:
                note = "dáta končia – skontroluj, či zberač beží a výsledky sa ukladajú do repozitára"
            L.append(f"| {SOURCE_NAMES[g.zdroj]} | {g.od:%Y-%m-%d %H:%M} | {g.do:%Y-%m-%d %H:%M} | {g.hodin} | {note} |")
        L.append("")

    L += ["## Čistenie dát", ""] + [f"- {k}: {v}" for k, v in log.items()] + [f"- počasie: {weather_status}", ""]

    # --- najsilnejsie vztahy
    L += ["## Najsilnejšie vzťahy medzi zdrojmi", "",
          f"Zoradené podľa |ρ| **po odstránení denného rytmu a týždenného trendu** (hodnota mínus priemer pre danú hodinu "
          f"a typ dňa – pracovný/víkend/sviatok – a mínus priemer príslušného týždňa; to vyradí pomalé zmeny, napr. "
          f"dlhodobé uzávierky). Zobrazené sú dvojice s aspoň {args.min_n_report} spoločnými hodinami. "
          "Stĺpec „bez počasia“ navyše odstraňuje lineárny vplyv zrážok, vetra, teploty a snehu.", ""]
    if res.empty:
        L.append("_Žiadne dvojice._")
    else:
        t = res[(res["n_rytmus"] >= args.min_n_report) & res["rho_rytmus"].notna()].copy()
        t = t.reindex(t["rho_rytmus"].abs().sort_values(ascending=False).index).head(18)
        L += ["| A | B | n | ρ surové | ρ bez rytmu a trendu | q | ρ bez počasia | q |", "|---|---|---|---|---|---|---|---|"]
        for r in t.itertuples():
            L.append(f"| {SHORT[r.a]} | {SHORT[r.b]} | {r.n_rytmus} | {fmt(r.rho_surove)} | {fmt(r.rho_rytmus)} | "
                     f"{fmt(r.q_rytmus, 3)} | {fmt(r.rho_pocasie)} | {fmt(r.q_pocasie, 3)} |")
        small = res[(res["n_rytmus"] < args.min_n_report) & (res["n_rytmus"] >= args.min_n)]
        if len(small):
            srcs = sorted(set(small["zdroj_a"]) | set(small["zdroj_b"]))
            L += ["", f"Dvojice s menej než {args.min_n_report} spoločnými hodinami ({len(small)} dvojíc, zdroje: "
                  f"{', '.join(SOURCE_NAMES[s] for s in srcs)}) nie sú v tabuľke; nájdeš ich v `korelacie.csv`."]

    # --- efekty
    L += ["", "## Veľkosť efektu", "",
          "Rozdiel priemeru Y medzi hodinami s najvyššou a najnižšou štvrtinou X (po odstránení denného rytmu a týždenného trendu), "
          "s 95 % bootstrap intervalom.", ""]
    if eff.empty:
        L.append("_Nedostatok spoločných hodín._")
    else:
        L += ["| X | Y | rozdiel | 95 % interval | n hore / dole | preukázateľné |", "|---|---|---|---|---|---|"]
        for r in eff.itertuples():
            L.append(f"| {SHORT[r.x]} | {SHORT[r.y]} | {fmt(r.rozdiel)} {r.jednotka_y} | [{fmt(r.ci_dolna)}; {fmt(r.ci_horna)}] | "
                     f"{r.n_hore} / {r.n_dole} | {'áno' if r.preukazne else 'nie'} |")

    # --- stabilita
    L += ["", "## Stabilita v čase", "", "Spearmanovo ρ po týždňoch (po odstránení denného rytmu a týždenného trendu; týždne s aspoň 24 hodinami).", ""]
    if weekly.empty:
        L.append("_Nedostatok dát._")
    else:
        L += ["| X | Y | týždňov | medián ρ | rozsah ρ | týždne s kladným ρ |", "|---|---|---|---|---|---|"]
        for (x, y), g in weekly.groupby(["x", "y"], sort=False):
            if len(g) < 3:
                continue
            L.append(f"| {SHORT[x]} | {SHORT[y]} | {len(g)} | {fmt(g.rho.median())} | "
                     f"{fmt(g.rho.min())} až {fmt(g.rho.max())} | {int((g.rho > 0).sum())} z {len(g)} |")

    # --- vlak x den
    L += ["", "## Vlak × deň: obsadenosť a meškanie podľa čísla vlaku", ""]
    if td is None or td.empty:
        L.append("_Žiadne spoločné vlaky._")
    else:
        L += [f"Spojenie podľa čísla vlaku a dňa: {len(td)} dvojíc vlak × deň, {td['cislo'].nunique()} vlakov.", "",
              "| Skupina | Meškanie | n | ρ | p |", "|---|---|---|---|---|"]
        for r in tdc.itertuples():
            L.append(f"| {r.skupina} | {'najväčšie' if r.meskanie == 'delay_max' else 'v cieli'} | {r.n_vlak_den} | {fmt(r.rho)} | {fmt(r.p, 3)} |")

    # --- lag
    L += ["", "## Oneskorené vzťahy (lag)", "",
          "Kladný lag = hodnota X spred *lag* hodín sa porovnáva s Y teraz. Zobrazený je lag s najväčším |ρ| (bez rytmu a trendu).", "",
          "| X predchádza | Y nasleduje | lag [h] | n | ρ bez rytmu a trendu | ρ surové | spoľahlivosť |", "|---|---|---|---|---|---|---|"]
    for (x, y), g in lags.groupby(["x_predchadza", "y_nasleduje"], sort=False):
        g = g.dropna(subset=["rho_rytmus"])
        if g.empty:
            L.append(f"| {SHORT[x]} | {SHORT[y]} | málo dát | | | | |")
            continue
        b = g.loc[g["rho_rytmus"].abs().idxmax()]
        rel = "nízka (n < 100)" if b.n_rytmus < args.min_n_report else "bežná"
        L.append(f"| {SHORT[x]} | {SHORT[y]} | {int(b.lag_hodin)} | {int(b.n_rytmus)} | {fmt(b.rho_rytmus)} | {fmt(b.rho_surove)} | {rel} |")

    L += ["", "## Na čo si dať pozor", "",
          "- Korelácia nie je príčinnosť; spoločný vplyv majú hodina dňa, deň v týždni, sviatky a počasie. Hodina dňa, typ dňa a týždenný trend sú odstránené v „bez rytmu a trendu“, počasie v „bez počasia“.",
          "- Pri veľa porovnaniach vzniknú niektoré silné vzťahy náhodou, preto sú uvedené q-hodnoty (Benjamini–Hochberg).",
          "- Meškania vlakov sú len vzorka vlakov sledovaných zberačom. Hodinové mediány ovplyvňuje, ktoré vlaky sa práve sledovali; preto sú aj samostatné rady pre diaľkové, regionálne a bratislavské pozorovania a pre vlaky z grafov obsadenosti.",
          "- Obsadenosť je odvodená: kapacita vozňa = najväčší počet voľných miest, aký sa kedy videl; ide o stav rezervácií v čase zberu pre budúci odchod.",
          f"- Čas v `databaza_meskani.csv`, `obsadenost_data.csv` a `daily_hour.csv` sa berie ako lokálny ({tz}); `flow.csv`, `incidents.csv` a počasie sú v UTC.",
          "- Dni voľna: víkendy a sviatky, ktoré sú dňom pracovného pokoja. Roku 2026 nie sú dňom pokoja 28. 10., 1. 9., 17. 11., 8. 5. ani 15. 9. Školské prázdniny sa neberú do úvahy, ak ich nezadáš cez `--volne-dni`.",
          "- Hodiny okolo zmeny času (25. 10. 2026) sa nejednoznačne prevádzajú a vyraďujú sa."]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return cov_hours, days


# --------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repos-dir", default="repos")
    ap.add_argument("--out", default="vystup")
    ap.add_argument("--tz", default="Europe/Bratislava")
    ap.add_argument("--min-n", type=int, default=24, help="minimum spolocnych hodin pre vypocet korelacie")
    ap.add_argument("--min-n-report", type=int, default=100, help="minimum spolocnych hodin pre tabulku v reporte")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--no-weather", action="store_true")
    ap.add_argument("--weather-file", default=None)
    ap.add_argument("--volne-dni", default="", help="dalsie dni volna, napr. 2026-10-29,2026-10-30")
    args = ap.parse_args()

    base, out = Path(args.repos_dir), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if not args.no_fetch:
        fetch_repos(base, update=True)
    extra_off = {date.fromisoformat(x.strip()) for x in args.volne_dni.split(",") if x.strip()}

    log: dict = {}
    dl = load_delay_rows(base, args.tz, log)
    do = load_occupancy(base, args.tz, log)
    corridor = set(do["cislo"].dropna())
    parts = [hourly_delays(dl, corridor), hourly_occupancy(do), hourly_traffic(base, log), hourly_mhd(base, args.tz, log)]
    start = min(p.index.min() for p in parts)
    end = max(p.index.max() for p in parts)
    weather, weather_status = load_weather(args, start, end, out, log)
    uni = build_unified(parts, weather, args.tz, extra_off)
    uni.to_csv(out / "zjednotene_hodinove.csv", encoding="utf-8-sig")

    metric_cols = [c for c in DICT if c in uni.columns and uni[c].notna().any()]
    rz = resid_rhythm(uni, metric_cols)
    res = cross_correlations(uni, rz, args.min_n)
    res.to_csv(out / "korelacie.csv", index=False, encoding="utf-8-sig")
    lags = lag_correlations(uni, rz, args.min_n)
    lags.to_csv(out / "korelacie_lag.csv", index=False, encoding="utf-8-sig")
    eff = effect_sizes(rz)
    eff.to_csv(out / "velkost_efektu.csv", index=False, encoding="utf-8-sig")
    weekly = weekly_stability(uni, rz, args.tz)
    weekly.to_csv(out / "stabilita_tyzdne.csv", index=False, encoding="utf-8-sig")
    spat = spatial_correlations(uni, rz, args.min_n)
    spat.to_csv(out / "korelacie_body.csv", index=False, encoding="utf-8-sig")
    td = train_day_table(dl, do, set().union(*[sk_days_off(y) for y in range(2026, 2028)]) | extra_off)
    td.to_csv(out / "vlaky_den.csv", index=False, encoding="utf-8-sig")
    tdc = train_day_correlations(td, args.min_n)
    tdc.to_csv(out / "vlaky_den_korelacie.csv", index=False, encoding="utf-8-sig")
    cov, gaps = coverage(uni, args.tz)

    # grafy
    train_rows = [c for c in TRAIN_COLS if c in uni]
    other_cols = [c for c in TRAFFIC_COLS + MHD_COLS + WEATHER_COLS if c in uni]
    made = {
        "korelacie_vlaky.png": plot_heat(res, train_rows, other_cols, "rho_rytmus", "q_rytmus", "n_rytmus", args.min_n_report,
                                         "Vlaky vs. doprava, MHD a počasie (bez denného rytmu a týždenného trendu)", out / "korelacie_vlaky.png"),
        "korelacie_vlaky_surove.png": plot_heat(res, train_rows, other_cols, "rho_surove", "q_surove", "n_surove", args.min_n_report,
                                                "Vlaky vs. doprava, MHD a počasie (surové)", out / "korelacie_vlaky_surove.png"),
        "korelacie_pocasie.png": plot_heat(res, [c for c in TRAFFIC_COLS + MHD_COLS if c in uni],
                                           [c for c in WEATHER_COLS if c in uni], "rho_rytmus", "q_rytmus", "n_rytmus", args.min_n_report,
                                           "Doprava a MHD vs. počasie (bez denného rytmu a týždenného trendu)", out / "korelacie_pocasie.png"),
        "typicky_den.png": plot_typical_day(uni, out / "typicky_den.png"),
        "pokrytie.png": plot_coverage(cov, out / "pokrytie.png"),
        "casove_rady.png": plot_timeseries(uni, out / "casove_rady.png"),
        "mapa_bodov.png": plot_grid_map(uni, rz, spat, out / "mapa_bodov.png"),
        "vlaky_den.png": plot_train_day(td, out / "vlaky_den.png"),
    }
    for name, ok in made.items():
        if not ok and (out / name).exists():
            (out / name).unlink()  # zastarany graf, ktory sa teraz neda vytvorit
    for old in ["korelacie_bez_periodicity.png", "korelacie_surove.png"]:  # subory z prvej verzie
        if (out / old).exists():
            (out / old).unlink()

    cov_hours, days = write_outputs(out, uni, res, lags, eff, weekly, spat, td, tdc, cov, gaps, log, args.tz, args,
                                    weather_status)

    # slovnik stlpcov
    pd.DataFrame([{"stlpec": k, "nazov": v[1], "zdroj": SOURCE_NAMES[v[2]], "jednotka": v[3], "popis": v[4]}
                  for k, v in DICT.items()]).to_csv(out / "slovnik_stlpcov.csv", index=False, encoding="utf-8-sig")
    meta = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "data_from_utc": str(uni.index.min()), "data_to_utc": str(uni.index.max()), "hours_total": int(len(uni)),
            "days": days, "hours_with_trains_occupancy_traffic": cov_hours, "weather": weather_status,
            "charts": [k for k, v in made.items() if v]}
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nHotovo. Výstup je v: {out.resolve()}")
    print((out / "report.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
