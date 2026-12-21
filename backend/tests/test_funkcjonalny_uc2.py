from datetime import datetime
import pytest
from gielda.ogloszenia.ogloszenie import Ogloszenie
from gielda.ogloszenia.wyjatki import NiedozwolonaOperacja
from gielda.ogloszenia.wyszukiwarka import wyszukaj

SPRZEDAJACY, KUPUJACY, INNY = 1, 2, 3
TERAZ = datetime(2026, 12, 21, 17, 0)

def utworz_katalog():
    return [
        Ogloszenie(1, SPRZEDAJACY, "1984", "George Orwell", "Literatura angielska", "dobry", 40.0),
        Ogloszenie(2, SPRZEDAJACY, "C# 10. Programowanie", "Ian Griffiths", "Programowanie", "bardzo dobry", 30.0),
    ]

def test_uc2_scenariusz_glowny_wyszukanie_i_rezerwacja():
    """UC2, główny przebieg, kupujący wyszukuje i rezerwuje podręcznik: powiadomienie e-mail jest poza zakresem, brak go w kodzie"""
    #Arrange
    oferty = utworz_katalog()

    #Act
    wyniki = wyszukaj(oferty, "analiza", cena_max=50.0)
    wybrane = wyniki[0]
    wybrane.zarezerwuj(KUPUJACY, TERAZ)

    #Assert
    assert [o.id for o in wyniki] == [1]
    assert wybrane.nazwa_stanu() == "Zarezerwowane"
    assert wybrane.kupujacy_id == KUPUJACY
    assert wyszukaj(oferty, "analiza") == []

def test_uc2_2a_brak_wynikow_wyszukiwania():
    """UC2, 2a, brak ogłoszeń spełniających kryteria"""
    # Arrange
    oferty = utworz_katalog()

    # Act
    wyniki = wyszukaj(oferty, "chemia")

    # Assert
    assert wyniki == []

@pytest.mark.parametrize("czy_sprzedane, oczekiwany_stan", [
    (False, "Zarezerwowane"),
    (True, "Sprzedane"),
])

def test_uc2_5a_oferta_nieaktualna_blokuje_rezerwacje(czy_sprzedane, oczekiwany_stan):
    """UC2, 5a, oferta jest już zarezerwowana lub sprzedana"""
    # Arrange
    ogloszenie = utworz_katalog()[0]
    ogloszenie.zarezerwuj(INNY, TERAZ)
    if czy_sprzedane:
        ogloszenie.oznacz_sprzedane(SPRZEDAJACY)

    # Act, Assert
    with pytest.raises(NiedozwolonaOperacja):
        ogloszenie.zarezerwuj(KUPUJACY, TERAZ)

    # Assert
    assert ogloszenie.nazwa_stanu() == oczekiwany_stan
    assert ogloszenie.kupujacy_id == INNY

def test_uc2_5b_rezerwacja_wlasnego_ogloszenia():
    """UC2, 5b, sprzedający próbuje zarezerwować własne ogłoszenie"""
    # Arrange
    ogloszenie = utworz_katalog()[0]

    # Act, Assert
    with pytest.raises(NiedozwolonaOperacja):
        ogloszenie.zarezerwuj(SPRZEDAJACY, TERAZ)

    # Assert
    assert ogloszenie.nazwa_stanu() == "Dostępne"
    assert ogloszenie.kupujacy_id is None