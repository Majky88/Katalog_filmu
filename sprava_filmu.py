"""Správa filmů: model, načítání souborů, obohacení z TMDb, zobrazení a export.

- Třída `Film` (rok jako str kvůli jednoduchosti).
- Načtení videosouborů ze složky a základní očištění názvů.
- Obohacení metadat z TMDb (název, rok, popis).
- Katalog je udržovaný trvale seřazený podle názvu (A→Z).
- Zobrazení katalogu v tabulce (tabulate), export do CSV/JSON.
"""

import csv
import json
import textwrap
from pathlib import Path

from tabulate import tabulate  # třetí strana
from api import ziskat_data_z_tmdb  # mistni uložení


# Přípony videosouborů, které budeme brát jako filmy.
PRIPONY = [".avi", ".mkv", ".mp4", ".mov"]


class Film:
    """Jednoduchý model filmu uchovávaný v paměti."""

    def __init__(
        self,
        nazev: str,
        rok: str = "",
        popis: str = "",
        soubor: str = "",
        cesta: str = "",
    ) -> None:
        self.nazev = nazev
        self.rok = rok
        self.popis = popis
        self.soubor = soubor
        self.cesta = cesta

    def __str__(self) -> str:
        return f"{self.nazev} ({self.rok})"

    def to_dict(self) -> dict[str, str]:
        """Exportní podoba pro CSV/JSON."""
        return {
            "nazev": self.nazev,
            "rok": self.rok,
            "popis": self.popis,
            "soubor": self.soubor,
            "cesta": self.cesta,
        }


# ---- Pomocné funkce -------------------------------------------------------


def serad_katalog(seznam_filmu: list[Film]) -> None:
    """Seřadí seznam filmů podle názvu"""
    seznam_filmu.sort(key=lambda f: f.nazev.lower())


# ---- Uživatelské rozhraní (textové menu) ---------------------------------


def zobrazeni_menu() -> None:
    """Vypíše hlavní textové menu aplikace."""
    print(
        """
-------------------------------
-------- 🎬 Katalog filmů ------
-------------------------------
1) Načíst složku s filmy
2) Obohatit filmy z TMDb (název, rok, popis)
3) Zobrazit katalog
4) Export do CSV (běžný uživatel)
5) Export do JSON (pokročilý uživatel)
6) Přidat film ručně
7) Upravit film
8) Smazat film
9) Konec
"""
    )


# ---- Logika práce s daty --------------------------------------------------


def _ocistit_nazev(soubor: Path) -> str:
    """Z názvu souboru odstraní běžné značky a oddělovače."""
    nazev = soubor.stem
    znacky = [
        "1080p",
        "720p",
        "hdrip",
        "bluray",
        "web-dl",
        "rip",
        "CZ",
        "Sk",
        "cz",
        "sk",
    ]
    for z in znacky:
        nazev = nazev.replace(z, "")
    nazev = nazev.replace(".", " ").replace("_", " ")
    return nazev.strip()


def nacti_a_ocisti_soubory(cesta_ke_slozce: str) -> list[Film]:
    """Rekurzivně načte videosoubory a vytvoří položky `Film` (seřazené A→Z)."""
    slozka = Path(cesta_ke_slozce).expanduser()
    if not slozka.exists():
        print("Složka neexistuje.")
        return []

    vysledek: list[Film] = []
    for soubor in slozka.rglob("*"):
        if soubor.is_file() and soubor.suffix.lower() in PRIPONY:
            if soubor.name.startswith("."):
                # skryté/pomocné soubory přeskočíme
                continue
            vysledek.append(
                Film(
                    nazev=_ocistit_nazev(soubor),
                    soubor=str(soubor),
                    cesta=str(soubor.parent),
                )
            )

    if not vysledek:
        print("Nenalezeny žádné videosoubory.\n")
        return []

    # Udržujeme katalog trvale seřazený
    serad_katalog(vysledek)
    return vysledek


def obohatit_metadata(seznam_filmu: list[Film]) -> None:
    """Doplní název/rok/popis z TMDb (bere první nejrelevantnější výsledek)."""
    if not seznam_filmu:
        print("Katalog je prázdný.\n")
        return

    uspesne = 0
    for film in seznam_filmu:
        data = ziskat_data_z_tmdb(film.nazev)
        if data:
            # `api.py` vrací {"nazev": str, "rok": str, "popis": str}
            film.nazev = data.get("nazev", film.nazev)
            film.rok = data.get("rok", "")
            film.popis = data.get("popis", "")
            uspesne += 1
            print(f"{film.nazev} ({film.rok or '—'})")
        else:
            print(f"Nenalezeno v TMDb: {film.nazev}")

    # Po změnách názvů katalog znovu seřadíme.
    serad_katalog(seznam_filmu)
    print(f"Obohaceno: {uspesne}/{len(seznam_filmu)}\n")


def zobraz_katalog(seznam_filmu: list[Film]) -> None:
    """Vytiskne přehlednou tabulku filmů do konzole (v aktuálním pořadí)."""
    if not seznam_filmu:
        print("Katalog je prázdný.\n")
        return

    tabulka: list[list[str]] = []
    for i, film in enumerate(seznam_filmu, start=1):
        popis = textwrap.fill(film.popis or "(Bez popisu)", width=80)
        tabulka.append([str(i), film.nazev, film.rok or "—", popis])

    print(
        tabulate(
            tabulka,
            headers=["#", "Název", "Rok", "Popis"],
            tablefmt="fancy_grid",
        )
    )
    print("")


# ---- Exporty --------------------------------------------------------------


def exportuj_csv(seznam_filmu: list[Film], soubor_csv: str) -> None:
    """Exportuje katalog do CSV (UTF-8)."""
    if not seznam_filmu:
        print("Není co exportovat.\n")
        return

    with open(soubor_csv, "w", newline="", encoding="utf-8") as f:
        zapisovac = csv.DictWriter(
            f, fieldnames=["nazev", "rok", "popis", "soubor", "cesta"]
        )
        zapisovac.writeheader()
        for film in seznam_filmu:
            zapisovac.writerow(film.to_dict())

    print(f"Export do CSV hotový: {soubor_csv}\n")


def exportuj_json(seznam_filmu: list[Film], soubor_json: str) -> None:
    """Exportuje katalog do JSON (UTF-8, hezké odsazení)."""
    if not seznam_filmu:
        print("Není co exportovat.\n")
        return

    data = [film.to_dict() for film in seznam_filmu]
    with open(soubor_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Export do JSON hotový: {soubor_json}\n")
