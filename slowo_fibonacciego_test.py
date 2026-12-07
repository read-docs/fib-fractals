"""Testy do programu slowo_fibonacciego.py (lista testów z planu).

Uruchomienie:  python3 -m unittest slowo_fibonacciego_test -v
"""

import contextlib
import io
import os
import tempfile
import time
import unittest

from slowo_fibonacciego import (
    fib_word_iter, fib_word_rec, fib_word_memo,
    word_to_points, fit_to_window, parse_order, read_order,
)


def F(n):
    """Liczby Fibonacciego: F(0)=0, F(1)=1, ..."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


class TestySlowa(unittest.TestCase):
    # 1. Przypadki bazowe
    def test_przypadki_bazowe(self):
        self.assertEqual(fib_word_iter(0), "1")
        self.assertEqual(fib_word_iter(1), "0")

    # 2. Znane słowa
    def test_znane_slowa(self):
        self.assertEqual(fib_word_iter(2), "01")
        self.assertEqual(fib_word_iter(3), "010")
        self.assertEqual(fib_word_iter(4), "01001")
        self.assertEqual(fib_word_iter(5), "01001010")
        self.assertEqual(fib_word_iter(6), "0100101001001")
        self.assertEqual(fib_word_iter(7), "010010100100101001010")

    # 3. Długość = liczba Fibonacciego
    def test_dlugosc(self):
        for n in range(26):
            self.assertEqual(len(fib_word_iter(n)), F(n + 1))
        self.assertEqual(len(fib_word_iter(5)), 8)
        self.assertEqual(len(fib_word_iter(10)), 89)
        self.assertEqual(len(fib_word_iter(15)), 987)
        self.assertEqual(len(fib_word_iter(20)), 10946)

    # 4. Liczba zer i jedynek
    def test_zera_i_jedynki(self):
        for n in range(1, 26):
            w = fib_word_iter(n)
            self.assertEqual(w.count("0"), F(n))
            self.assertEqual(w.count("1"), F(n - 1))
        w = fib_word_iter(20)
        self.assertEqual(w.count("0"), 6765)
        self.assertEqual(w.count("1"), 4181)

    # 5. Prefiks / wzorzec
    def test_prefiks(self):
        for n in range(1, 25):
            self.assertTrue(fib_word_iter(n + 1).startswith(fib_word_iter(n)))
        self.assertEqual(fib_word_iter(20)[:20], "01001010010010100101")

    # 6. Zgodność implementacji
    def test_zgodnosc_implementacji(self):
        for n in range(21):
            self.assertEqual(fib_word_iter(n), fib_word_rec(n))
            self.assertEqual(fib_word_iter(n), fib_word_memo(n))

    # 7. Brak "11" i "000"
    def test_brak_11_i_000(self):
        w = fib_word_iter(20)
        self.assertNotIn("11", w)
        self.assertNotIn("000", w)


class TestyRysunku(unittest.TestCase):
    # 8. Ruchy
    def test_ruchy(self):
        for n in (0, 1, 5, 10, 15):
            w = fib_word_iter(n)
            pts = word_to_points(w)
            self.assertEqual(len(pts), len(w) + 1)
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                # odcinek długości 1, poziomy albo pionowy
                self.assertEqual(abs(x2 - x1) + abs(y2 - y1), 1)

    # 9. Znany kształt
    def test_znany_ksztalt(self):
        pts = word_to_points(fib_word_iter(5))
        self.assertEqual(pts[-1], (2, -4))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        self.assertEqual((min(xs), max(xs)), (0, 2))
        self.assertEqual((min(ys), max(ys)), (-4, 0))
        self.assertEqual(word_to_points(fib_word_iter(10))[-1], (0, -17))
        self.assertEqual(word_to_points(fib_word_iter(20))[-1], (407, -169))

    # 10. Skalowanie
    def test_skalowanie(self):
        W, H, m = 1000, 800, 20
        for n in (0, 1, 5, 10, 15, 20):
            sp = fit_to_window(word_to_points(fib_word_iter(n)), W, H, m)
            eps = 1e-9
            for x, y in sp:
                self.assertTrue(-W / 2 + m - eps <= x <= W / 2 - m + eps)
                self.assertTrue(-H / 2 + m - eps <= y <= H / 2 - m + eps)
            szer = max(p[0] for p in sp) - min(p[0] for p in sp)
            wys = max(p[1] for p in sp) - min(p[1] for p in sp)
            # przynajmniej jeden wymiar wypełnia okno (pomijamy słowo
            # o długości 1, gdzie wysokość jest równa 0 i nie da się jej wypełnić)
            if n >= 2:
                wypelnia = (abs(szer - (W - 2 * m)) < 1e-6) or (abs(wys - (H - 2 * m)) < 1e-6)
                self.assertTrue(wypelnia, f"n={n}: {szer} x {wys}")


class TestyWejscia(unittest.TestCase):
    # 11. Walidacja wejścia
    def test_parse_order(self):
        for zly in ("abc", "-3", "100", ""):
            self.assertIsNone(parse_order(zly))
        self.assertEqual(parse_order("12"), 12)

    def test_read_order_z_argumentu(self):
        self.assertEqual(read_order(["12"], input_fn=None), 12)

    def test_read_order_pyta_ponownie(self):
        odpowiedzi = iter(["abc", "-3", "100", "", "12"])
        with contextlib.redirect_stdout(io.StringIO()):
            n = read_order([], input_fn=lambda _: next(odpowiedzi))
        self.assertEqual(n, 12)

    def test_read_order_zly_argument(self):
        with contextlib.redirect_stdout(io.StringIO()):
            n = read_order(["abc"], input_fn=lambda _: "7")
        self.assertEqual(n, 7)


class TestyWydajnosci(unittest.TestCase):
    # 12. Wydajność
    def test_generowanie_25(self):
        t0 = time.perf_counter()
        fib_word_iter(25)
        self.assertLess(time.perf_counter() - t0, 0.1)

    def test_punkty_20(self):
        for n in range(5, 21):
            t0 = time.perf_counter()
            fit_to_window(word_to_points(fib_word_iter(n)), 1000, 800, 20)
            self.assertLess(time.perf_counter() - t0, 2.0)

    def test_rysowanie_png_20(self):
        # Rysowanie przez matplotlib (turtle wymaga okna, więc go tu nie testujemy).
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("brak biblioteki matplotlib")
        from slowo_fibonacciego import save_png
        sp = fit_to_window(word_to_points(fib_word_iter(20)), 1000, 800, 20)
        with tempfile.TemporaryDirectory() as d:
            plik = os.path.join(d, "test.png")
            t0 = time.perf_counter()
            save_png(sp, plik, "test")
            self.assertLess(time.perf_counter() - t0, 2.0)
            self.assertGreater(os.path.getsize(plik), 0)

    # 13. Test wizualny – wykonywany ręcznie: porównaj slowo_fibonacciego.png
    #     z ilustracją z Wikipedii / artykułu Monnerot-Dumaine (2009).


if __name__ == "__main__":
    unittest.main()
