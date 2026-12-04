import numpy as np


def simplex(c, A, b):
    """
    Rozwiązuje zadanie programowania liniowego:

        max c^T x
        przy:
            A x <= b
            x >= 0

    Parametry:
        c - wektor współczynników funkcji celu
        A - macierz współczynników ograniczeń
        b - wektor prawych stron

    Zwraca:
        x - optymalne rozwiązanie
        z - maksymalną wartość funkcji celu
    """

    c = np.array(c, dtype=float)
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    m, n = A.shape

    # Sprawdzenie warunku b >= 0
    if np.any(b < 0):
        raise ValueError(
            "Ta implementacja wymaga b >= 0."
        )

    # ---------------------------------------------------------
    # Utworzenie początkowej tablicy sympleksowej
    # ---------------------------------------------------------
    #
    # [ A | I | b ]
    # [---+---+---]
    # [-c | 0 | 0 ]
    #
    # Zmienne dodatkowe (slack) tworzą początkową bazę.
    # ---------------------------------------------------------

    tableau = np.zeros((m + 1, n + m + 1))

    tableau[:m, :n] = A
    tableau[:m, n:n + m] = np.eye(m)
    tableau[:m, -1] = b

    tableau[-1, :n] = -c

    while True:

        # -----------------------------------------------------
        # Wybór kolumny wchodzącej do bazy
        # -----------------------------------------------------

        objective_row = tableau[-1, :-1]

        # Dla problemu maksymalizacji szukamy ujemnego
        # współczynnika w wierszu funkcji celu.
        entering_candidates = np.where(objective_row < -1e-10)[0]

        # Brak ujemnych współczynników oznacza optimum.
        if len(entering_candidates) == 0:
            break

        entering = entering_candidates[0]

        # -----------------------------------------------------
        # Test ilorazowy - wybór zmiennej wychodzącej z bazy
        # -----------------------------------------------------

        ratios = []

        for i in range(m):
            coefficient = tableau[i, entering]

            if coefficient > 1e-10:
                ratios.append(tableau[i, -1] / coefficient)
            else:
                ratios.append(np.inf)

        leaving = np.argmin(ratios)

        # Jeżeli wszystkie ilorazy są nieskończone,
        # funkcja celu jest nieograniczona.
        if ratios[leaving] == np.inf:
            raise ValueError(
                "Problem jest nieograniczony."
            )

        # -----------------------------------------------------
        # Pivotowanie
        # -----------------------------------------------------

        pivot = tableau[leaving, entering]

        # Normalizacja wiersza pivotowego
        tableau[leaving, :] /= pivot

        # Zerowanie kolumny pivotowej w pozostałych wierszach
        for i in range(m + 1):
            if i != leaving:
                factor = tableau[i, entering]
                tableau[i, :] -= factor * tableau[leaving, :]

    # ---------------------------------------------------------
    # Odczytanie rozwiązania
    # ---------------------------------------------------------

    x = np.zeros(n)

    for j in range(n):
        column = tableau[:m, j]

        # Sprawdzamy, czy kolumna jest kolumną jednostkową.
        ones = np.sum(np.abs(column - 1) < 1e-10)
        zeros = np.sum(np.abs(column) < 1e-10)

        if ones == 1 and zeros == m - 1:
            row = np.where(np.abs(column - 1) < 1e-10)[0][0]
            x[j] = tableau[row, -1]

    z = tableau[-1, -1]

    return x, z
