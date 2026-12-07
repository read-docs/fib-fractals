# Metoda CRAFT – Złota spirala Fibonacciego (kwadraty + łuki): plan projektu

*Piszę jako nauczyciel informatyki i programista grafiki. Plan jest dla ucznia, który zna pętle, funkcje i listy w Pythonie, ale jeszcze nie rysował grafiki. Poniżej są tylko kroki i nazwy funkcji. Kod piszesz sam.*

---

## Pomysł w jednym akapicie

Kwadraty dokładamy jeden po drugim, **przeciwnie do ruchu wskazówek zegara**: w prawo, w górę, w lewo, w dół, potem znowu w prawo i tak dalej. Pamiętamy prostokąt, który obejmuje wszystkie narysowane już kwadraty (nazwiemy go „ramką”). Nowy kwadrat zawsze przykleja się do jednego boku ramki. W każdym kwadracie rysujemy ćwiartkę okręgu, czyli łuk o kącie 90°. Łuki z kolejnych kwadratów łączą się w spiralę.

Najpierw liczymy wszystko na „matematycznych” współrzędnych (bok = 1, 1, 2, 3, 5, …). Dopiero na końcu przeliczamy je na piksele i rysujemy. Dzięki temu obliczenia i rysowanie są od siebie oddzielone, więc łatwiej znaleźć błąd.

---

## Etapy

### 1. Szkic na kartce (bez komputera)

- **Cel:** zrozumieć, jak układają się kwadraty, zanim powstanie jakikolwiek kod.
- **Potrzebne pojęcia:** układ współrzędnych (x w prawo, y w górę), lewy dolny róg kwadratu, prostokąt otaczający („ramka”).
- **Funkcje do napisania:** brak.
- **Co zrobić:** na kartce w kratkę narysuj kwadraty 1, 1, 2, 3, 5, 8. Zapisz lewy dolny róg każdego z nich. Wynik powinien wyglądać tak:

  | nr | bok | kierunek | lewy dolny róg (x, y) |
  |----|-----|----------|------------------------|
  | 0  | 1   | start    | (0, 0)                 |
  | 1  | 1   | prawo    | (1, 0)                 |
  | 2  | 2   | góra     | (0, 1)                 |
  | 3  | 3   | lewo     | (-3, 0)                |
  | 4  | 5   | dół      | (-3, -5)               |
  | 5  | 8   | prawo    | (2, -5)                |

- **Jak sprawdzić:** kwadraty nie mogą na siebie nachodzić ani mieć dziur między sobą. Po każdym kroku wszystkie razem tworzą prostokąt.

### 2. Generowanie ciągu Fibonacciego

- **Cel:** dostać listę długości boków.
- **Potrzebne pojęcia:** lista, pętla `for`, dopisywanie do listy (`append`), każdy wyraz to suma dwóch poprzednich.
- **Funkcje do napisania:**
  - `fibonacci(n: int) -> list[int]`: zwraca listę `n` pierwszych liczb ciągu, zaczynając od `1, 1`.
- **Jak sprawdzić:** `fibonacci(8)` powinno zwrócić `[1, 1, 2, 3, 5, 8, 13, 21]`. Przetestuj też `n = 1` i `n = 2`, bo przy krótkich listach łatwo o błąd.

### 3. Kierunki i pozycje kwadratów

- **Cel:** dla każdego kwadratu obliczyć lewy dolny róg `(x, y)` i kierunek, w którym go dołożono.
- **Potrzebne pojęcia:** reszta z dzielenia `%` (kierunki powtarzają się co 4), krotka, ramka zapisana jako `(xmin, ymin, xmax, ymax)`.
- **Zasada:** kierunki mają numery `0 = prawo, 1 = góra, 2 = lewo, 3 = dół`. Kwadrat nr `i` (licząc od 0) dostaje kierunek `(i - 1) % 4`, więc pierwszy kwadrat ma kierunek „dół”. Pierwszy kwadrat stawiamy w `(0, 0)`. Każdy następny o boku `s` kładziemy tak:

  | kierunek | x          | y          |
  |----------|------------|------------|
  | prawo    | `xmax`     | `ymin`     |
  | góra     | `xmax - s` | `ymax`     |
  | lewo     | `xmin - s` | `ymax - s` |
  | dół      | `xmin`     | `ymin - s` |

  Po dołożeniu kwadratu poszerzamy ramkę tak, żeby go obejmowała.
- **Funkcje do napisania:**
  - `place_square(box: tuple, side: int, direction: int) -> tuple[int, int]`: na podstawie ramki, boku i kierunku zwraca lewy dolny róg nowego kwadratu.
  - `extend_box(box: tuple, x: int, y: int, side: int) -> tuple`: zwraca nową ramkę, która obejmuje stary prostokąt i nowy kwadrat.
  - `compute_squares(sides: list[int]) -> list[tuple]`: dla całej listy boków zwraca listę krotek `(x, y, bok, kierunek)`.
- **Jak sprawdzić:** wypisz wynik `compute_squares(fibonacci(6))` przez `print`. Musi się zgadzać z tabelą z etapu 1. To najważniejszy test w całym projekcie, bo jeśli tu jest błąd, rysunek też będzie zły.

### 4. Parametry łuków

- **Cel:** dla każdego kwadratu obliczyć środek łuku i kąt, od którego łuk się zaczyna.
- **Potrzebne pojęcia:** okrąg (środek, promień), kąt w stopniach, ćwiartka okręgu (90°).
- **Zasada:** promień łuku jest równy bokowi kwadratu. Środek leży w jednym z rogów kwadratu:

  | kierunek | róg będący środkiem łuku | kąt początkowy |
  |----------|--------------------------|----------------|
  | prawo    | lewy górny               | 270°           |
  | góra     | lewy dolny               | 0°             |
  | lewo     | prawy dolny              | 90°            |
  | dół      | prawy górny              | 180°           |

  Wszystkie cztery przypadki mieści jeden wzór: kąt początkowy = `(270 + 90 · kierunek) % 360`. Kąt końcowy jest zawsze o 90° większy.
- **Funkcje do napisania:**
  - `arc_params(x: int, y: int, side: int, direction: int) -> tuple[int, int, int]`: zwraca środek łuku `(cx, cy)` i kąt początkowy w stopniach.
- **Jak sprawdzić:** policz na kartce punkt startu łuku `(cx + r·cos(kąt), cy + r·sin(kąt))` i punkt końca (kąt + 90°). Koniec łuku w kwadracie `i` musi wypaść dokładnie w miejscu, gdzie zaczyna się łuk w kwadracie `i + 1`. Przykład: łuk w kwadracie nr 2 kończy się w `(0, 3)` i tam zaczyna się łuk w kwadracie nr 3.

### 5. Skalowanie i środkowanie rysunku

- **Cel:** zamienić małe liczby (1, 2, 3…) na piksele, tak żeby cała spirala zmieściła się w oknie i była na środku.
- **Potrzebne pojęcia:** skala (ile pikseli na jedną jednostkę), przesunięcie (offset), środek prostokąta.
- **Funkcje do napisania:**
  - `compute_scale(box: tuple, width: int, height: int, margin: int) -> float`: zwraca skalę, przy której ramka zmieści się w oknie razem z marginesem.
  - `to_screen(x: float, y: float, scale: float, box: tuple) -> tuple[float, float]`: przelicza punkt matematyczny na współrzędne ekranu, tak żeby środek ramki wypadł w środku okna.
- **Jak sprawdzić:** przelicz cztery rogi ramki. Wszystkie muszą wypaść w oknie: w `turtle` środek okna to `(0, 0)`, więc współrzędne powinny mieścić się w przedziale od `-width/2` do `width/2` (dla y analogicznie z `height`).

### 6. Rysowanie kwadratów

- **Cel:** zobaczyć na ekranie same kwadraty, jeszcze bez spirali.
- **Potrzebne pojęcia:** żółw (`turtle.Turtle`), podnoszenie i opuszczanie pisaka (`penup` / `pendown`), `goto`, `setheading`. W `matplotlib` odpowiednikiem jest `patches.Rectangle`.
- **Funkcje do napisania:**
  - `setup_screen(width: int, height: int) -> turtle.Turtle`: tworzy okno i żółwia, ustawia szybkość i wyłącza zbędną animację.
  - `draw_square(t: turtle.Turtle, x: float, y: float, side: float) -> None`: rysuje kwadrat, którego lewy dolny róg jest w `(x, y)` (już w pikselach).
- **Jak sprawdzić:** rysunek ma wyglądać jak szkic z etapu 1. Zacznij od 3–4 kwadratów, potem zwiększ ich liczbę do 10.

### 7. Rysowanie łuków spirali

- **Cel:** narysować w każdym kwadracie ćwiartkę okręgu.
- **Potrzebne pojęcia:** `turtle.circle(r, 90)` rysuje łuk o kącie 90°. Środek tego okręgu leży **po lewej stronie** żółwia. Moduł `math` (`cos`, `sin`, `radians`). W `matplotlib` jest gotowe `patches.Arc(środek, 2r, 2r, theta1=..., theta2=...)`.
- **Sposób (turtle):** podnieś pisak i przejdź do punktu startu łuku. Ustaw kierunek żółwia na `kąt_początkowy + 90` (wtedy środek okręgu jest po jego lewej stronie). Opuść pisak i wywołaj `circle(r, 90)`.
- **Funkcje do napisania:**
  - `draw_arc(t: turtle.Turtle, cx: float, cy: float, r: float, start_angle: float) -> None`: rysuje łuk 90° wokół środka `(cx, cy)`, zaczynając od kąta `start_angle`, przeciwnie do ruchu wskazówek zegara.
- **Jak sprawdzić:** spirala ma być jedną gładką linią, bez schodków i bez przerw na granicach kwadratów. Każdy łuk powinien dotykać dwóch przeciwległych rogów swojego kwadratu.

### 8. Złożenie całości

- **Cel:** jeden program, który dostaje liczbę kwadratów i rysuje cały obrazek.
- **Potrzebne pojęcia:** funkcja główna, `if __name__ == "__main__":`, `turtle.done()`.
- **Funkcje do napisania:**
  - `draw_golden_spiral(n: int, width: int = 800, height: int = 600) -> None`: wywołuje po kolei etapy 2–7 dla `n` kwadratów.
- **Jak sprawdzić:** uruchom program dla `n = 1, 2, 5, 10, 15`. Dla każdej wartości obrazek musi być wyśrodkowany i cały mieścić się w oknie.

### 9. Ulepszenia (dla chętnych)

- **Cel:** dopracować wygląd.
- **Pomysły:** inny kolor wypełnienia dla każdego kwadratu, liczba Fibonacciego wpisana w środek kwadratu (`t.write`), grubsza linia spirali, powolna animacja dokładania kwadratów, druga wersja programu w `matplotlib`.
- **Funkcje do napisania (przykładowo):**
  - `label_square(t: turtle.Turtle, x: float, y: float, side: float, value: int) -> None`: wpisuje liczbę w środek kwadratu.
- **Jak sprawdzić:** dla dużych `n` napisy w najmniejszych kwadratach będą nieczytelne. Pokazuj liczbę tylko wtedy, gdy kwadrat ma np. ponad 20 px boku.

---

## Typowe błędy i jak ich uniknąć

1. **Zła kolejność kierunków.** Jeśli raz idziesz zgodnie z ruchem wskazówek zegara, a raz przeciwnie, kwadraty zaczną na siebie nachodzić. Wybierz jedną kolejność (prawo → góra → lewo → dół) i trzymaj się jej w etapach 3 i 4.
2. **Przesunięcie numeru kierunku o jeden.** Pierwszy kwadrat ma kierunek „dół”, czyli `(0 - 1) % 4 = 3`. Gdy o tym zapomnisz, wszystkie łuki będą obrócone o 90°.
3. **Środek łuku nie w tym rogu.** Wtedy łuk „wystaje” z kwadratu albo wygina się w złą stronę. Porównaj swój kod z tabelą z etapu 4.
4. **Zły kierunek żółwia przed `circle`.** `circle` rysuje okrąg, którego środek jest po lewej stronie żółwia. Kierunek musi być równy `kąt_początkowy + 90`, a nie samemu kątowi początkowemu.
5. **Stopnie i radiany.** `math.cos` i `math.sin` przyjmują kąt w radianach, a `turtle` używa stopni. Zamieniaj kąty przez `math.radians`.
6. **Rysowanie z opuszczonym pisakiem.** Przed każdym `goto` podnieś pisak (`penup`), inaczej na rysunku pojawią się dodatkowe kreski.
7. **Brak skalowania.** Bez etapu 5 dla dużych `n` rysunek wychodzi poza okno, a dla małych jest malutki.
8. **Spłaszczony rysunek w matplotlib.** Bez `ax.set_aspect("equal")` kwadraty wychodzą jako prostokąty, a łuki jako fragmenty elips.
9. **Za długie rysowanie.** Dla `n > 12` żółw rysuje bardzo wolno. Użyj `screen.tracer(0)` i na końcu `screen.update()` albo ustaw `t.speed(0)`.

---

## Szacowany czas

| Etap | Szacowany czas |
|------|----------------|
| 1. Szkic na kartce | 15 min |
| 2. Ciąg Fibonacciego | 10 min |
| 3. Pozycje kwadratów | 30–40 min |
| 4. Parametry łuków | 20 min |
| 5. Skalowanie i środkowanie | 20 min |
| 6. Rysowanie kwadratów | 20 min |
| 7. Rysowanie łuków | 30 min |
| 8. Złożenie całości i testy | 15 min |
| 9. Ulepszenia (opcjonalnie) | 30+ min |
| **Razem (bez ulepszeń)** | **ok. 2,5–3 h** |
