from __future__ import annotations

from datetime import datetime, timedelta

from .stany import Dostepne, StanOgloszenia


class Ogloszenie:
    """Kontekst wzorca State: przechowuje dane ogłoszenia i aktualny stan.

    Wszystkie akcje są tylko przekazywane do obiektu stanu.
    """

    LIMIT_REZERWACJI = timedelta(hours=50)

    def __init__(self, id: int, sprzedajacy_id: int, tytul: str, autor: str,
                 przedmiot: str, stan_ksiazki: str, cena: float,
                 opis: str | None = None) -> None:
        self.id = id
        self.sprzedajacy_id = sprzedajacy_id
        self.tytul = tytul
        self.autor = autor
        self.przedmiot = przedmiot
        self.stan_ksiazki = stan_ksiazki
        self.cena = cena
        self.opis = opis
        self.kupujacy_id: int | None = None
        self.czas_rezerwacji: datetime | None = None
        self.stan: StanOgloszenia = Dostepne()

    def zarezerwuj(self, kupujacy_id: int, teraz: datetime) -> None:
        self.stan.zarezerwuj(self, kupujacy_id, teraz)

    def anuluj_rezerwacje(self, uzytkownik_id: int) -> None:
        self.stan.anuluj_rezerwacje(self, uzytkownik_id)

    def sprawdz_wygasniecie(self, teraz: datetime) -> None:
        self.stan.sprawdz_wygasniecie(self, teraz)

    def oznacz_sprzedane(self, uzytkownik_id: int) -> None:
        self.stan.oznacz_sprzedane(self, uzytkownik_id)

    def edytuj(self, uzytkownik_id: int, czy_admin: bool, zmiany: dict) -> None:
        self.stan.edytuj(self, uzytkownik_id, czy_admin, zmiany)

    def ukryj(self) -> None:
        self.stan.ukryj(self)

    def przywroc(self) -> None:
        self.stan.przywroc(self)

    def nazwa_stanu(self) -> str:
        return self.stan.nazwa

    def zmien_stan(self, nowy_stan: StanOgloszenia) -> None:
        self.stan = nowy_stan
