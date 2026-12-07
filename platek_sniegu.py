"""
Płatek śniegu Fibonacciego.

Słowa q_n nad alfabetem {L, R}:
    q0 = "" (słowo puste), q1 = "R",
    q_n = q_{n-1} + q_{n-2}          gdy n mod 3 == 2,
    q_n = q_{n-1} + neg(q_{n-2})     gdy n mod 3 == 0 lub 1,
gdzie neg zamienia L <-> R. Długość |q_n| = F(n) (liczby Fibonacciego).

Żółw na kratce: dla każdej litery robi krok o 1, a potem skręca o 90 stopni
(L - w lewo, R - w prawo). Słowo q_n powtórzone 4 razy daje zamkniętą,
nieprzecinającą się krzywą - płatek śniegu. Działa to tylko dla n = 3k + 1
(n = 1, 4, 7, 10, 13, 16, ...).

Uruchomienie:
    python3 platek_sniegu.py                -> pyta o k, rysuje płatek
    python3 platek_sniegu.py -k 5           -> n = 16, zapis do platek_sniegu.png
    python3 platek_sniegu.py -k 5 --porownanie
    python3 platek_sniegu.py --testy        -> tylko testy poprawności
"""

import argparse

import matplotlib

matplotlib.use("Agg")  # rysujemy od razu do pliku, bez okienka
import matplotlib.pyplot as plt


# ---------------------------------------------------------------
# Krok 1. Generowanie słów i negacja
# ---------------------------------------------------------------

def negate(w: str) -> str:
    """Zamienia każde L na R i każde R na L."""
    return w.translate(str.maketrans("LR", "RL"))


def fib_snow_word(n: int) -> str:
    """Zwraca słowo q_n (liczone w pętli, bez rekurencji)."""
    if n == 0:
        return ""
    a, b = "", "R"  # a = q0, b = q1
    for k in range(2, n + 1):
        if k % 3 == 2:
            a, b = b, b + a
        else:
            a, b = b, b + negate(a)
    return b


# ---------------------------------------------------------------
# Krok 2. Sprawdzanie poprawności
# ---------------------------------------------------------------

def turn_balance(w: str) -> int:
    """Liczba skrętów w lewo minus liczba skrętów w prawo."""
    return w.count("L") - w.count("R")


def is_closed(points, final_dir) -> bool:
    """Czy żółw wrócił do (0, 0) i patrzy w tę samą stronę co na początku?"""
    return points[-1] == (0, 0) and final_dir == (1, 0)


def is_simple(points) -> bool:
    """Czy krzywa nie przecina samej siebie?

    Żółw chodzi po kratce o 1, więc wystarczy sprawdzić, że żaden punkt
    się nie powtarza (oprócz ostatniego, który ma być równy pierwszemu).
    """
    return len(set(points[:-1])) == len(points) - 1


# ---------------------------------------------------------------
# Krok 3. Słowo -> punkty
# ---------------------------------------------------------------

def word_to_points(w: str) -> tuple[list[tuple[int, int]], tuple[int, int]]:
    """Przechodzi żółwiem po słowie. Zwraca listę punktów i końcowy kierunek."""
    x, y = 0, 0
    dx, dy = 1, 0  # na początku idziemy w prawo
    points = [(0, 0)]
    for c in w:
        # krok o 1
        x += dx
        y += dy
        points.append((x, y))
        # skręt o 90 stopni
        if c == "L":
            dx, dy = -dy, dx
        else:
            dx, dy = dy, -dx
    return points, (dx, dy)


# ---------------------------------------------------------------
# Krok 4. Skalowanie i wyśrodkowanie
# ---------------------------------------------------------------

def normalize(points):
    """Przesuwa rysunek na środek i zmniejsza go do kwadratu [-0.5, 0.5]."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    sx = (min(xs) + max(xs)) / 2
    sy = (min(ys) + max(ys)) / 2
    rozmiar = max(max(xs) - min(xs), max(ys) - min(ys))
    xs = [(x - sx) / rozmiar for x in xs]
    ys = [(y - sy) / rozmiar for y in ys]
    return xs, ys


# ---------------------------------------------------------------
# Krok 5. Rysowanie i zapis PNG
# ---------------------------------------------------------------

def draw_snowflake(ax, n: int, fill: str | None = "lightblue") -> None:
    """Rysuje płatek rzędu n na podanych osiach."""
    word = fib_snow_word(n) * 4
    points, _ = word_to_points(word)
    xs, ys = normalize(points)
    if fill is not None:
        ax.fill(xs, ys, color=fill)
    lw = max(0.3, 3 / (n / 3))  # im większe n, tym cieńsza linia
    ax.plot(xs, ys, color="navy", lw=lw, solid_capstyle="projecting")
    ax.set_aspect("equal")
    ax.margins(0.03)  # mały margines, żeby gruba linia nie była ucięta
    ax.axis("off")


def save_snowflake(n: int, path: str) -> None:
    """Sprawdza płatek rzędu n i zapisuje jego rysunek do pliku PNG."""
    if n % 3 != 1:
        raise ValueError(f"n = {n} nie jest postaci 3k + 1 - to nie będzie płatek!")
    q = fib_snow_word(n)
    word = q * 4
    points, final_dir = word_to_points(word)
    # weryfikacja z kroku 2
    assert abs(turn_balance(word)) == 4, "suma skrętów to nie pełny obrót"
    assert is_closed(points, final_dir), "krzywa się nie zamyka"
    assert is_simple(points), "krzywa przecina samą siebie"

    fig, ax = plt.subplots(figsize=(6, 6))
    draw_snowflake(ax, n)
    ax.set_title(f"Płatek śniegu Fibonacciego, n = {n}, |q| = {len(q)}")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"Zapisano {path} (n = {n}, obwód = {len(word)} kroków)")


# ---------------------------------------------------------------
# Krok 6. Porównanie rzędów (siatka 2x2)
# ---------------------------------------------------------------

def compare_orders(ns=(4, 7, 10, 13), path="porownanie.png") -> None:
    """Rysuje cztery płatki różnych rzędów obok siebie."""
    fig, axs = plt.subplots(2, 2, figsize=(8, 8))
    for ax, n in zip(axs.flat, ns):
        q = fib_snow_word(n)
        draw_snowflake(ax, n)
        ax.set_title(f"n = {n}, |q| = {len(q)}")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"Zapisano {path}")


# ---------------------------------------------------------------
# Testy końcowe
# ---------------------------------------------------------------

def fib(n: int) -> int:
    """Zwykła liczba Fibonacciego F(n): F(0)=0, F(1)=1."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def run_tests() -> None:
    """Sprawdza, czy wszystko działa tak, jak mówi teoria."""
    # pierwsze słowa
    assert fib_snow_word(2) == "R"
    assert fib_snow_word(3) == "RL"
    # q4 = q3 + neg(q2) = "RL" + "L" (w planie omyłkowo napisano "RLR")
    assert fib_snow_word(4) == "RLL"
    # długości to liczby Fibonacciego
    for n in range(0, 20):
        assert len(fib_snow_word(n)) == fib(n), f"zła długość dla n = {n}"
    print("Długości |q_n| = F(n) dla n = 0..19: OK")

    # płatki dla n = 3k + 1
    for n in (1, 4, 7, 10, 13, 16):
        word = fib_snow_word(n) * 4
        points, final_dir = word_to_points(word)
        zamk = is_closed(points, final_dir)
        prosta = is_simple(points)
        print(f"n = {n:2}: |q| = {len(word) // 4:4}, obwód = {len(word):4}, "
              f"skręty = {turn_balance(word):+d}, zamknięta = {zamk}, "
              f"bez przecięć = {prosta}")
        assert zamk and prosta

    # kontrprzykłady: dlaczego tylko n = 3k + 1
    points, final_dir = word_to_points(fib_snow_word(6) * 4)
    print(f"n =  6: zamknięta = {is_closed(points, final_dir)} (oczekiwane False)")
    assert not is_closed(points, final_dir)
    points, final_dir = word_to_points(fib_snow_word(8) * 4)
    print(f"n =  8: zamknięta = {is_closed(points, final_dir)}, "
          f"bez przecięć = {is_simple(points)} (oczekiwane False)")
    assert not is_simple(points)
    print("Wszystkie testy zaliczone!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Płatek śniegu Fibonacciego")
    parser.add_argument("-k", type=int, help="rząd płatka to n = 3k + 1")
    parser.add_argument("-o", "--plik", default="platek_sniegu.png",
                        help="nazwa pliku PNG")
    parser.add_argument("--porownanie", action="store_true",
                        help="zapisz też porównanie 2x2 (platek_sniegu_porownanie.png)")
    parser.add_argument("--testy", action="store_true",
                        help="uruchom tylko testy")
    args = parser.parse_args()

    if args.testy:
        run_tests()
        return

    k = args.k
    if k is None:
        k = int(input("Podaj k (rząd płatka n = 3k + 1, np. 5 daje n = 16): "))
    if k < 0:
        print("k musi być nieujemne!")
        return
    n = 3 * k + 1
    save_snowflake(n, args.plik)
    if args.porownanie:
        compare_orders(path="platek_sniegu_porownanie.png")


if __name__ == "__main__":
    main()
