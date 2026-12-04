import numpy as np
from scipy.optimize import linprog

def _format_value(val, decimals=4, max_denominator=10000):
    """Formatuje pojedynczą wartość liczbową z oczyszczeniem szumu numerycznego."""
    if abs(val) < 1e-10:
        val = 0.0

    formatted = f"{val:.{decimals}f}"
    # Usuwa zbędne zera po przecinku (np. 2.0000 -> 2, 1.5000 -> 1.5)
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return "0" if formatted == "-0" else formatted


def format_tableau(
    tableau,
    basis,
    minimize=False,
    decimals=4,
    as_fractions=False,
    table_format="plain",
):
    """
    Formatuje końcową tablicę sympleksową do postaci gotowej do sprawozdania.

    Parametry:
        tableau      - macierz NumPy o wymiarach (m + 1) x (n + m + 1)
        basis        - lista indeksów zmiennych bazowych dla kolejnych wierszy
        minimize     - czy rozwiązywano zadanie minimalizacji (wpływa na opis wiersza celu)
        decimals     - liczba miejsc po przecinku (gdy as_fractions=False)
        as_fractions - jeśli True, zapisuje liczby jako ułamki zwykłe
        table_format - format wyjściowy: "plain", "markdown" lub "latex"
    """
    m = tableau.shape[0] - 1
    total_vars = tableau.shape[1] - 1

    if table_format == "latex":
        headers = ["Baza"] + [f"$x_{{{j + 1}}}$" for j in range(total_vars)] + ["$b$"]
        obj_label = "$-z$" if minimize else "$z$"
        row_labels = [f"$x_{{{idx + 1}}}$" for idx in basis] + [obj_label]
    else:
        headers = ["Baza"] + [f"x{j + 1}" for j in range(total_vars)] + ["b"]
        obj_label = "-z" if minimize else "z"
        row_labels = [f"x{idx + 1}" for idx in basis] + [obj_label]

    rows = []
    for i in range(m + 1):
        formatted_nums = [
            _format_value(val, decimals=decimals)
            for val in tableau[i]
        ]
        rows.append([row_labels[i]] + formatted_nums)

    if table_format == "latex":
        col_spec = "l|" + "r" * total_vars + "|r"
        lines = [
            f"\\begin{{tabular}}{{{col_spec}}}",
            " \\hline",
            " & ".join(headers) + " \\\\",
            " \\hline",
        ]
        for idx, row in enumerate(rows):
            if idx == m:
                lines.append(" \\hline")
            lines.append(" & ".join(row) + " \\\\")
        lines.append(" \\hline")
        lines.append("\\end{tabular}")
        return "\n".join(lines)

    # Obliczenie szerokości kolumn dla formatów "plain" i "markdown"
    all_rows = [headers] + rows
    col_widths = [
        max(len(row[col]) for row in all_rows) for col in range(len(headers))
    ]

    def format_row(row, sep=" | "):
        cells = [row[0].ljust(col_widths[0])]
        cells += [row[c].rjust(col_widths[c]) for c in range(1, len(row))]
        return sep.join(cells)

    if table_format == "markdown":
        header_line = "| " + format_row(headers) + " |"
        align_cells = [":" + "-" * max(1, col_widths[0] - 1)]
        align_cells += ["-" * max(1, col_widths[c] - 1) + ":" for c in range(1, len(headers))]
        sep_line = "| " + " | ".join(align_cells) + " |"
        body_lines = ["| " + format_row(row) + " |" for row in rows]
        return "\n".join([header_line, sep_line] + body_lines)

    # Domyślny format tekstowy ("plain")
    header_line = format_row(headers)
    divider = "-+-".join("-" * w for w in col_widths)
    body_lines = [format_row(row) for row in rows[:m]]
    obj_line = format_row(rows[m])
    return "\n".join([header_line, divider] + body_lines + [divider, obj_line])


def simplex(
    c,
    A,
    b,
    minimize=False,
    include_slack=False,
    decimals=3,
    table_format="plain",
):
    """
    Rozwiązuje zadanie programowania liniowego:

        max c^T x   (gdy minimize=False)
        min c^T x   (gdy minimize=True)
        przy:
            A x <= b
            x >= 0

    Parametry:
        c             - wektor współczynników funkcji celu
        A             - macierz współczynników ograniczeń
        b             - wektor prawych stron (wymagane b >= 0)
        minimize      - True dla minimalizacji, False dla maksymalizacji
        include_slack - True, aby zwrócić również zmienne dopełniające (np. x9..x13)
        decimals      - dokładność zaokrąglenia w sformatowanej tabeli
        table_format  - format tabeli: "plain", "markdown" lub "latex"

    Zwraca:
        x               - optymalne rozwiązanie (wektor długości n lub n + m)
        z               - optymalna wartość funkcji celu
        tableau         - końcowa tablica sympleksowa (np.ndarray)
        formatted_table - sformatowana tablica
    """
    c = np.array(c, dtype=float)
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    m, n = A.shape

    # Sprawdzenie warunku b >= 0
    if np.any(b < 0):
        raise ValueError("Ta implementacja wymaga b >= 0.")

    # Zamiana minimalizacji na maksymalizację: min c^T x <=> -max (-c)^T x
    c_max = -c if minimize else c

    # ---------------------------------------------------------
    # Utworzenie początkowej tablicy sympleksowej
    # ---------------------------------------------------------
    # [ A     | I | b ]
    # [-------+---+---]
    # [-c_max | 0 | 0 ]
    #
    # Zmienne dodatkowe (slack) tworzą początkową bazę.
    # ---------------------------------------------------------
    tableau = np.zeros((m + 1, n + m + 1))

    tableau[:m, :n] = A
    tableau[:m, n:n + m] = np.eye(m)
    tableau[:m, -1] = b

    tableau[-1, :n] = -c_max

    # Indeksy zmiennych aktualnie znajdujących się w bazie
    basis = list(range(n, n + m))

    while True:
        # -----------------------------------------------------
        # Wybór kolumny wchodzącej do bazy
        # -----------------------------------------------------
        objective_row = tableau[-1, :-1]

        # Szukamy ujemnego współczynnika w wierszu funkcji celu.
        entering_candidates = np.where(objective_row < -1e-10)[0]

        # Brak ujemnych współczynników oznacza optimum.
        if len(entering_candidates) == 0:
            break

        entering = int(entering_candidates[0])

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

        leaving = int(np.argmin(ratios))

        # Jeżeli wszystkie ilorazy są nieskończone,
        # funkcja celu jest nieograniczona.
        if ratios[leaving] == np.inf:
            raise ValueError("Problem jest nieograniczony.")

        # -----------------------------------------------------
        # Pivotowanie i aktualizacja bazy
        # -----------------------------------------------------
        pivot = tableau[leaving, entering]
        tableau[leaving, :] /= pivot

        for i in range(m + 1):
            if i != leaving:
                factor = tableau[i, entering]
                tableau[i, :] -= factor * tableau[leaving, :]

        basis[leaving] = entering

    # ---------------------------------------------------------
    # Odczytanie rozwiązania optymalnego
    # ---------------------------------------------------------
    x_full = np.zeros(n + m)
    for row_idx, var_idx in enumerate(basis):
        val = tableau[row_idx, -1]
        x_full[var_idx] = 0.0 if abs(val) < 1e-10 else val

    x = x_full if include_slack else x_full[:n]

    raw_z = tableau[-1, -1]
    z = -raw_z if minimize else raw_z
    if abs(z) < 1e-10:
        z = 0.0

    formatted_table = format_tableau(
        tableau,
        basis=basis,
        minimize=minimize,
        decimals=decimals,
        table_format=table_format,
    )

    return x, z, tableau, formatted_table


# Współczynniki funkcji celu dla x1..x8:
c = [-3, 0, -5, -6, 0, 0, -4, 0]

# Macierz ograniczeń A dla x1..x8:
A = [
    [2, 9, 8, 3, 0, 1, 4, 0],
    [3, 2, 4, 1, 9, 9, 3, 1],
    [6, 0, 6, 1, 2, 7, 9, 6],
    [8, 4, 3, 4, 6, 6, 2, 2],
    [7, 0, 2, 4, 5, 6, 3, 3],
]

b = [4, 2, 3, 5, 7]

x, z, tableau, tabela_str = simplex(
    c,
    A,
    b,
    minimize=True,
    include_slack=True,
    decimals=3,
    table_format="plain",
)

print("=== ROZWIĄZANIE OPTYMALNE (ZADANIE 1, ZESTAW 7) ===")
for i, val in enumerate(x, start=1):
    print(f"x{i:<2} = {val:.3f}")

print(f"\nWartość funkcji celu z* = {z:.3f}")

print("\n=== KOŃCOWA TABLICA SYMPLEKSOWA ===")
print(tabela_str)

# Dane zadania: min (-2*x1 - 3*x2) przy ograniczeniach A * x <= b, x >= 0
c_min = [-2, -3]
A = [
    [1, 3],
    [2, 6],
]
b = [8, 14]

# =========================================================
# ZADANIE 3 (ZESTAW 7)
# =========================================================
c_min = [-2, -3]
A_zad3 = [
    [1, 3],
    [2, 6],
]
b_zad3 = [8, 14]

# 1. Metoda sympleks (z wykorzystaniem minimize=True i rozpakowaniem 4 wartości)
x_simplex, f_simplex, _, _ = simplex(c_min, A_zad3, b_zad3, minimize=True)

# 2. Metoda punktu wewnętrznego (domyślnie minimalizacja oraz x >= 0)
res_ipm = linprog(c_min, A_ub=A_zad3, b_ub=b_zad3, method="highs-ipm")
x_ipm = res_ipm.x
f_ipm = res_ipm.fun

# 3. Wyświetlenie tabeli porównawczej (formatowanie do 3 miejsc po przecinku)
wyniki = [
    ("Metoda sympleks (sympleks.py)", x_simplex[0], x_simplex[1], f_simplex),
    ("Punkt wewnętrzny (linprog)", x_ipm[0], x_ipm[1], f_ipm),
]

header = f"{'Metoda':<32} | {'x1*':>10} | {'x2*':>10} | {'min f(x*)':>12}"
separator = "-" * len(header)

print("\n=== PORÓWNANIE METOD (ZADANIE 3, ZESTAW 7) ===")
print(separator)
print(header)
print(separator)
for nazwa, x1, x2, f_val in wyniki:
    print(f"{nazwa:<32} | {x1:>10.3f} | {x2:>10.3f} | {f_val:>12.3f}")
print(separator)