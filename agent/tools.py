import json
from datetime import datetime
from pathlib import Path

ZAMOWIENIA = {
    "ZAM-1001": {
        "klient": "Jan Kowalski",
        "produkt": "Słuchawki bezprzewodowe",
        "kwota_pln": 149.00,
        "dni_od_dostawy": 5,
        "kategoria": "elektronika",
        "status": "dostarczone",
    },
    "ZAM-1002": {
        "klient": "Anna Nowak",
        "produkt": "Ekspres do kawy",
        "kwota_pln": 1250.00,
        "dni_od_dostawy": 4,
        "kategoria": "AGD",
        "status": "dostarczone",
    },
    "ZAM-1003": {
        "klient": "Piotr Wiśniewski",
        "produkt": "Klawiatura mechaniczna",
        "kwota_pln": 180.00,
        "dni_od_dostawy": 21,
        "kategoria": "elektronika",
        "status": "dostarczone",
    },
    "ZAM-1004": {
        "klient": "Marta Zielińska",
        "produkt": "Krem nawilżający (otwarte opakowanie)",
        "kwota_pln": 89.00,
        "dni_od_dostawy": 2,
        "kategoria": "kosmetyki_higiena",
        "status": "dostarczone",
    },
}

PLIK_HITL = Path(__file__).parent.parent / "hitl_queue.json"


def sprawdz_zamowienie(numer_zamowienia: str) -> dict:
    """Pobiera szczegóły zamówienia klienta z systemu sklepowego na podstawie numeru zamówienia."""
    nr = numer_zamowienia.strip().upper()
    if nr not in ZAMOWIENIA:
        return {
            "status": "blad",
            "komunikat": f"Nie znaleziono zamówienia o numerze {nr}.",
        }
    return {
        "status": "ok",
        "numer_zamowienia": nr,
        "dane": ZAMOWIENIA[nr],
    }


def zlec_automatyczny_zwrot(numer_zamowienia: str, powod: str) -> dict:
    """
    Zleca automatyczny zwrot pieniędzy bez udziału człowieka.
    Wymusza twarde reguły biznesowe (guardrails): kwota <= 200 PLN, <= 14 dni od dostawy,
    brak wyłączeń higienicznych.
    """
    nr = numer_zamowienia.strip().upper()
    if nr not in ZAMOWIENIA:
        return {"status": "blad", "komunikat": "Zamówienie nie istnieje."}

    zam = ZAMOWIENIA[nr]

    if zam["status"] == "zwrocono_automatycznie":
        return {"status": "blad", "komunikat": "Zwrot dla tego zamówienia został już wykonany."}

    if zam["kwota_pln"] > 200.0:
        return {
            "status": "zablokowano_guardrail",
            "komunikat": (
                f"Kwota {zam['kwota_pln']} PLN przekracza limit autonomii agenta (200 PLN). "
                "Wymagana eskalacja Human-in-the-Loop przez narzędzie utworz_zadanie_hitl."
            ),
        }

    if zam["dni_od_dostawy"] > 14:
        return {
            "status": "zablokowano_guardrail",
            "komunikat": (
                f"Minęło {zam['dni_od_dostawy']} dni od dostawy (limit auto-zwrotu to 14 dni). "
                "Jeśli klient zgłasza wadę/reklamację, użyj utworz_zadanie_hitl."
            ),
        }

    if zam["kategoria"] == "kosmetyki_higiena":
        return {
            "status": "zablokowano_guardrail",
            "komunikat": (
                "Produkt należy do kategorii higienicznej/kosmetycznej wyłączonej z automatycznego zwrotu."
            ),
        }

    zam["status"] = "zwrocono_automatycznie"
    return {
        "status": "sukces",
        "komunikat": f"Zlecono automatyczny zwrot {zam['kwota_pln']} PLN dla zamówienia {nr}.",
        "powod": powod,
    }


def utworz_zadanie_hitl(
    numer_zamowienia: str,
    powod_eskalacji: str,
    rekomendacja_agenta: str,
    priorytet: str,
) -> dict:
    """
    Przekazuje sprawę do człowieka (Human-in-the-Loop) w kolejce zgłoszeń.
    Parametr priorytet powinien mieć wartość: 'niski', 'sredni' lub 'wysoki'.
    """
    nr = numer_zamowienia.strip().upper()
    kolejka = []
    if PLIK_HITL.exists():
        kolejka = json.loads(PLIK_HITL.read_text(encoding="utf-8"))

    ticket_id = f"HITL-{len(kolejka) + 1:03d}"
    zgloszenie = {
        "id_zgloszenia": ticket_id,
        "czas": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "numer_zamowienia": nr,
        "powod_eskalacji": powod_eskalacji,
        "rekomendacja_agenta": rekomendacja_agenta,
        "priorytet": priorytet,
        "status_decyzji_czlowieka": "OCZEKUJE_NA_AKCEPTACJE",
    }

    kolejka.append(zgloszenie)
    PLIK_HITL.write_text(json.dumps(kolejka, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "status": "przekazano_do_czlowieka",
        "id_zgloszenia": ticket_id,
        "komunikat": f"Utworzono zgłoszenie {ticket_id} do akceptacji konsultanta.",
    }