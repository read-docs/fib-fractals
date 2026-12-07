"""Drzewo Fibonacciego – rekurencyjny fraktal rysowany żółwiem (turtle).

Drzewo rzędu n:
  - n <= 1  -> liść (przypadek bazowy),
  - n >= 2  -> pień, z którego wyrasta lewe poddrzewo rzędu n-1
               i prawe poddrzewo rzędu n-2.

Drzewo rzędu n ma F(n+1) liści, gdzie F(1) = 1, F(2) = 1, F(3) = 2, ...

Uruchomienie:
  python3 drzewo_fibonacciego.py         -> okno turtle (potrzebny tkinter)
  python3 drzewo_fibonacciego.py --png 9 -> zapis obrazka do pliku PNG
                                            (potrzebny matplotlib, bez okna)
"""

import math
import sys

# ---------------------------------------------------------------
# Parametry (krok 4 i 6 planu)
# ---------------------------------------------------------------
R = 0.618              # współczynnik skracania, około 1/φ
KAT_L = 30             # kąt skrętu w lewo (stopnie)
KAT_P = 30             # kąt skrętu w prawo (stopnie)
BRAZ = (101, 67, 33)   # kolor pnia
ZIELEN = (34, 139, 34)  # kolor końców gałęzi
WYSOKOSC_OKNA = 700
SZEROKOSC_OKNA = 800

# Wartości ustawiane przed rysowaniem (zależą od n)
N_START = 0
MAKS_POZIOM = 1

# Globalny licznik narysowanych liści (test 2 z kroku 8)
licznik_lisci = 0


# ---------------------------------------------------------------
# Krok 2 i 3: liczenie bez rysowania
# ---------------------------------------------------------------
def fib(k):
    """Zwraca k-tą liczbę Fibonacciego: F(1) = 1, F(2) = 1, F(3) = 2, ..."""
    a, b = 0, 1        # a = F(0), b = F(1)
    for _ in range(k):
        a, b = b, a + b
    return a


def liczba_lisci(n):
    """Liczba liści drzewa rzędu n (taka sama rekurencja jak w drzewie)."""
    if n < 0:
        raise ValueError("Rząd drzewa nie może być ujemny")
    if n <= 1:
        return 1
    return liczba_lisci(n - 1) + liczba_lisci(n - 2)


def liczba_wywolan(n):
    """Liczba wszystkich wywołań funkcji drzewo dla rzędu n."""
    if n < 0:
        raise ValueError("Rząd drzewa nie może być ujemny")
    if n <= 1:
        return 1
    return 1 + liczba_wywolan(n - 1) + liczba_wywolan(n - 2)


# ---------------------------------------------------------------
# Krok 6: kolor i grubość zależne od poziomu
# ---------------------------------------------------------------
def ustaw_parametry(n):
    """Ustawia N_START i MAKS_POZIOM dla drzewa rzędu n."""
    global N_START, MAKS_POZIOM
    N_START = n
    MAKS_POZIOM = max(1, n - 1)   # najdłuższa ścieżka; max chroni przed / 0


def mieszaj(kolor1, kolor2, s):
    """Miesza dwa kolory RGB: s = 0 daje kolor1, s = 1 daje kolor2."""
    s = min(1.0, max(0.0, s))
    return tuple(round(a + (b - a) * s) for a, b in zip(kolor1, kolor2))


def ustaw_kolor(t, poziom):
    s = poziom / MAKS_POZIOM
    t.pencolor(mieszaj(BRAZ, ZIELEN, s))
    t.pensize(max(1, N_START - poziom))


# ---------------------------------------------------------------
# Krok 1, 4, 5: rekurencyjne rysowanie
# ---------------------------------------------------------------
def wroc_do(t, pos, kier):
    """Przenosi żółwia (bez rysowania) do zapamiętanej pozycji i kierunku."""
    t.penup()
    t.setposition(pos)
    t.setheading(kier)
    t.pendown()


def narysuj_lisc(t, dl, poziom):
    global licznik_lisci
    licznik_lisci += 1
    pos, kier = t.position(), t.heading()
    ustaw_kolor(t, poziom)
    t.forward(dl * 0.5)
    t.dot(6, "green")
    wroc_do(t, pos, kier)


def drzewo(t, n, dl, poziom):
    """Rysuje drzewo Fibonacciego rzędu n; dl to długość pnia."""
    if n < 0:
        raise ValueError("Rząd drzewa nie może być ujemny")
    if n <= 1:                       # warunek stopu: liść
        narysuj_lisc(t, dl, poziom)
        return
    start, kier_start = t.position(), t.heading()   # podstawa pnia
    ustaw_kolor(t, poziom)
    t.forward(dl)                    # pień
    pos, kier = t.position(), t.heading()

    t.left(KAT_L)                    # lewe poddrzewo, rząd n-1
    drzewo(t, n - 1, dl * R, poziom + 1)
    wroc_do(t, pos, kier)

    t.right(KAT_P)                   # prawe poddrzewo, rząd n-2
    drzewo(t, n - 2, dl * R * R, poziom + 1)

    # wracamy na podstawę pnia, żeby wywołanie zostawiło żółwia tam,
    # gdzie go zastało (tego wymaga test 3)
    wroc_do(t, start, kier_start)


# ---------------------------------------------------------------
# "Papierowy żółw" – udaje turtle bez okna, zapisuje odcinki.
# Dzięki niemu można testować program i robić obrazek PNG.
# ---------------------------------------------------------------
class PapierowyZolw:
    def __init__(self):
        self.x, self.y = 0.0, 0.0
        self.kat = 0.0
        self.pisze = True
        self.kolor = (0, 0, 0)
        self.grubosc = 1
        self.odcinki = []   # (x1, y1, x2, y2, kolor, grubość)
        self.kropki = []    # (x, y, rozmiar, kolor)

    def forward(self, d):
        nx = self.x + d * math.cos(math.radians(self.kat))
        ny = self.y + d * math.sin(math.radians(self.kat))
        if self.pisze:
            self.odcinki.append((self.x, self.y, nx, ny, self.kolor, self.grubosc))
        self.x, self.y = nx, ny

    def left(self, a):
        self.kat = (self.kat + a) % 360

    def right(self, a):
        self.kat = (self.kat - a) % 360

    def position(self):
        return (self.x, self.y)

    def heading(self):
        return self.kat

    def setposition(self, pos):
        if self.pisze:
            self.odcinki.append((self.x, self.y, pos[0], pos[1], self.kolor, self.grubosc))
        self.x, self.y = pos

    def setheading(self, kat):
        self.kat = kat % 360

    def penup(self):
        self.pisze = False

    def pendown(self):
        self.pisze = True

    def pencolor(self, kolor):
        self.kolor = kolor

    def pensize(self, g):
        self.grubosc = g

    def dot(self, rozmiar, kolor):
        self.kropki.append((self.x, self.y, rozmiar, kolor))


def dlugosc_startowa():
    return WYSOKOSC_OKNA * 0.25


def czy_miesci_sie(dl0):
    """Najdłuższa ścieżka ma długość co najwyżej dl0 / (1 - R) ≈ 2,6 · dl0."""
    return dl0 / (1 - R) <= WYSOKOSC_OKNA - 40


def zapisz_png(n, plik="drzewo_fibonacciego.png"):
    """Rysuje drzewo papierowym żółwiem i zapisuje je do PNG (matplotlib)."""
    global licznik_lisci
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ustaw_parametry(n)
    licznik_lisci = 0
    t = PapierowyZolw()
    t.penup()
    t.setposition((0, -WYSOKOSC_OKNA / 2 + 20))
    t.setheading(90)
    t.pendown()
    drzewo(t, n, dlugosc_startowa(), 0)

    fig, ax = plt.subplots(figsize=(8, 7))
    for x1, y1, x2, y2, kolor, grubosc in t.odcinki:
        ax.plot([x1, x2], [y1, y2], color=[c / 255 for c in kolor],
                linewidth=grubosc, solid_capstyle="round")
    for x, y, rozmiar, kolor in t.kropki:
        ax.plot(x, y, "o", color=kolor, markersize=rozmiar * 0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Drzewo Fibonacciego rzędu {n}: {licznik_lisci} liści = F({n + 1})")
    fig.savefig(plik, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print(f"Zapisano {plik}. Liście: {licznik_lisci}")


# ---------------------------------------------------------------
# Krok 7: funkcja główna
# ---------------------------------------------------------------
def wczytaj_int(od, do):
    while True:
        tekst = input(f"Podaj rząd drzewa n ({od}–{do}): ")
        try:
            n = int(tekst)
        except ValueError:
            print("To nie jest liczba całkowita, spróbuj jeszcze raz.")
            continue
        if od <= n <= do:
            return n
        print(f"Liczba musi być z zakresu {od}–{do}.")


def main():
    import turtle   # import tutaj, żeby testy działały bez tkintera

    n = wczytaj_int(0, 15)
    ustaw_parametry(n)
    dl0 = dlugosc_startowa()
    if not czy_miesci_sie(dl0):
        print("Uwaga: drzewo może nie zmieścić się w oknie.")

    ekran = turtle.Screen()
    ekran.setup(SZEROKOSC_OKNA, WYSOKOSC_OKNA)
    ekran.title("Drzewo Fibonacciego")
    ekran.colormode(255)          # kolory jako (R, G, B) od 0 do 255
    ekran.tracer(0)               # bez animacji – rysuje się szybko
    t = turtle.Turtle()
    t.hideturtle()
    t.penup()
    t.goto(0, -WYSOKOSC_OKNA / 2 + 20)
    t.setheading(90)
    t.pendown()

    drzewo(t, n, dl0, 0)

    ekran.update()
    print("Liście:", liczba_lisci(n))
    ekran.mainloop()


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--png":
        rzad = int(sys.argv[2]) if len(sys.argv) >= 3 else 9
        zapisz_png(rzad)
    else:
        main()
