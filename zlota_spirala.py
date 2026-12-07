"""Złota spirala Fibonacciego (kwadraty + łuki).

Program realizuje plan z pliku plan_1_CRAFT_zlota_spirala.md.

Uruchamianie:
    python3 zlota_spirala.py            -> rysuje 10 kwadratów w oknie turtle
    python3 zlota_spirala.py 15         -> rysuje 15 kwadratów w oknie turtle
    python3 zlota_spirala.py --test     -> sprawdza obliczenia (bez okna)
    python3 zlota_spirala.py --png 10   -> zapisuje obrazek zlota_spirala.png
                                           (potrzebny matplotlib)
"""

from __future__ import annotations

import math
import sys

# turtle potrzebuje biblioteki tkinter. Jeśli jej nie ma, obliczenia
# i tak działają, tylko nie da się otworzyć okna.
try:
    import turtle
except ImportError:
    turtle = None

# Numery kierunków
PRAWO = 0
GORA = 1
LEWO = 2
DOL = 3

NAZWY_KIERUNKOW = ["prawo", "góra", "lewo", "dół"]


# ---------------------------------------------------------------
# Etap 2. Ciąg Fibonacciego
# ---------------------------------------------------------------

def fibonacci(n: int) -> list[int]:
    """Zwraca listę n pierwszych liczb Fibonacciego: 1, 1, 2, 3, 5, ..."""
    ciag = []
    for i in range(n):
        if i < 2:
            ciag.append(1)
        else:
            ciag.append(ciag[i - 1] + ciag[i - 2])
    return ciag


# ---------------------------------------------------------------
# Etap 3. Kierunki i pozycje kwadratów
# Ramka (box) to krotka (xmin, ymin, xmax, ymax).
# ---------------------------------------------------------------

def place_square(box: tuple, side: int, direction: int) -> tuple[int, int]:
    """Zwraca lewy dolny róg nowego kwadratu przyklejonego do ramki."""
    xmin, ymin, xmax, ymax = box
    s = side
    if direction == PRAWO:
        return (xmax, ymin)
    elif direction == GORA:
        return (xmax - s, ymax)
    elif direction == LEWO:
        return (xmin - s, ymax - s)
    else:  # DOL
        return (xmin, ymin - s)


def extend_box(box: tuple, x: int, y: int, side: int) -> tuple:
    """Zwraca nową ramkę, która obejmuje starą ramkę i nowy kwadrat."""
    xmin, ymin, xmax, ymax = box
    return (min(xmin, x), min(ymin, y),
            max(xmax, x + side), max(ymax, y + side))


def compute_squares(sides: list[int]) -> list[tuple]:
    """Dla listy boków zwraca listę krotek (x, y, bok, kierunek)."""
    squares = []
    box = None
    for i in range(len(sides)):
        s = sides[i]
        direction = (i - 1) % 4      # pierwszy kwadrat ma kierunek "dół" (3)
        if i == 0:
            x, y = 0, 0              # pierwszy kwadrat stoi w (0, 0)
            box = (0, 0, s, s)
        else:
            x, y = place_square(box, s, direction)
            box = extend_box(box, x, y, s)
        squares.append((x, y, s, direction))
    return squares


def squares_box(squares: list[tuple]) -> tuple:
    """Pomocnicza: ramka obejmująca wszystkie kwadraty z listy."""
    box = (0, 0, 0, 0)
    for x, y, s, d in squares:
        box = extend_box(box, x, y, s)
    return box


# ---------------------------------------------------------------
# Etap 4. Parametry łuków
# ---------------------------------------------------------------

def arc_params(x: int, y: int, side: int, direction: int) -> tuple[int, int, int]:
    """Zwraca (cx, cy, kąt_początkowy) łuku w kwadracie.

    Promień łuku jest równy bokowi kwadratu.
    """
    if direction == PRAWO:        # lewy górny róg
        cx, cy = x, y + side
    elif direction == GORA:       # lewy dolny róg
        cx, cy = x, y
    elif direction == LEWO:       # prawy dolny róg
        cx, cy = x + side, y
    else:                         # DOL: prawy górny róg
        cx, cy = x + side, y + side
    start_angle = (270 + 90 * direction) % 360
    return (cx, cy, start_angle)


def arc_point(cx: float, cy: float, r: float, angle: float) -> tuple[float, float]:
    """Pomocnicza: punkt na okręgu o środku (cx, cy) dla kąta w stopniach."""
    a = math.radians(angle)       # cos i sin chcą radianów!
    return (cx + r * math.cos(a), cy + r * math.sin(a))


# ---------------------------------------------------------------
# Etap 5. Skalowanie i środkowanie
# ---------------------------------------------------------------

def compute_scale(box: tuple, width: int, height: int, margin: int) -> float:
    """Ile pikseli na jedną jednostkę, żeby ramka zmieściła się w oknie."""
    xmin, ymin, xmax, ymax = box
    skala_x = (width - 2 * margin) / (xmax - xmin)
    skala_y = (height - 2 * margin) / (ymax - ymin)
    return min(skala_x, skala_y)


def to_screen(x: float, y: float, scale: float, box: tuple) -> tuple[float, float]:
    """Zamienia punkt matematyczny na piksele (środek okna to (0, 0))."""
    xmin, ymin, xmax, ymax = box
    srodek_x = (xmin + xmax) / 2
    srodek_y = (ymin + ymax) / 2
    return ((x - srodek_x) * scale, (y - srodek_y) * scale)


# ---------------------------------------------------------------
# Etapy 6 i 7. Rysowanie (turtle)
# ---------------------------------------------------------------

def setup_screen(width: int, height: int) -> turtle.Turtle:
    """Tworzy okno i żółwia."""
    screen = turtle.Screen()
    screen.setup(width + 20, height + 20)
    screen.title("Złota spirala Fibonacciego")
    screen.tracer(0)              # bez animacji, rysujemy od razu
    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)
    return t


def draw_square(t: turtle.Turtle, x: float, y: float, side: float) -> None:
    """Rysuje kwadrat o lewym dolnym rogu (x, y) w pikselach."""
    t.penup()
    t.goto(x, y)
    t.setheading(0)
    t.pendown()
    for _ in range(4):
        t.forward(side)
        t.left(90)
    t.penup()


def draw_arc(t: turtle.Turtle, cx: float, cy: float, r: float, start_angle: float) -> None:
    """Rysuje łuk 90° wokół (cx, cy), przeciwnie do ruchu wskazówek zegara."""
    sx, sy = arc_point(cx, cy, r, start_angle)
    t.penup()
    t.goto(sx, sy)
    t.setheading(start_angle + 90)   # środek okręgu jest po lewej stronie żółwia
    t.pendown()
    t.circle(r, 90)
    t.penup()


def label_square(t: turtle.Turtle, x: float, y: float, side: float, value: int) -> None:
    """Wpisuje liczbę w środek kwadratu (tylko gdy kwadrat jest duży)."""
    if side <= 20:
        return
    t.penup()
    t.goto(x + side / 2, y + side / 2 - 7)
    t.write(str(value), align="center", font=("Arial", 12, "normal"))


# ---------------------------------------------------------------
# Etap 8. Złożenie całości
# ---------------------------------------------------------------

def draw_golden_spiral(n: int, width: int = 800, height: int = 600) -> None:
    """Rysuje n kwadratów i złotą spiralę w oknie turtle."""
    if turtle is None:
        print("Brak modułu turtle/tkinter. Użyj opcji --png albo --test.")
        return
    sides = fibonacci(n)
    squares = compute_squares(sides)
    box = squares_box(squares)
    scale = compute_scale(box, width, height, 20)

    t = setup_screen(width, height)

    # najpierw kwadraty
    t.pencolor("gray")
    t.pensize(1)
    for x, y, s, d in squares:
        px, py = to_screen(x, y, scale, box)
        draw_square(t, px, py, s * scale)
        label_square(t, px, py, s * scale, s)

    # potem spirala
    t.pencolor("darkorange")
    t.pensize(3)
    for x, y, s, d in squares:
        cx, cy, kat = arc_params(x, y, s, d)
        pcx, pcy = to_screen(cx, cy, scale, box)
        draw_arc(t, pcx, pcy, s * scale, kat)

    turtle.Screen().update()
    turtle.done()


# ---------------------------------------------------------------
# Etap 9 (dla chętnych). Wersja w matplotlib -> plik PNG
# ---------------------------------------------------------------

def save_png(n: int, filename: str = "zlota_spirala.png") -> None:
    """Rysuje to samo w matplotlib i zapisuje do pliku PNG."""
    import matplotlib
    matplotlib.use("Agg")         # bez okna, tylko plik
    import matplotlib.pyplot as plt
    from matplotlib import patches

    squares = compute_squares(fibonacci(n))
    box = squares_box(squares)
    xmin, ymin, xmax, ymax = box

    fig, ax = plt.subplots(figsize=(8, 6))
    kolory = ["#fde2e4", "#e2ece9", "#dfe7fd", "#fff1e6"]
    for i, (x, y, s, d) in enumerate(squares):
        ax.add_patch(patches.Rectangle((x, y), s, s, facecolor=kolory[i % 4],
                                       edgecolor="gray"))
        # liczba tylko w kwadratach, które nie są za małe
        if s / (xmax - xmin) > 0.04:
            ax.text(x + s / 2, y + s / 2, str(s), ha="center", va="center",
                    fontsize=10, color="dimgray")
    for x, y, s, d in squares:
        cx, cy, kat = arc_params(x, y, s, d)
        ax.add_patch(patches.Arc((cx, cy), 2 * s, 2 * s, theta1=kat,
                                 theta2=kat + 90, color="darkorange", linewidth=2.5))

    zapas = 0.02 * (xmax - xmin)  # mały margines, żeby gruba linia nie była ucięta
    ax.set_xlim(xmin - zapas, xmax + zapas)
    ax.set_ylim(ymin - zapas, ymax + zapas)
    ax.set_aspect("equal")        # bez tego kwadraty byłyby prostokątami
    ax.axis("off")
    ax.set_title(f"Złota spirala Fibonacciego, {n} kwadratów")
    fig.savefig(filename, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print("Zapisano", filename)


# ---------------------------------------------------------------
# Testy z planu (działają bez okna)
# ---------------------------------------------------------------

def run_tests() -> None:
    # Etap 2
    assert fibonacci(8) == [1, 1, 2, 3, 5, 8, 13, 21]
    assert fibonacci(1) == [1]
    assert fibonacci(2) == [1, 1]
    assert fibonacci(0) == []
    print("Etap 2: fibonacci OK")

    # Etap 3: tabela z etapu 1
    oczekiwane = [(0, 0, 1, DOL), (1, 0, 1, PRAWO), (0, 1, 2, GORA),
                  (-3, 0, 3, LEWO), (-3, -5, 5, DOL), (2, -5, 8, PRAWO)]
    wynik = compute_squares(fibonacci(6))
    for x, y, s, d in wynik:
        print(f"  bok {s:2d}, kierunek {NAZWY_KIERUNKOW[d]:5s}, róg ({x}, {y})")
    assert wynik == oczekiwane

    # kwadraty nie nachodzą na siebie i razem tworzą prostokąt
    for n in range(1, 16):
        sq = compute_squares(fibonacci(n))
        xmin, ymin, xmax, ymax = squares_box(sq)
        pole_ramki = (xmax - xmin) * (ymax - ymin)
        pole_kwadratow = sum(s * s for x, y, s, d in sq)
        assert pole_ramki == pole_kwadratow, n
        for i in range(len(sq)):
            for j in range(i + 1, len(sq)):
                x1, y1, s1, _ = sq[i]
                x2, y2, s2, _ = sq[j]
                nachodza = (x1 < x2 + s2 and x2 < x1 + s1 and
                            y1 < y2 + s2 and y2 < y1 + s1)
                assert not nachodza, (n, i, j)
    print("Etap 3: compute_squares OK (zgodne z tabelą, brak nakładania, ramka = prostokąt)")

    # Etap 4: koniec łuku i = początek łuku i+1, łuk w swoim kwadracie
    sq = compute_squares(fibonacci(15))
    konce = []
    for x, y, s, d in sq:
        cx, cy, kat = arc_params(x, y, s, d)
        start = arc_point(cx, cy, s, kat)
        koniec = arc_point(cx, cy, s, kat + 90)
        # oba końce łuku to rogi kwadratu
        rogi = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
        for p in (start, koniec):
            assert any(abs(p[0] - rx) < 1e-6 and abs(p[1] - ry) < 1e-6
                       for rx, ry in rogi)
        konce.append((start, koniec))
    for i in range(len(konce) - 1):
        a = konce[i][1]
        b = konce[i + 1][0]
        assert abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6, i
    k2 = konce[2][1]
    assert round(k2[0]) == 0 and round(k2[1]) == 3   # przykład z planu
    print("Etap 4: arc_params OK (łuki łączą się, łuk nr 2 kończy się w (0, 3))")

    # Etap 5: rogi ramki mieszczą się w oknie i obrazek jest wyśrodkowany
    w, h = 800, 600
    for n in (1, 2, 5, 10, 15):
        box = squares_box(compute_squares(fibonacci(n)))
        scale = compute_scale(box, w, h, 20)
        xmin, ymin, xmax, ymax = box
        rogi = [to_screen(px, py, scale, box)
                for px in (xmin, xmax) for py in (ymin, ymax)]
        for px, py in rogi:
            assert -w / 2 <= px <= w / 2 and -h / 2 <= py <= h / 2, (n, px, py)
        sx = sum(p[0] for p in rogi) / 4
        sy = sum(p[1] for p in rogi) / 4
        assert abs(sx) < 1e-6 and abs(sy) < 1e-6
    print("Etap 5: compute_scale i to_screen OK dla n = 1, 2, 5, 10, 15")

    print("Wszystkie testy przeszły.")


if __name__ == "__main__":
    argumenty = sys.argv[1:]
    if "--test" in argumenty:
        run_tests()
    elif "--png" in argumenty:
        reszta = [a for a in argumenty if a != "--png"]
        n = int(reszta[0]) if reszta else 10
        save_png(n)
    else:
        n = int(argumenty[0]) if argumenty else 10
        draw_golden_spiral(n)
