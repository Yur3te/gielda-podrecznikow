# Wzorzec projektowy: State (Stan)

## 1. Wybrany wzorzec

**State** – [refactoring.guru/pl/design-patterns/state](https://refactoring.guru/pl/design-patterns/state)

State to wzorzec, w którym obiekt zachowuje się inaczej w zależności od swojego stanu, a kod każdego stanu jest w osobnej klasie.

U nas używamy go do **cyklu życia ogłoszenia** w Giełdzie używanych podręczników.

## 2. Problem

To, co można zrobić z ogłoszeniem, zależy od jego stanu: **Dostępne**, **Zarezerwowane**, **Sprzedane** lub **Ukryte**. Na przykład nie można zarezerwować książki, która jest już sprzedana.

Bez wzorca każda metoda klasy `Ogloszenie` sama sprawdzałaby stan:

```python
def oznacz_sprzedane(self, uzytkownik_id):
    if self.status == "Zarezerwowane":
        if uzytkownik_id != self.sprzedajacy_id:
            raise NiedozwolonaOperacja("Tylko sprzedający")
        self.status = "Sprzedane"
    elif self.status in ("Dostępne", "Sprzedane", "Ukryte"):
        raise NiedozwolonaOperacja("Nie można oznaczyć jako sprzedane")

def edytuj(self, uzytkownik_id, czy_admin, zmiany):
    if self.status == "Dostępne":
        ...  # sprawdzenie uprawnień i zapis zmian
    else:
        raise NiedozwolonaOperacja("Edycja tylko w stanie Dostępne")

# ten sam if/elif byłby w zarezerwuj(), anuluj_rezerwacje(),
# sprawdz_wygasniecie(), ukryj() i przywroc()
```

Wady takiego kodu:

- ten sam blok warunków powtarza się w 7 metodach,
- reguły jednego stanu są rozrzucone po całej klasie,
- nowy stan (np. „Ukryte”) wymaga zmian w każdej metodzie.

## 3. Miejsce w systemie

Wzorzec dotyczy ogłoszenia i jego stanów (kod w `backend/gielda/ogloszenia/`). Reguły wynikają z tych wymagań:

| Wymaganie | Reguła w kodzie |
|---|---|
| **US4** – rezerwacja | `zarezerwuj` – tylko z „Dostępne”, nie własne ogłoszenie (UC2, scenariusz 5b) |
| **US5** – anulowanie rezerwacji | `anuluj_rezerwacje` – tylko kupujący, który zarezerwował |
| **US6** – sprzedaż | `oznacz_sprzedane` – tylko sprzedający |
| **US7** – edycja | `edytuj` – autor lub administrator, tylko w „Dostępne” |
| **US8** – ukrywanie przez administratora | `ukryj`, `przywroc` |

Z procesu w BPMN wynika też limit 50 godzin: rezerwacja wygasa, a ogłoszenie wraca do „Dostępne” (`sprawdz_wygasniecie`).
Uprawnienia administratora przy ukrywaniu i przywracaniu ogłoszenia będą sprawdzane przez warstwę API (FastAPI), dlatego metody `ukryj()` oraz `przywroc()` nie przyjmują identyfikatora użytkownika.

## 4. Dlaczego State

- **Zamiast `if/elif`:** reguły jednego stanu są w jednej klasie. Nowy stan to nowa klasa, bez zmian w pozostałych.
- **Zamiast Strategy:** Strategię wybiera się z zewnątrz i zwykle się jej nie zmienia. U nas stan zmienia się sam po akcji (np. rezerwacja zmienia „Dostępne” na „Zarezerwowane”), a same stany wykonują przejścia. To właśnie cecha State.
- **Etap 3 (TDD):** każdy stan to mała klasa, którą testuje się osobno. Czas jest parametrem (`teraz`), więc limit 50 h sprawdzimy bez czekania.

## 5. Stany i przejścia

`Ogloszenie` to kontekst. Stany to klasy `Dostepne`, `Zarezerwowane`, `Sprzedane` i `Ukryte`, dziedziczące po `StanOgloszenia`. Niedozwolona akcja zgłasza wyjątek `NiedozwolonaOperacja`.

| Akcja | Dostępne | Zarezerwowane | Sprzedane | Ukryte |
|---|---|---|---|---|
| `zarezerwuj` (nie własne) | → Zarezerwowane | NiedozwolonaOperacja | NiedozwolonaOperacja | NiedozwolonaOperacja |
| `anuluj_rezerwacje` (kupujący) | NiedozwolonaOperacja | → Dostępne | NiedozwolonaOperacja | NiedozwolonaOperacja |
| `sprawdz_wygasniecie` (≥ 50 h) | brak zmiany stanu | → Dostępne | brak zmiany stanu | brak zmiany stanu |
| `oznacz_sprzedane` (tylko sprzedający) | NiedozwolonaOperacja | → Sprzedane | NiedozwolonaOperacja | NiedozwolonaOperacja |
| `edytuj` | OK | NiedozwolonaOperacja | NiedozwolonaOperacja | NiedozwolonaOperacja |
| `ukryj` (admin) | → Ukryte | → Ukryte | NiedozwolonaOperacja | NiedozwolonaOperacja |
| `przywroc` (admin) | NiedozwolonaOperacja | NiedozwolonaOperacja | NiedozwolonaOperacja | → Dostępne |

*NiedozwolonaOperacja* – zgłoszenie wyjątku o tej nazwie. *brak zmiany stanu* – wywołanie jest dozwolone, ale nic nie zmienia.

**Dodatkowe reguły:**

- nie można rezerwować własnego ogłoszenia,
- anulować rezerwację może tylko kupujący, który ją założył,
- sprzedane może oznaczyć tylko sprzedający,
- po wygaśnięciu, anulowaniu lub ukryciu rezerwacji dane kupującego i czas rezerwacji są czyszczone.

**Dlaczego w stanie „Zarezerwowane” nie można edytować?**
Kupujący zarezerwował książkę w konkretnej cenie i stanie. Sprzedający nie może ich zmienić w trakcie rezerwacji.

## 6. Diagram i kod

![Diagram klas – wzorzec State](diagrams/wzorzec-state.png)

<!-- Obrazek pojawi się po merge'u diagramu. -->

Źródło diagramu: [`diagrams/wzorzec-state.puml`](diagrams/wzorzec-state.puml)

Implementacja: [backend/gielda/ogloszenia](../backend/gielda/ogloszenia/)
