"""Vstupní bod aplikace: textové menu pro práci s katalogem filmů.

Funkce:
- Načtení složky s videi a vytvoření seznamu Film.
- Obohacení metadat z TMDb (název, rok, popis).
- Zobrazení katalogu v tabulce.
- Export do CSV/JSON.
- Ruční přidání, úprava a smazání položky.
"""

from sprava_filmu import (
    zobrazeni_menu,
    nacti_a_ocisti_soubory,
    zobraz_katalog,
    exportuj_csv,
    exportuj_json,
    obohatit_metadata,
    Film,
)


def main() -> None:
    """
Hlavní smyčka textového menu.
vykreslí menu, čte volbu uživatele a volá odpovídající akce.
    """
    seznam_filmu: list[Film] = []

    while True:
        zobrazeni_menu()
        volba = input("Zadej číslo možnosti: ").strip()

        if volba == "1":
            cesta = input("Zadej CESTU ke složce s filmy: ").strip()
            seznam_filmu = nacti_a_ocisti_soubory(cesta)
            print(f"Načteno: {len(seznam_filmu)} položek.\n")

        elif volba == "2":
            if not seznam_filmu:
                print("Nejdřív načti filmy volbou 1.\n")
                continue
            obohatit_metadata(seznam_filmu)

        elif volba == "3":
            zobraz_katalog(seznam_filmu)

        elif volba == "4":
            exportuj_csv(seznam_filmu, "katalog.csv")

        elif volba == "5":
            exportuj_json(seznam_filmu, "katalog.json")

        elif volba == "6":
            nazev = input("Zadej název filmu: ").strip()
            rok = input("Zadej rok vydání (nepovinné): ").strip()
            popis = input("Zadej krátký popis (nepovinné): ").strip()
            seznam_filmu.append(Film(nazev=nazev, rok=rok, popis=popis))
            print("Film přidán.\n")

        elif volba == "7":
            zobraz_katalog(seznam_filmu)
            try:
                index = int(input("Zadej číslo filmu k úpravě (1, 2...): ").strip()) - 1
                if 0 <= index < len(seznam_filmu):
                    film = seznam_filmu[index]
                    novy_nazev = input(f"Nový název ({film.nazev}): ").strip() or film.nazev
                    novy_rok = input(f"Nový rok ({film.rok}): ").strip() or film.rok
                    ukazka = (film.popis[:30] + "…") if film.popis else ""
                    novy_popis = input(f"Nový popis ({ukazka}): ").strip() or film.popis
                    film.nazev = novy_nazev
                    film.rok = novy_rok
                    film.popis = novy_popis
                    print("Upraveno.\n")
                else:
                    print("Neplatný index.\n")
            except ValueError:
                print("Neplatný vstup.\n")



        elif volba == "8":

            zobraz_katalog(seznam_filmu)

            try:
                index = int(input("Zadej číslo filmu ke smazání: ").strip()) - 1
                if 0 <= index < len(seznam_filmu):
                    odstraneny = seznam_filmu.pop(index)
                    print(f"Film '{odstraneny.nazev}' byl smazán.\n")

                else:
                    print("Neplatné číslo filmu.\n")

            except ValueError:
                print("Neplatný vstup – zadej číslo.\n")


        elif volba == "9":
            print("Konec. Díky!")
            break

        else:
            print("Neplatná volba.\n")


if __name__ == "__main__":
    main()
