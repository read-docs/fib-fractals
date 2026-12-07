# Metoda CARE – plan programu rysującego fraktal słowa Fibonacciego (Python)

> Wszystkie wartości liczbowe w tym planie (słowa, długości, czasy, rozmiary rysunku) zostały policzone kontrolnie w Pythonie 3.

## Założenia i oznaczenia

- Słowo: S₀ = "1", S₁ = "0", Sₙ = Sₙ₋₁ + Sₙ₋₂.
- Liczby Fibonacciego: F(0)=0, F(1)=1, F(2)=1, F(3)=2, …
- Długość słowa: `len(Sₙ) = F(n+1)`; liczba zer = F(n), liczba jedynek = F(n−1) (dla n ≥ 1).
- Reguła rysowania (Monnerot-Dumaine): dla k-tego znaku (**k liczone od 1**) idziemy krok do przodu; jeśli znak to "0", skręcamy o 90° – w lewo dla k parzystego, w prawo dla k nieparzystego.
  Ważne: trzeba świadomie wybrać numerację od 1 (w `enumerate(word, 1)`). Numeracja od 0 zamienia lewo z prawem i daje lustrzane odbicie rysunku – warto to zapisać w komentarzu.
- Biblioteka do rysowania: `turtle` (wbudowana) – z wyłączoną animacją; alternatywnie `matplotlib` (jedno wywołanie `plot` dla całej łamanej).

Proponowana struktura pliku: `fib_word.py` z funkcjami
`fib_word_iter`, `fib_word_rec`, `fib_word_memo`, `word_to_points`, `fit_to_window`, `draw`, `read_order`, `main`.

---

## Krok 1. Generowanie słowa – wersja iteracyjna (główna)

Funkcja `fib_word_iter(n: int) -> str`.

1. Przypadki bazowe: n = 0 → "1", n = 1 → "0".
2. Trzymamy dwie zmienne `a = S₀`, `b = S₁`; w pętli `n−1` razy: `a, b = b, b + a`.
3. Zwracamy `b`.

Złożoność: czas i pamięć O(len(Sₙ)) = O(F(n+1)) – każdy znak budowany jest niewiele razy (suma długości kolejnych słów to geometryczny szereg).

Test: `fib_word_iter(5) == "01001010"`, `len(fib_word_iter(n)) == F(n+1)`.

## Krok 2. Generowanie słowa – wersja rekurencyjna i porównanie

1. `fib_word_rec(n)` – dosłowne przepisanie definicji: `fib_word_rec(n-1) + fib_word_rec(n-2)`.
2. `fib_word_memo(n)` – ta sama rekurencja z `@functools.lru_cache` (każde Sₖ liczone raz).
3. Porównanie (do sprawozdania): zmierz `time.perf_counter()` dla n = 10, 20, 25 i policz liczbę wywołań.

| n  | liczba wywołań naiwnej rekurencji | czas naiwnej rekurencji (orientacyjnie) | czas iteracji |
|----|-----------------------------------|------------------------------------------|---------------|
| 10 | 177                               | pomijalny                                | pomijalny     |
| 20 | 21 891                            | ~0,5 ms                                  | ~1 µs         |
| 25 | 242 785                           | ~6 ms                                    | ~12 µs        |

Wnioski do zapisania:
- Naiwna rekurencja wykonuje 2·F(n+1) − 1 wywołań (wykładniczo, ~1,618ⁿ) i wielokrotnie skleja te same napisy – jest wolniejsza o kilka rzędów wielkości, ale dla n ≤ 25 jeszcze działa.
- Głębokość rekursji to tylko n, więc limit rekursji Pythona (1000) nie jest problemem.
- Memoizacja sprowadza rekurencję do kosztu iteracji.
- W programie używamy wersji iteracyjnej; rekurencyjne zostają do testów i porównania.

## Krok 3. Wzrost długości słowa i konsekwencje dla wydajności

| n  | len(Sₙ) = F(n+1) | zera = liczba skrętów |
|----|------------------|-----------------------|
| 5  | 8                | 5                     |
| 10 | 89               | 55                    |
| 15 | 987              | 610                   |
| 18 | 4 181            | 2 584                 |
| 20 | 10 946           | 6 765                 |
| 22 | 28 657           | 17 711                |
| 25 | 121 393          | 75 025                |

- Długość rośnie wykładniczo (każde n+1 to ×≈1,618). Samo słowo nawet dla n = 30 (~1,3 mln znaków) jest tanie w pamięci.
- **Wąskim gardłem jest rysowanie**, nie generowanie: domyślny `turtle` z animacją rysuje kilkadziesiąt–kilkaset odcinków na sekundę, więc dla n = 20 (10 946 odcinków) trwałoby to minuty.
- Rozwiązania (obowiązkowe dla n ≈ 20):
  1. Najpierw policz wszystkie punkty (Krok 4), dopiero potem rysuj.
  2. `turtle`: `screen.tracer(0, 0)`, `t.hideturtle()`, `t.speed(0)`, rysowanie przez `goto` po punktach, na końcu jedno `screen.update()`.
  3. Opcjonalnie: scal kolejne współliniowe odcinki (punkt pośredni bez skrętu – po każdej "1" – można pominąć); to zmniejsza liczbę `goto` o ~F(n−1), czyli o ok. 38%.
  4. W `matplotlib`: jedno `ax.plot(xs, ys)` – nawet 100 tys. punktów to ułamek sekundy.
- Górny limit n w programie: np. 25 (powyżej rysunek i tak jest gęstszy niż piksele w oknie); dla n > 22 wyświetl ostrzeżenie.

## Krok 4. Interpretacja znaków na ruchy – `word_to_points(word) -> list[tuple[int, int]]`

1. Start: `(x, y) = (0, 0)`, kierunek `(dx, dy) = (1, 0)` (w prawo), lista `points = [(0, 0)]`.
2. Dla `k, c in enumerate(word, 1)`:
   - `x += dx; y += dy`; dopisz punkt.
   - jeśli `c == "0"`:
     - k parzyste → skręt w lewo: `(dx, dy) = (-dy, dx)`,
     - k nieparzyste → skręt w prawo: `(dx, dy) = (dy, -dx)`.
3. Pracujemy na **liczbach całkowitych i jednostkowym kroku** – brak błędów zaokrągleń kątów (zamiast `left(90)`/`right(90)` na float). Skalowanie dopiero w Kroku 5.
4. Wynik: `len(points) == len(word) + 1`.

Uwaga: obrót wykonujemy **po** kroku (zgodnie z regułą „idź do przodu, a potem jeśli 0 – skręć”).

## Krok 5. Dobór długości kroku i skalowanie do okna – `fit_to_window(points, width, height, margin)`

1. Policz bounding box: `min_x, max_x, min_y, max_y`.
2. `w = max_x − min_x`, `h = max_y − min_y` (zabezpiecz przed 0 → użyj `max(w, 1)`).
3. Krok (skala): `step = min((width − 2·margin) / w, (height − 2·margin) / h)` – zachowujemy proporcje.
4. Przesunięcie, aby środek rysunku był w środku okna: `cx = (min_x + max_x)/2`, `cy = (min_y + max_y)/2`; punkt ekranowy `((x − cx)·step, (y − cy)·step)` (w `turtle` środek okna to (0, 0)).
5. Opcjonalnie: obróć rysunek o 90°, jeśli `h > w`, a okno jest poziome – lepsze wykorzystanie miejsca.

Rozmiary rysunku w krokach jednostkowych (policzone):

| n  | szerokość × wysokość (w krokach) | punkt końcowy |
|----|----------------------------------|---------------|
| 5  | 2 × 4                            | (2, −4)       |
| 10 | 11 × 17                          | (0, −17)      |
| 15 | 69 × 70                          | (69, −70)     |
| 20 | 407 × 169                        | (407, −169)   |

Wniosek: stały krok (np. 10 px) nie działa – dla n = 20 rysunek miałby ponad 4000 px szerokości. Krok musi wynikać z bounding boxa. Dla n = 20 w oknie 1000 px krok wynosi ~2,3 px – fraktal jest jeszcze czytelny; dla n ≥ 23 krok spada poniżej 1 px.

## Krok 6. Wybór rzędu n przez użytkownika – `read_order() -> int`

1. Źródła (w kolejności): argument wiersza poleceń (`sys.argv[1]` lub `argparse`), a gdy go brak – `input("Podaj rząd n (5–20): ")`; w trybie `turtle` można też użyć `screen.numinput(...)`.
2. Walidacja: liczba całkowita, zakres np. 0–25; zalecany 5–20. Przy błędzie – komunikat i ponowne pytanie (pętla), a nie wyjątek.
3. Opcjonalnie: klawisze `+`/`−` w oknie `turtle` (`screen.onkey`) zmieniające n i przerysowujące fraktal (`t.clear()` + ponowne rysowanie).

## Krok 7. Rysowanie i funkcja `main`

1. `n = read_order()`
2. `word = fib_word_iter(n)`
3. `points = word_to_points(word)`
4. `screen_points = fit_to_window(points, W, H, margin=20)`
5. `draw(screen_points)` – `tracer(0, 0)`, `penup` → `goto(pierwszy)` → `pendown` → `goto` po kolejnych → `update()`.
6. Tytuł okna: `f"Fraktal słowa Fibonacciego, n = {n}, długość = {len(word)}"`; wypisz czas generowania i rysowania w konsoli.
7. `screen.mainloop()` / `exitonclick()`.
8. Opcjonalnie: zapis do pliku (`matplotlib.savefig` lub `turtle.getcanvas().postscript(...)`).

---

## Lista testów

Testy w pliku `test_fib_word.py` (np. `pytest` lub zwykłe `assert`).

1. **Przypadki bazowe:** `fib_word_iter(0) == "1"`, `fib_word_iter(1) == "0"`.
2. **Znane słowa:**
   - `fib_word_iter(2) == "01"`, `(3) == "010"`, `(4) == "01001"`,
   - `fib_word_iter(5) == "01001010"`,
   - `fib_word_iter(6) == "0100101001001"`,
   - `fib_word_iter(7) == "010010100100101001010"`.
3. **Długość = liczba Fibonacciego:** dla n = 0…25 `len(fib_word_iter(n)) == F(n+1)`; konkretnie: n=5 → 8, n=10 → 89, n=15 → 987, n=20 → 10 946.
4. **Liczba zer i jedynek:** dla n ≥ 1 `count("0") == F(n)`, `count("1") == F(n−1)` (np. n=20: 6 765 zer, 4 181 jedynek).
5. **Prefiks / wzorzec:** każde Sₙ jest prefiksem Sₙ₊₁; pierwsze 20 znaków dla dużego n: `"01001010010010100101"`.
6. **Zgodność implementacji:** `fib_word_iter(n) == fib_word_rec(n) == fib_word_memo(n)` dla n = 0…20.
7. **Brak „11”:** `"11" not in fib_word_iter(20)` (cecha słowa Fibonacciego); również brak `"000"`.
8. **Ruchy:** `len(word_to_points(w)) == len(w) + 1`; każdy odcinek ma długość 1 i jest poziomy albo pionowy.
9. **Znany kształt:** dla n = 5 punkt końcowy = (2, −4), bounding box x ∈ [0, 2], y ∈ [−4, 0]; dla n = 10 koniec (0, −17), dla n = 20 koniec (407, −169) (przy starcie w prawo i k liczonym od 1).
10. **Skalowanie:** po `fit_to_window` wszystkie punkty mieszczą się w `[−W/2+margin, W/2−margin] × [−H/2+margin, H/2−margin]`, a przynajmniej jeden wymiar wypełnia okno (z tolerancją).
11. **Walidacja wejścia:** "abc", "-3", "100", "" → odrzucone; "12" → 12.
12. **Wydajność:** `fib_word_iter(25)` < 0,1 s; obliczenie punktów + narysowanie dla n = 20 < ok. 2 s (z `tracer(0, 0)`); program nie „zawiesza się” dla n = 5…20.
13. **Test wizualny:** porównać rysunek dla n ≈ 15–20 z ilustracją z artykułu A. Monnerot-Dumaine „The Fibonacci Word fractal” (2009) / Wikipedii – charakterystyczne kwadratowe „zatoki” i samopodobieństwo.
