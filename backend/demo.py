from datetime import datetime, timedelta
from gielda.ogloszenia.ogloszenie import Ogloszenie
from gielda.ogloszenia.wyjatki import NiedozwolonaOperacja

# A – sprzedający, B i C – kupujący
A, B, C = 1, 2, 3
start = datetime(2026, 12, 7, 21, 0)
def krok(nr, opis, akcja, ogloszenie):
 try:
     akcja()
     print(f"[{nr}] {opis} -> {ogloszenie.nazwa_stanu()}")
 except NiedozwolonaOperacja as e:
     print(f"[{nr}] {opis} -> NiedozwolonaOperacja: {e} "
        f"(stan: {ogloszenie.nazwa_stanu()})")
o = Ogloszenie(1, A, "1984", "George Orwell", "Literatura angielska", "dobry", 40.0)
krok("1", "A dodaje ogłoszenie i zmienia cenę na 35 zł",
 lambda: o.edytuj(A, False, {"cena": 35.0}), o)
print(f" cena: {o.cena}")
krok("2", "B rezerwuje", lambda: o.zarezerwuj(B, start), o)
krok("3", "C rezerwuje to samo", lambda: o.zarezerwuj(C, start), o)
krok("4", "minęło 51 h",
 lambda: o.sprawdz_wygasniecie(start + timedelta(hours=51)), o)
print(f" kupujący: {o.kupujacy_id}, czas: {o.czas_rezerwacji}")
krok("5a", "B rezerwuje ponownie",
     lambda: o.zarezerwuj(B, start + timedelta(hours=52)), o)
krok("5b", "B anuluje rezerwację",
     lambda: o.anuluj_rezerwacje(B), o)
print(f" kupujący: {o.kupujacy_id}, czas: {o.czas_rezerwacji}")
krok("6a", "B rezerwuje ponownie",
     lambda: o.zarezerwuj(B, start + timedelta(hours=53)), o)
krok("6b", "A oznacza jako sprzedane",
     lambda: o.oznacz_sprzedane(A), o)
krok("7", "A próbuje zmienić cenę na 30 zł",
     lambda: o.edytuj(A, False, {"cena": 30.0}), o)
print()
o2 = Ogloszenie(2, A, "C# 10. Programowanie", "Ian Griffiths", "Programowanie", "bardzo dobry", 30.0)
print(f"[8] A dodaje drugie ogłoszenie -> {o2.nazwa_stanu()}")
krok("8a", "admin ukrywa drugie ogłoszenie", o2.ukryj, o2)
krok("8b", "admin przywraca drugie ogłoszenie", o2.przywroc, o2)