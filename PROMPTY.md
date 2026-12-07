# Prompty planujące – fraktale Fibonacciego

Cztery prompty, każdy oparty na innej metodzie (CRAFT, CARE, RTF, RISEN) i dotyczący innego fraktala.
Każdy prompt prosi AI o **plan** projektu (nie o gotowy kod).

---

## 1. CRAFT – Złota spirala Fibonacciego (kwadraty + łuki)

**C – Context (Kontekst):**
Jestem uczniem liceum na lekcji informatyki. Mam napisać w Pythonie program, który rysuje złotą spiralę Fibonacciego: kolejne kwadraty o bokach równych liczbom ciągu Fibonacciego (1, 1, 2, 3, 5, 8, …), ułożone obok siebie, oraz ćwiartki okręgów wpisane w każdy kwadrat, tworzące spiralę. Mogę używać biblioteki `turtle` lub `matplotlib`.

**R – Role (Rola):**
Wciel się w doświadczonego nauczyciela informatyki i programistę grafiki, który potrafi rozbić zadanie na proste kroki.

**A – Action (Działanie):**
Przygotuj szczegółowy plan realizacji projektu: od wygenerowania ciągu Fibonacciego, przez obliczanie pozycji i orientacji kolejnych kwadratów, po rysowanie łuków spirali. Wskaż, które fragmenty warto wydzielić do osobnych funkcji, oraz jakie są typowe błędy (np. zła kolejność obrotów).

**F – Format:**
Odpowiedź w formie numerowanej listy etapów. Przy każdym etapie: cel, potrzebne pojęcia, nazwy funkcji do napisania (sygnatura + jedno zdanie opisu) i sposób sprawdzenia, że etap działa. Na końcu krótka tabela „etap → szacowany czas”.

**T – Target audience (Odbiorca):**
Uczeń znający podstawy Pythona (pętle, funkcje, listy), ale bez doświadczenia w grafice komputerowej. Język prosty, po polsku, bez zbędnego żargonu.

---

## 2. CARE – Fraktal słowa Fibonacciego (Fibonacci Word Fractal)

**C – Context (Kontekst):**
Realizuję projekt szkolny z informatyki o fraktalach. Wybrałem fraktal słowa Fibonacciego. Słowo Fibonacciego powstaje rekurencyjnie: S₀ = "1", S₁ = "0", Sₙ = Sₙ₋₁ + Sₙ₋₂. Fraktal rysuje się, czytając kolejne znaki słowa: dla każdego znaku idziemy do przodu o stały krok, a gdy znak to "0", skręcamy o 90° – w lewo, jeśli pozycja znaku jest parzysta, w prawo, jeśli nieparzysta. Program ma być napisany w Pythonie.

**A – Action (Działanie):**
Zaplanuj krok po kroku, jak zbudować ten program: generowanie słowa (rekurencyjnie i iteracyjnie – z porównaniem), interpretację znaków na ruchy, dobór długości kroku i skalowanie rysunku tak, aby mieścił się w oknie, oraz możliwość wyboru rzędu n przez użytkownika. Uwzględnij, jak szybko rośnie długość słowa i jakie to ma konsekwencje dla wydajności.

**R – Result (Rezultat):**
Oczekuję planu, po którym będę w stanie samodzielnie napisać program rysujący fraktal dla n od 5 do ~20 bez zawieszania się. Plan powinien kończyć się listą testów (np. sprawdzenie długości słowa = liczba Fibonacciego, porównanie pierwszych znaków ze znanym wzorcem).

**E – Example (Przykład):**
Przykładowy fragment oczekiwanego planu:
> **Krok 1. Generowanie słowa** – funkcja `fib_word(n) -> str`. Iteracyjnie łączymy dwa poprzednie słowa. Test: `fib_word(5) == "01001010"`, `len(fib_word(n)) == F(n+1)`.
> **Krok 2. …**

---

## 3. RTF – Drzewo Fibonacciego (rekurencyjne drzewo)

**R – Role (Rola):**
Jesteś ekspertem od algorytmów rekurencyjnych i nauczycielem programowania w Pythonie.

**T – Task (Zadanie):**
Zaplanuj projekt programu rysującego fraktalne drzewo Fibonacciego. Drzewo rzędu n składa się z pnia, z którego wyrasta lewe poddrzewo rzędu n−1 i prawe poddrzewo rzędu n−2 (analogicznie do wzoru F(n) = F(n−1) + F(n−2)); drzewa rzędu 0 i 1 to pojedyncze liście/gałązki. Plan ma obejmować: definicję rekurencji i warunków stopu, dobór kąta rozgałęzienia i współczynnika skracania gałęzi, kolorowanie gałęzi zależnie od poziomu, rysowanie za pomocą `turtle` (z zapamiętywaniem i przywracaniem pozycji) oraz wykazanie, że liczba liści drzewa rzędu n jest liczbą Fibonacciego.

**F – Format:**
Plan w punktach (maks. 8 kroków), każdy krok z krótkim pseudokodem. Na końcu: schemat drzewa wywołań rekurencyjnych dla n = 4 narysowany w ASCII oraz lista 3 pomysłów na rozszerzenie projektu.

---

## 4. RISEN – Płatek śniegu Fibonacciego (Fibonacci Snowflake)

**R – Role (Rola):**
Jesteś programistą Pythona i matematykiem specjalizującym się w fraktalach oraz kombinatoryce słów.

**I – Instructions (Instrukcje):**
Przygotuj plan programu, który rysuje płatek śniegu Fibonacciego (konstrukcja Blondin-Massé, Brlek i in.). Krzywa powstaje z ciągu słów qₙ nad alfabetem {L, R}: q₀ = ε, q₁ = "R", qₙ = qₙ₋₁qₙ₋₂ dla n ≡ 2 (mod 3) oraz qₙ = qₙ₋₁q̄ₙ₋₂ dla n ≡ 0 lub 1 (mod 3), gdzie q̄ oznacza zamianę L↔R. Płatek to zamknięta krzywa (qₙ)⁴ dla n = 3k+1 (tylko wtedy krzywa się zamyka i nie przecina) – cztery powtórzenia słowa, interpretowane jako ruchy do przodu ze skrętem o 90° w lewo (L) lub w prawo (R).

**S – Steps (Kroki):**
Rozpisz plan na kolejne kroki:
1. Generowanie słów qₙ i operacja negacji.
2. Weryfikacja poprawności (np. czy krzywa się zamyka, czy nie przecina samej siebie).
3. Zamiana słowa na listę punktów (x, y) na siatce.
4. Skalowanie i wyśrodkowanie rysunku.
5. Rysowanie i ewentualne wypełnienie kolorem (`matplotlib`).
6. Porównanie kilku rzędów n na jednym obrazku (np. siatka 2×2).

**E – End goal (Cel końcowy):**
Działający, czytelny program, który dla wybranego n generuje i zapisuje do pliku PNG płatek śniegu Fibonacciego, wraz z krótkim opisem matematycznym, który mogę przedstawić na lekcji.

**N – Narrowing (Zawężenie):**
- Tylko Python 3 + `matplotlib` (bez innych zewnętrznych bibliotek).
- Bez gotowego kodu całego programu – tylko plan, sygnatury funkcji i pseudokod.
- Maksymalnie jedna strona A4 tekstu, po polsku.
- Kod ma działać sprawnie do n = 16 (k = 5).
