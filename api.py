"""TMDb klient: vyhledá film a vrátí základní metadata.

POZNÁMKA: API klíč je zde natvrdo pouze pro potřeby prezentace.
V produkci by měl být uložen v proměnné prostředí a načten přes
os.getenv("TMDB_API_KEY").
"""

import requests

API_KLIC = "e76b73c93615ccf66789549c224c7ffd"


def ziskat_data_z_tmdb(nazev_filmu: str, rok: str = "") -> dict | None:
    """Vyhledá film v TMDb a vrátí {'nazev','rok','popis'} nebo None.

    Parametry
    ---------
    nazev_filmu : str
        Název filmu pro vyhledání.
    rok : str, optional
        Rok vydání pro zpřesnění (např. '1994'). Může být prázdný.

    Návratová hodnota
    -----------------
    dict | None
        {'nazev': str, 'rok': str, 'popis': str} nebo None.
    """
    if not API_KLIC:
        print("Chybí TMDb API klíč")
        return None

    url = "https://api.themoviedb.org/3/search/movie"
    parametry = {
        "api_key": API_KLIC,
        "query": nazev_filmu,
        "language": "cs-CZ",  # pokud chceš, lze změnit na "en-US"
    }
    if rok:
        parametry["year"] = rok

    # Postup dle oficiální dokumentace Requests (raise_for_status + try/except):
    # https://requests.readthedocs.io/en/latest/user/quickstart/#errors-and-exceptions
    try:
        r = requests.get(url, params=parametry, timeout=10)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        print(f"Chyba při dotazu na TMDb: {e}")
        return None

    vysledky = data.get("results") or []
    if not vysledky:
        return None

    film = vysledky[0]
    nazev = film.get("title", nazev_filmu)
    datum = film.get("release_date", "")  # 'YYYY-MM-DD'
    rok_filmu = datum[:4] if datum else ""
    popis = film.get("overview", "") or ""

    return {"nazev": nazev, "rok": rok_filmu, "popis": popis}
