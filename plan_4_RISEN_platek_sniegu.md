# RISEN – plan programu: Płatek śniegu Fibonacciego

**Opis matematyczny (na lekcję).** Słowa qₙ nad {L, R}: q₀ = ε, q₁ = R, qₙ = qₙ₋₁qₙ₋₂ (n ≡ 2 mod 3) lub qₙ = qₙ₋₁q̄ₙ₋₂ (n ≡ 0, 1 mod 3), q̄ – zamiana L↔R. Długość |qₙ| = F(n) (1, 1, 2, 3, 5, 8, …). Żółw na siatce: dla każdej litery **krok o 1, potem skręt o 90°** (L – w lewo, R – w prawo). Słowo (qₙ)⁴ = qₙ powtórzone 4 razy daje płatek: zamkniętą, nieprzecinającą się krzywą o obwodzie 4·F(n), która płytkuje płaszczyznę.

> **Korekta definicji (sprawdzone skryptem).** Konstrukcja działa **tylko dla n ≡ 1 (mod 3)**: n = 1, 4, 7, 10, 13, 16 (zgodnie z pracą Blondin-Massé i in., gdzie płatkiem jest (q₃ₖ₊₁)⁴). Dla n ≡ 0 krzywa się **nie zamyka** (suma skrętów = 0°), a dla n ≡ 2 zamyka się, ale od n = 8 **przecina samą siebie**. Program ma więc przyjmować k i liczyć n = 3k + 1 (albo odrzucać złe n). Zamiast n = 15 sensownym górnym rzędem jest n = 16 (|q₁₆| = 987, 3948 kroków – bez problemu wydajnościowego).

**Krok 1. Generowanie słów i negacja**
- `negate(w: str) -> str` – zamiana L↔R przez `str.translate`.
- `fib_snow_word(n: int) -> str` – iteracyjnie (bez rekurencji, by uniknąć wykładniczego czasu):
```
a, b ← "", "R"            # q0, q1
dla k = 2..n:  a, b ← b, (b + a  jeśli k mod 3 = 2  inaczej  b + negate(a))
zwróć b  (dla n = 0 zwróć "")
```
Test: q₂ = "R", q₃ = "RL", q₄ = "RLR", |qₙ| = F(n).

**Krok 2. Weryfikacja poprawności**
- `turn_balance(w) -> int` – (#L − #R); dla płatka |balance((qₙ)⁴)| = 4 (pełny obrót 360°).
- `is_closed(points, final_dir) -> bool` – ostatni punkt = (0, 0) i kierunek = początkowy.
- `is_simple(points) -> bool` – ruchy o 1 na siatce, więc wystarczy: `len(set(points[:-1])) == len(points) - 1` (żaden wierzchołek nie powtarza się), O(N).

**Krok 3. Słowo → punkty**
- `word_to_points(w: str) -> tuple[list[tuple[int,int]], tuple[int,int]]`
```
(x, y), (dx, dy) ← (0, 0), (1, 0);  P ← [(0, 0)]
dla c w w:  x += dx; y += dy; dodaj (x, y) do P
            (dx, dy) ← (−dy, dx) jeśli c = 'L' inaczej (dy, −dx)
zwróć P, (dx, dy)
```
Same liczby całkowite – brak błędów zaokrągleń, test zamknięcia jest dokładny.

**Krok 4. Skalowanie i wyśrodkowanie**
- `normalize(points) -> (xs, ys)` – odejmij środek prostokąta ograniczającego, podziel przez max(szerokość, wysokość), by każdy rząd mieścił się w [−0.5, 0.5]; potem `ax.set_aspect("equal")`, `ax.axis("off")`.

**Krok 5. Rysowanie i zapis PNG**
- `draw_snowflake(ax, n: int, fill: str | None = "lightblue") -> None` – `ax.fill(xs, ys, color=fill)` + `ax.plot(xs, ys, lw=…)`; grubość linii maleje z n (np. `lw = max(0.3, 3 / (n/3))`).
- `save_snowflake(n: int, path: str) -> None` – sprawdza n mod 3 = 1, buduje `fib_snow_word(n) * 4`, weryfikuje (krok 2, `assert`), rysuje, `fig.savefig(path, dpi=200)`.

**Krok 6. Porównanie rzędów (siatka 2×2)**
- `compare_orders(ns=(4, 7, 10, 13), path="porownanie.png") -> None` – `fig, axs = plt.subplots(2, 2)`; dla każdego n: `draw_snowflake(ax, n)`, tytuł `f"n = {n}, |q| = {len(q)}"`.
- `main()` – `argparse` (lub `input`) wczytuje n, wywołuje `save_snowflake`, opcjonalnie `compare_orders`.

**Testy końcowe:** długości = F(n); dla n ∈ {1, 4, 7, 10, 13, 16}: `is_closed` i `is_simple` prawdziwe; dla n = 6 `is_closed` fałszywe, dla n = 8 `is_simple` fałszywe (kontrprzykłady pokazujące, czemu tylko n = 3k + 1).
