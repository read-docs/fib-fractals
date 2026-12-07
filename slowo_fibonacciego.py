"""Fraktal słowa Fibonacciego (metoda CARE, plan nr 2).

Słowo:  S0 = "1",  S1 = "0",  Sn = S(n-1) + S(n-2).
Reguła rysowania (Monnerot-Dumaine): dla k-tego znaku (k liczone od 1)
idziemy krok do przodu, a jeśli znak to "0", skręcamy o 90 stopni:
w lewo dla k parzystego, w prawo dla k nieparzystego.

Uruchomienie:
    python3 slowo_fibonacciego.py 18            # okno turtle
    python3 slowo_fibonacciego.py 18 --png      # zapis do slowo_fibonacciego.png (matplotlib)
"""

import functools
import sys
import time

MIN_N = 0          # najmniejszy dozwolony rząd
MAX_N = 25         # największy dozwolony rząd (powyżej rysunek jest gęstszy niż piksele)
OSTRZEZENIE_N = 22 # dla n > 22 wypisujemy ostrzeżenie

SZEROKOSC = 1000   # szerokość okna w pikselach
WYSOKOSC = 800     # wysokość okna w pikselach
MARGINES = 20


# ---------------------------------------------------------------------------
# Krok 1. Generowanie słowa – wersja iteracyjna (główna)
# ---------------------------------------------------------------------------
def fib_word_iter(n: int) -> str:
    """Zwraca n-te słowo Fibonacciego, licząc je w pętli."""
    if n == 0:
        return "1"
    if n == 1:
        return "0"
    a = "1"   # S0
    b = "0"   # S1
    for _ in range(n - 1):
        a, b = b, b + a   # nowe słowo = poprzednie + jeszcze wcześniejsze
    return b


# ---------------------------------------------------------------------------
# Krok 2. Wersja rekurencyjna (naiwna) i z memoizacją – do testów i porównania
# ---------------------------------------------------------------------------
licznik_wywolan = 0  # ile razy wywołano fib_word_rec (do porównania)


def fib_word_rec(n: int) -> str:
    """Dosłowne przepisanie definicji – bardzo wolne dla dużych n."""
    global licznik_wywolan
    licznik_wywolan += 1
    if n == 0:
        return "1"
    if n == 1:
        return "0"
    return fib_word_rec(n - 1) + fib_word_rec(n - 2)


@functools.lru_cache(maxsize=None)
def fib_word_memo(n: int) -> str:
    """Ta sama rekurencja, ale każde Sk liczone jest tylko raz (pamięć podręczna)."""
    if n == 0:
        return "1"
    if n == 1:
        return "0"
    return fib_word_memo(n - 1) + fib_word_memo(n - 2)


def porownaj_metody(wartosci_n=(10, 20, 25)):
    """Mierzy czas trzech wersji i liczbę wywołań naiwnej rekurencji (do sprawozdania)."""
    global licznik_wywolan
    print(f"{'n':>3} | {'wywołania rek.':>14} | {'rekurencja':>12} | {'memo':>12} | {'iteracja':>12}")
    for n in wartosci_n:
        licznik_wywolan = 0
        t0 = time.perf_counter()
        fib_word_rec(n)
        t_rec = time.perf_counter() - t0

        fib_word_memo.cache_clear()
        t0 = time.perf_counter()
        fib_word_memo(n)
        t_memo = time.perf_counter() - t0

        t0 = time.perf_counter()
        fib_word_iter(n)
        t_iter = time.perf_counter() - t0

        print(f"{n:>3} | {licznik_wywolan:>14} | {t_rec * 1000:>9.3f} ms | "
              f"{t_memo * 1000:>9.3f} ms | {t_iter * 1000:>9.3f} ms")


# ---------------------------------------------------------------------------
# Krok 4. Zamiana znaków na punkty łamanej
# ---------------------------------------------------------------------------
def word_to_points(word: str) -> list[tuple[int, int]]:
    """Zamienia słowo na listę punktów (liczby całkowite, krok długości 1)."""
    x, y = 0, 0
    dx, dy = 1, 0           # startujemy w prawo
    points = [(0, 0)]
    # UWAGA: k liczymy od 1 (enumerate(word, 1)). Gdyby liczyć od 0,
    # lewo zamieniłoby się z prawem i wyszłoby lustrzane odbicie rysunku.
    for k, c in enumerate(word, 1):
        x += dx             # najpierw krok do przodu...
        y += dy
        points.append((x, y))
        if c == "0":        # ...a potem ewentualny skręt
            if k % 2 == 0:
                dx, dy = -dy, dx    # skręt w lewo o 90 stopni
            else:
                dx, dy = dy, -dx    # skręt w prawo o 90 stopni
    return points


# ---------------------------------------------------------------------------
# Krok 5. Skalowanie do okna
# ---------------------------------------------------------------------------
def fit_to_window(points, width, height, margin):
    """Skaluje i przesuwa punkty tak, żeby rysunek był na środku okna.

    Środek okna to (0, 0) – tak jak w turtle. Proporcje są zachowane.
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    w = max(max_x - min_x, 1)   # zabezpieczenie przed dzieleniem przez 0
    h = max(max_y - min_y, 1)

    step = min((width - 2 * margin) / w, (height - 2 * margin) / h)

    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2
    return [((x - cx) * step, (y - cy) * step) for x, y in points]


# ---------------------------------------------------------------------------
# Krok 6. Wybór rzędu n przez użytkownika
# ---------------------------------------------------------------------------
def parse_order(tekst):
    """Zamienia tekst na rząd n. Zwraca liczbę albo None, gdy tekst jest błędny."""
    tekst = tekst.strip()
    try:
        n = int(tekst)
    except ValueError:
        return None
    if n < MIN_N or n > MAX_N:
        return None
    return n


def read_order(argv=None, input_fn=input) -> int:
    """Pobiera n z wiersza poleceń, a jeśli go brak (lub jest zły) – pyta użytkownika."""
    if argv is None:
        argv = sys.argv[1:]
    argumenty = [a for a in argv if not a.startswith("--")]
    if argumenty:
        n = parse_order(argumenty[0])
        if n is not None:
            return n
        print(f"Błędny argument '{argumenty[0]}' – podaj liczbę całkowitą od {MIN_N} do {MAX_N}.")

    while True:  # pytamy, aż użytkownik poda poprawną liczbę
        n = parse_order(input_fn("Podaj rząd n (5–20): "))
        if n is not None:
            return n
        print(f"To nie jest poprawny rząd. Podaj liczbę całkowitą od {MIN_N} do {MAX_N}.")


# ---------------------------------------------------------------------------
# Krok 7. Rysowanie
# ---------------------------------------------------------------------------
def draw(screen_points, tytul="Fraktal słowa Fibonacciego"):
    """Rysuje łamaną w turtle – bez animacji, jedno odświeżenie na końcu."""
    import turtle  # import tutaj, żeby testy działały bez okienka

    screen = turtle.Screen()
    screen.setup(SZEROKOSC, WYSOKOSC)
    screen.title(tytul)
    screen.tracer(0, 0)           # wyłączamy animację – inaczej n=20 trwałoby minuty
    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)

    t.penup()
    t.goto(screen_points[0])
    t.pendown()
    for p in screen_points[1:]:
        t.goto(p)
    screen.update()               # jedno odświeżenie ekranu
    return screen


def save_png(screen_points, nazwa_pliku, tytul):
    """Zapisuje rysunek do pliku PNG przy pomocy matplotlib (jedno wywołanie plot)."""
    import matplotlib
    matplotlib.use("Agg")         # rysowanie bez okienka
    import matplotlib.pyplot as plt

    xs = [p[0] for p in screen_points]
    ys = [p[1] for p in screen_points]
    fig, ax = plt.subplots(figsize=(SZEROKOSC / 100, WYSOKOSC / 100), dpi=100)
    ax.plot(xs, ys, color="navy", linewidth=0.6)
    ax.set_aspect("equal")
    ax.set_xlim(-SZEROKOSC / 2, SZEROKOSC / 2)
    ax.set_ylim(-WYSOKOSC / 2, WYSOKOSC / 2)
    ax.axis("off")
    ax.set_title(tytul)
    fig.savefig(nazwa_pliku, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    if "--porownaj" in sys.argv:
        porownaj_metody()
        return

    n = read_order()
    if n > OSTRZEZENIE_N:
        print(f"Uwaga: dla n = {n} krok będzie mniejszy niż 1 piksel – rysunek będzie bardzo gęsty.")

    t0 = time.perf_counter()
    word = fib_word_iter(n)
    points = word_to_points(word)
    screen_points = fit_to_window(points, SZEROKOSC, WYSOKOSC, margin=MARGINES)
    t_gen = time.perf_counter() - t0
    print(f"Długość słowa: {len(word)}, czas generowania punktów: {t_gen:.3f} s")

    tytul = f"Fraktal słowa Fibonacciego, n = {n}, długość = {len(word)}"

    t0 = time.perf_counter()
    if "--png" in sys.argv:
        save_png(screen_points, "slowo_fibonacciego.png", tytul)
        print(f"Zapisano slowo_fibonacciego.png, czas rysowania: {time.perf_counter() - t0:.3f} s")
    else:
        screen = draw(screen_points, tytul)
        print(f"Czas rysowania: {time.perf_counter() - t0:.3f} s")
        screen.exitonclick()      # okno zamyka się po kliknięciu


if __name__ == "__main__":
    main()
