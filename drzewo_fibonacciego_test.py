"""Testy drzewa Fibonacciego (krok 8 planu). Działają bez okna.

Uruchomienie:  python3 drzewo_fibonacciego_test.py
"""

import unittest

import drzewo_fibonacciego as d


def narysuj(n, dl=100):
    """Rysuje drzewo papierowym żółwiem, zwraca żółwia i punkt startu."""
    d.ustaw_parametry(n)
    d.licznik_lisci = 0
    t = d.PapierowyZolw()
    t.setheading(90)
    start = t.position()
    d.drzewo(t, n, dl, 0)
    return t, start


class TestDrzewa(unittest.TestCase):
    def test_fib(self):
        self.assertEqual([d.fib(k) for k in range(1, 8)], [1, 1, 2, 3, 5, 8, 13])

    def test_1_liczba_lisci_to_fibonacci(self):
        for n in range(16):
            self.assertEqual(d.liczba_lisci(n), d.fib(n + 1), f"n = {n}")

    def test_liczba_wywolan(self):
        for n in range(16):
            self.assertEqual(d.liczba_wywolan(n), 2 * d.fib(n + 1) - 1, f"n = {n}")
        self.assertEqual(d.liczba_lisci(4), 5)
        self.assertEqual(d.liczba_wywolan(4), 9)

    def test_2_licznik_narysowanych_lisci(self):
        for n in range(16):
            t, _ = narysuj(n)
            self.assertEqual(d.licznik_lisci, d.fib(n + 1), f"n = {n}")
            self.assertEqual(len(t.kropki), d.fib(n + 1))
        narysuj(4)
        self.assertEqual(d.licznik_lisci, 5)

    def test_3_zolw_wraca_na_start(self):
        for n in range(12):
            t, start = narysuj(n)
            self.assertAlmostEqual(t.position()[0], start[0], places=6)
            self.assertAlmostEqual(t.position()[1], start[1], places=6)
            self.assertAlmostEqual(t.heading(), 90)

    def test_4_male_drzewa(self):
        # n = 0 i 1: tylko listek (jedna kreska i jedna kropka)
        for n in (0, 1):
            t, _ = narysuj(n)
            self.assertEqual(len(t.kropki), 1)
        # n = 2: jeden pień i dwa listki
        t, _ = narysuj(2)
        self.assertEqual(len(t.kropki), 2)

    def test_asymetria(self):
        # lewa strona (większe poddrzewo) ma więcej liści niż prawa
        t, start = narysuj(8)
        lewe = sum(1 for x, y, *_ in t.kropki if x < start[0] - 1e-9)
        prawe = sum(1 for x, y, *_ in t.kropki if x > start[0] + 1e-9)
        self.assertGreater(lewe, prawe)

    def test_ujemne_n(self):
        with self.assertRaises(ValueError):
            d.liczba_lisci(-1)
        with self.assertRaises(ValueError):
            narysuj(-1)

    def test_kolory(self):
        self.assertEqual(d.mieszaj(d.BRAZ, d.ZIELEN, 0), d.BRAZ)
        self.assertEqual(d.mieszaj(d.BRAZ, d.ZIELEN, 1), d.ZIELEN)

    def test_miesci_sie_w_oknie(self):
        self.assertTrue(d.czy_miesci_sie(d.dlugosc_startowa()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
