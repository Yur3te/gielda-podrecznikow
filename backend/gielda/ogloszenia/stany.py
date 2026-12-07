from __future__ import annotations

from abc import ABC
from datetime import datetime
from typing import TYPE_CHECKING

from .wyjatki import NiedozwolonaOperacja

if TYPE_CHECKING:
    from .ogloszenie import Ogloszenie


class StanOgloszenia(ABC):
    """Wspólny interfejs stanów.

    Domyślnie każda akcja jest niedozwolona (zgłasza NiedozwolonaOperacja).
    Wyjątek: sprawdz_wygasniecie, które domyślnie nic nie zmienia.
    Konkretne stany nadpisują tylko te akcje, które są w nich dozwolone.
    """

    nazwa: str = ""

    def zarezerwuj(self, ogloszenie: Ogloszenie, kupujacy_id: int,
                   teraz: datetime) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można zarezerwować ogłoszenia w stanie {self.nazwa}")

    def anuluj_rezerwacje(self, ogloszenie: Ogloszenie,
                          uzytkownik_id: int) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można anulować rezerwacji ogłoszenia w stanie {self.nazwa}")

    def sprawdz_wygasniecie(self, ogloszenie: Ogloszenie,
                            teraz: datetime) -> None:
        return None  # brak zmiany stanu

    def oznacz_sprzedane(self, ogloszenie: Ogloszenie,
                         uzytkownik_id: int) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można oznaczyć jako sprzedane ogłoszenia w stanie {self.nazwa}")

    def edytuj(self, ogloszenie: Ogloszenie, uzytkownik_id: int,
               czy_admin: bool, zmiany: dict) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można edytować ogłoszenia w stanie {self.nazwa}")

    def ukryj(self, ogloszenie: Ogloszenie) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można ukryć ogłoszenia w stanie {self.nazwa}")

    def przywroc(self, ogloszenie: Ogloszenie) -> None:
        raise NiedozwolonaOperacja(
            f"Nie można przywrócić ogłoszenia w stanie {self.nazwa}")


class Dostepne(StanOgloszenia):
    nazwa = "Dostępne"

    def zarezerwuj(self, ogloszenie: Ogloszenie, kupujacy_id: int,
                   teraz: datetime) -> None:
        if kupujacy_id == ogloszenie.sprzedajacy_id:
            raise NiedozwolonaOperacja(
                "Sprzedający nie może zarezerwować własnego ogłoszenia")
        ogloszenie.kupujacy_id = kupujacy_id
        ogloszenie.czas_rezerwacji = teraz
        ogloszenie.zmien_stan(Zarezerwowane())

    def edytuj(self, ogloszenie: Ogloszenie, uzytkownik_id: int,
               czy_admin: bool, zmiany: dict) -> None:
        if not czy_admin and uzytkownik_id != ogloszenie.sprzedajacy_id:
            raise NiedozwolonaOperacja(
                "Ogłoszenie może edytować tylko autor lub administrator")
        for pole, wartosc in zmiany.items():
            setattr(ogloszenie, pole, wartosc)

    def ukryj(self, ogloszenie: Ogloszenie) -> None:
        ogloszenie.zmien_stan(Ukryte())


class Zarezerwowane(StanOgloszenia):
    nazwa = "Zarezerwowane"

    def anuluj_rezerwacje(self, ogloszenie: Ogloszenie,
                          uzytkownik_id: int) -> None:
        if uzytkownik_id != ogloszenie.kupujacy_id:
            raise NiedozwolonaOperacja(
                "Rezerwację może anulować tylko kupujący, który ją założył")
        ogloszenie.kupujacy_id = None
        ogloszenie.czas_rezerwacji = None
        ogloszenie.zmien_stan(Dostepne())

    def sprawdz_wygasniecie(self, ogloszenie: Ogloszenie,
                            teraz: datetime) -> None:
        uplynelo = teraz - ogloszenie.czas_rezerwacji
        if uplynelo >= ogloszenie.LIMIT_REZERWACJI:
            ogloszenie.kupujacy_id = None
            ogloszenie.czas_rezerwacji = None
            ogloszenie.zmien_stan(Dostepne())

    def oznacz_sprzedane(self, ogloszenie: Ogloszenie,
                         uzytkownik_id: int) -> None:
        if uzytkownik_id != ogloszenie.sprzedajacy_id:
            raise NiedozwolonaOperacja(
                "Jako sprzedane może oznaczyć tylko sprzedający")
        # dane kupującego zostają (historia transakcji)
        ogloszenie.zmien_stan(Sprzedane())

    def ukryj(self, ogloszenie: Ogloszenie) -> None:
        ogloszenie.kupujacy_id = None
        ogloszenie.czas_rezerwacji = None
        ogloszenie.zmien_stan(Ukryte())


class Sprzedane(StanOgloszenia):
    nazwa = "Sprzedane"
    # wszystkie akcje dziedziczone: niedozwolone (poza sprawdz_wygasniecie)


class Ukryte(StanOgloszenia):
    nazwa = "Ukryte"

    def przywroc(self, ogloszenie: Ogloszenie) -> None:
        ogloszenie.zmien_stan(Dostepne())
