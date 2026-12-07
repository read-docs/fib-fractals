# Metoda RTF – Drzewo Fibonacciego (rekurencyjne drzewo)

Plan projektu programu w Pythonie (`turtle`), który rysuje fraktalne drzewo Fibonacciego. To jest plan, a nie gotowy program. Pseudokod pokazuje tylko ideę każdego kroku.

**Przyjęte założenia (obowiązują w całym planie):**
- `drzewo(0)` i `drzewo(1)` to **liście**, czyli przypadki bazowe. Każde z nich rysuje jedną krótką gałązkę z listkiem i nie wywołuje dalszej rekurencji.
- Dla `n ≥ 2` rysujemy pień, z którego wyrasta lewe poddrzewo `drzewo(n−1)` i prawe poddrzewo `drzewo(n−2)`.
- Ciąg Fibonacciego numerujemy tak: F(1) = 1, F(2) = 1, F(3) = 2, F(4) = 3, F(5) = 5, F(6) = 8, …

---

## Krok 1. Definicja rekurencji i warunków stopu

**Cel:** zapisać strukturę drzewa niezależnie od grafiki.

- Warunek stopu: `n ≤ 1`, czyli rzędy 0 i 1 to liść.
- Krok rekurencyjny: pień, potem lewa gałąź rzędu `n−1`, potem prawa gałąź rzędu `n−2`.
- Każde wywołanie zmniejsza `n` o co najmniej 1, więc rekurencja zawsze dochodzi do `n = 0` lub `n = 1` i się kończy.
- Dla ujemnego `n` program zgłasza błąd (`ValueError`).

```
funkcja drzewo(n):
    jeśli n <= 1:
        narysuj_liść()
        zakończ
    narysuj_pień()
    drzewo(n - 1)      # lewe poddrzewo
    drzewo(n - 2)      # prawe poddrzewo
```

## Krok 2. Liczenie liści i wywołań, bez rysowania

**Cel:** sprawdzić logikę rekurencji, zanim zaczniemy rysować.

```
funkcja liczba_lisci(n):
    jeśli n <= 1: zwróć 1
    zwróć liczba_lisci(n - 1) + liczba_lisci(n - 2)

funkcja liczba_wywolan(n):
    jeśli n <= 1: zwróć 1
    zwróć 1 + liczba_wywolan(n - 1) + liczba_wywolan(n - 2)
```

Testy: `liczba_lisci(n) == F(n+1)` oraz `liczba_wywolan(n) == 2·F(n+1) − 1` dla n = 0…15.
Dla n = 4 wychodzi 5 liści i 9 wywołań, co zgadza się ze schematem na końcu planu.

## Krok 3. Dowód, że liczba liści jest liczbą Fibonacciego

**Twierdzenie:** drzewo rzędu `n` ma L(n) = F(n+1) liści.

**Dowód indukcyjny:**
- **Baza:** L(0) = 1 = F(1) i L(1) = 1 = F(2). Oba drzewa są pojedynczymi liśćmi.
- **Założenie:** dla każdego k < n (gdzie n ≥ 2) zachodzi L(k) = F(k+1).
- **Krok:** liście drzewa rzędu n to liście jego lewego poddrzewa razem z liśćmi prawego poddrzewa, a pień sam nie jest liściem. Zatem
  L(n) = L(n−1) + L(n−2) = F(n) + F(n−1) = F(n+1). ∎

Podobnie dowodzi się, że wszystkich wywołań jest C(n) = 2·F(n+1) − 1. Wynika to z tego, że węzłów wewnętrznych (pni) jest zawsze o jeden mniej niż liści.
Ilustracja: L(0..6) = 1, 1, 2, 3, 5, 8, 13.

```
dla n od 0 do 15:
    sprawdź liczba_lisci(n) == fib(n + 1)
```

## Krok 4. Kąt rozgałęzienia i współczynnik skracania

**Cel:** dobrać parametry tak, żeby drzewo było czytelne i mieściło się w oknie.

- Kąt: `KAT_L = 30°`, `KAT_P = 30°`. Można też dać różne kąty (np. 25° i 40°), żeby podkreślić asymetrię drzewa.
- Skracanie: lewa gałąź (rząd n−1) ma długość `dl · r`, prawa gałąź (rząd n−2) ma długość `dl · r²`, gdzie `r = 1/φ ≈ 0,618`. Taka asymetria odpowiada temu, że prawe poddrzewo jest „o jeden rząd mniejsze”.
- Długość pnia na starcie: `dl0 = wysokość_okna · 0,25`. Przed rysowaniem sprawdzamy, czy suma długości na najdłuższej ścieżce, czyli dl0 · (1 + r + r² + …) ≤ dl0 / (1 − r) ≈ 2,6 · dl0, mieści się w oknie.

```
R = 0.618
funkcja drzewo(n, dl):
    ...
    skręć_w_lewo(KAT_L);  drzewo(n - 1, dl * R)
    ...
    skręć_w_prawo(KAT_P); drzewo(n - 2, dl * R * R)
```

## Krok 5. Rysowanie w `turtle` z zapamiętywaniem i przywracaniem pozycji

**Cel:** po narysowaniu każdego poddrzewa żółw ma wrócić na koniec pnia z tym samym kierunkiem co wcześniej.

- Przed narysowaniem poddrzewa zapisujemy `pos = t.position()` i `kier = t.heading()`.
- Po narysowaniu poddrzewa wykonujemy `t.penup()`, `t.setposition(pos)`, `t.setheading(kier)`, `t.pendown()`.
- Alternatywa: zamiast zapisywać pozycję, cofamy się tą samą drogą, wykonując ruchy w odwrotnej kolejności (`t.back(dl)`, odwrotne skręty). Tak samo robi się w klasycznym drzewie binarnym.

```
funkcja drzewo(t, n, dl, poziom):
    jeśli n <= 1:
        narysuj_liść(t, dl, poziom); zakończ
    t.forward(dl)                         # pień
    pos, kier = t.position(), t.heading()

    t.left(KAT_L);  drzewo(t, n-1, dl*R,   poziom+1)
    wróć_do(t, pos, kier)

    t.right(KAT_P); drzewo(t, n-2, dl*R*R, poziom+1)
    wróć_do(t, pos, kier)

funkcja narysuj_liść(t, dl, poziom):
    pos, kier = t.position(), t.heading()
    ustaw_kolor(t, poziom); t.forward(dl * 0.5); t.dot(6, "green")
    wróć_do(t, pos, kier)
```

## Krok 6. Kolorowanie i grubość zależne od poziomu

**Cel:** odróżnić pień od gałązek i liści.

- `poziom` oznacza głębokość wywołania (0 dla korzenia). Uwaga: to nie jest `n`, bo lewa i prawa gałąź schodzą w dół w różnym tempie.
- Kolor zmienia się płynnie od brązu (pień) do zieleni (końce gałęzi): interpolacja RGB od `(101, 67, 33)` do `(34, 139, 34)` względem `poziom / maks_poziom`, gdzie `maks_poziom = max(1, n − 1)`. Wartość n − 1 to długość najdłuższej ścieżki, a `max` chroni przed dzieleniem przez zero dla n ≤ 1.
- Grubość: `t.pensize(max(1, n_start − poziom))`.

```
funkcja ustaw_kolor(t, poziom):
    s = poziom / maks_poziom
    t.pencolor(mieszaj(BRAZ, ZIELEN, s))
    t.pensize(max(1, N_START - poziom))
```

## Krok 7. Funkcja główna, parametry i wydajność

**Cel:** złożyć cały program w jedną funkcję `main`.

- Wczytujemy `n` od użytkownika. Rozsądny zakres to 0…15, bo dla n = 15 jest już 987 liści i 1973 wywołania.
- Ustawienia: `screen.tracer(0)` wyłącza animację, `t.hideturtle()` ukrywa żółwia, `screen.update()` wywołujemy na końcu.
- Startujemy z dołu okna z kierunkiem w górę (`setheading(90)`).
- Głębokość rekurencji wynosi co najwyżej n, więc nie ma ryzyka przekroczenia limitu Pythona.

```
funkcja main():
    n = wczytaj_int(0, 15)
    ekran.tracer(0); t.penup(); t.goto(0, -H/2 + 20); t.setheading(90); t.pendown()
    drzewo(t, n, dl0, 0)
    ekran.update(); wypisz("Liście:", liczba_lisci(n)); ekran.mainloop()
```

## Krok 8. Testy i weryfikacja

- **Test 1:** `liczba_lisci(n) == F(n+1)` dla n = 0…15 (z kroku 3).
- **Test 2:** dodajemy globalny licznik wywołań `narysuj_liść`. Po narysowaniu drzewa rzędu n licznik ma być równy F(n+1), a dla n = 4 ma wynosić 5.
- **Test 3:** po zakończeniu `drzewo(t, n, ...)` żółw ma stać w punkcie startu i mieć kierunek 90°. To potwierdza, że przywracanie pozycji działa.
- **Test 4:** wizualnie dla n = 0, 1 widać tylko listek, dla n = 2 jeden pień i 2 listki, dla n = 4 dokładnie 5 listków.

```
licznik = 0
drzewo(t, 4, 100, 0)
sprawdź licznik == 5
sprawdź t.position() ≈ START  i  t.heading() == 90
```

---

## Schemat drzewa wywołań rekurencyjnych dla n = 4

Oznaczenia: `L:` to lewe poddrzewo (n−1), `P:` to prawe poddrzewo (n−2), `[pień]` to wywołanie rekurencyjne, `LIŚĆ` to przypadek bazowy (n ≤ 1).

```
drzewo(4) [pień]
├── L: drzewo(3) [pień]
│   ├── L: drzewo(2) [pień]
│   │   ├── L: drzewo(1)  -> LIŚĆ   (1)
│   │   └── P: drzewo(0)  -> LIŚĆ   (2)
│   └── P: drzewo(1)      -> LIŚĆ   (3)
└── P: drzewo(2) [pień]
    ├── L: drzewo(1)      -> LIŚĆ   (4)
    └── P: drzewo(0)      -> LIŚĆ   (5)
```

Podsumowanie: 9 wywołań, w tym 4 pnie (drzewo(4), drzewo(3) i dwa razy drzewo(2)) oraz **5 liści = F(5)**, czyli L(4) = F(4+1).
Widać tu też, że `drzewo(2)` liczy się dwa razy. To ta sama nadmiarowość co w naiwnym rekurencyjnym liczeniu F(n).

---

## 3 pomysły na rozszerzenie projektu

1. **Animacja wzrostu:** rysujemy kolejno drzewa rzędu 0, 1, 2, …, n, a pod rysunkiem wyświetlamy liczbę liści (1, 1, 2, 3, 5, 8, …). Dzięki temu widać, jak powstaje ciąg Fibonacciego.
2. **Losowość i „wiatr”:** kąt i współczynnik skracania dostają niewielkie losowe odchylenie (np. ±5°, ±5%), a wszystkie gałęzie są stale przechylone w jedną stronę. Drzewo wygląda wtedy bardziej naturalnie. Ziarno losowania (`random.seed`) można ustawić, żeby wynik był powtarzalny.
3. **Memoizacja i porównanie:** dodajemy `functools.lru_cache` do `liczba_lisci(n)` i mierzymy czas (`time.perf_counter`) wersji naiwnej i z pamięcią dla n = 10…35. Wyniki pokazujemy na wykresie w `matplotlib`. Drugi wariant to rysowanie poddrzew rzędu ≤ k w obróconej, mniejszej skali, ponieważ powtarzają się one wielokrotnie, tak jak drzewo(2) na schemacie.
