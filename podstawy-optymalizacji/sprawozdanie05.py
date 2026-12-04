import numpy as np

# ==============================================================================
# GLOBALNY PARAMETR FORMATOWANIA WYNIKÓW
# ==============================================================================
MIEJSCA_PO_PRZECINKU = 4


# ==============================================================================
# FUNKCJE POMOCNICZE (STANDARYZACJA, MACIERZ DANYCH, FORMATOWANIE)
# ==============================================================================


def standaryzuj(X_train, X_pred):
  """Standaryzacja cech x1, x2 zgodnie ze slajdami 15-16 wykładu."""
  srednie = np.mean(X_train, axis=0)
  odchylenia = np.std(X_train, axis=0, ddof=0)
  X_train_std = (X_train - srednie) / odchylenia
  X_pred_std = (X_pred - srednie) / odchylenia
  return X_train_std, X_pred_std, srednie, odchylenia


def dodaj_kolumne_jedynek(X):
  """Tworzy macierz X wymiaru N x (d+1) postaci [1, x1, x2] (slajd 6-7)."""
  return np.column_stack([np.ones(X.shape[0]), X])


def formatuj_funkcje(w, zmienna="y", prec=MIEJSCA_PO_PRZECINKU):
  """Zwraca zapis funkcji f(x) = w0 + w1*x1 + w2*x2 z zadaną precyzją."""
  s1 = "+" if w[1] >= 0 else "-"
  s2 = "+" if w[2] >= 0 else "-"
  return (
      f"{zmienna} = {w[0]:.{prec}f} {s1} {abs(w[1]):.{prec}f}*x1 {s2}"
      f" {abs(w[2]):.{prec}f}*x2"
  )


# ==============================================================================
# ZADANIE 1: MODEL REGRESJI LINIOWEJ
# ==============================================================================


def koszt_liniowy(X, t, w):
  """Funkcja kosztu E(w) = 1/(2N) * ||Xw - t||_2^2 (slajd 9)."""
  N = X.shape[0]
  roznica = X @ w - t
  return float((roznica @ roznica) / (2.0 * N))


def regresja_liniowa_dokladna(X, t):
  """1a) Wzór dokładny: w = (X^T X)^(-1) X^T t (slajd 12, wzór 4)."""
  return np.linalg.inv(X.T @ X) @ X.T @ t


def regresja_liniowa_gd(X, t, alpha, eps=1e-12, max_iter=10000):
  """1b) Metoda najszybszego spadku (slajd 14, wzór 6)."""
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)
  E_prev = koszt_liniowy(X, t, w)

  for _ in range(max_iter):
    w = w - (alpha / N) * (X.T @ (X @ w - t))
    E_curr = koszt_liniowy(X, t, w)
    if abs(E_curr - E_prev) <= eps:
      break
    E_prev = E_curr

  return w


def regresja_liniowa_sgd(X, t, alpha, n_iter=20000, seed=42):
  """1c) Stochastyczny spadek gradientu - losowanie pojedynczego przykładu (slajd 25-26, wzór 14)."""
  rng = np.random.default_rng(seed)
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)

  for _ in range(n_iter):
    i = rng.integers(0, N)
    x_i = X[i]
    w = w - alpha * (np.dot(w, x_i) - t[i]) * x_i

  return w


def regresja_liniowa_minibatch(
    X, t, alpha, m=32, n_epochs=400, eps=1e-12, seed=42
):
  """1d) Mini-batch SGD z losową permutacją zbioru w każdej epoce (slajdy 28-30, wzór 15)."""
  rng = np.random.default_rng(seed)
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)
  E_prev = koszt_liniowy(X, t, w)

  for _ in range(n_epochs):
    perm = rng.permutation(N)
    X_perm = X[perm]
    t_perm = t[perm]

    for start in range(0, N, m):
      X_b = X_perm[start : start + m]
      t_b = t_perm[start : start + m]
      m_b = X_b.shape[0]
      w = w - (alpha / m_b) * (X_b.T @ (X_b @ w - t_b))

    E_curr = koszt_liniowy(X, t, w)
    if abs(E_curr - E_prev) <= eps:
      break
    E_prev = E_curr

  return w


# ==============================================================================
# ZADANIE 2: MODEL REGRESJI LOGISTYCZNEJ (KLASYFIKACJA BINARNA)
# ==============================================================================


def sigmoid(z):
  """Funkcja logistyczna sigma(z) = 1 / (1 + e^(-z)) (slajd 18, wzór 7)."""
  z_bezpieczne = np.clip(z, -500.0, 500.0)
  return 1.0 / (1.0 + np.exp(-z_bezpieczne))


def koszt_logistyczny(X, t, w):
  """Funkcja kosztu E(w) dla regresji logistycznej (slajd 21, wzór 9)."""
  N = X.shape[0]
  y = np.clip(sigmoid(X @ w), 1e-15, 1.0 - 1e-15)
  return float(-np.sum(t * np.log(y) + (1.0 - t) * np.log(1.0 - y)) / N)


def regresja_logistyczna_gd(X, t, alpha, eps=1e-12, max_iter=20000):
  """2a) Metoda najszybszego spadku (slajd 23, wzór 12)."""
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)
  E_prev = koszt_logistyczny(X, t, w)

  for _ in range(max_iter):
    y = sigmoid(X @ w)
    w = w - (alpha / N) * (X.T @ (y - t))
    E_curr = koszt_logistyczny(X, t, w)
    if abs(E_curr - E_prev) <= eps:
      break
    E_prev = E_curr

  return w


def regresja_logistyczna_sgd(X, t, alpha, n_iter=35000, seed=42):
  """2b) Stochastyczny spadek gradientu - losowanie pojedynczego przykładu (slajd 23 i 25)."""
  rng = np.random.default_rng(seed)
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)

  for _ in range(n_iter):
    i = rng.integers(0, N)
    x_i = X[i]
    y_i = sigmoid(np.dot(w, x_i))
    w = w - alpha * (y_i - t[i]) * x_i

  return w


def regresja_logistyczna_minibatch(
    X, t, alpha, m=32, n_epochs=1000, eps=1e-12, seed=42
):
  """2c) Mini-batch SGD z losową permutacją zbioru w każdej epoce (slajd 23 i 28-30)."""
  rng = np.random.default_rng(seed)
  N, d_plus_1 = X.shape
  w = np.zeros(d_plus_1)
  E_prev = koszt_logistyczny(X, t, w)

  for _ in range(n_epochs):
    perm = rng.permutation(N)
    X_perm = X[perm]
    t_perm = t[perm]

    for start in range(0, N, m):
      X_b = X_perm[start : start + m]
      t_b = t_perm[start : start + m]
      m_b = X_b.shape[0]
      y_b = sigmoid(X_b @ w)
      w = w - (alpha / m_b) * (X_b.T @ (y_b - t_b))

    E_curr = koszt_logistyczny(X, t, w)
    if abs(E_curr - E_prev) <= eps:
      break
    E_prev = E_curr

  return w


# ==============================================================================
# GŁÓWNA CZĘŚĆ PROGRAMU I FORMATOWANIE WYNIKÓW DO SPRAWOZDANIA
# ==============================================================================


def main():
  prec = MIEJSCA_PO_PRZECINKU
  szer_kol = max(12, prec + 6)

  # --- Wczytanie danych dla Zadania 1 ---
  dane1_D = np.loadtxt("zestawy05/zad_1/zestaw27_D.txt", skiprows=1)
  dane1_prog_raw = np.loadtxt("zestawy05/zad_1/zestaw27_prognoza.txt", skiprows=1)

  X1_raw, t1 = dane1_D[:, :2], dane1_D[:, 2]
  X1_std, X1_prog_std, sr1, odch1 = standaryzuj(X1_raw, dane1_prog_raw)
  X1 = dodaj_kolumne_jedynek(X1_std)
  X1_prog = dodaj_kolumne_jedynek(X1_prog_std)

  # Wspólny współczynnik uczenia alpha dla wszystkich metod iteracyjnych w Zad. 1
  alpha_1 = 0.005

  w1_a = regresja_liniowa_dokladna(X1, t1)
  w1_b = regresja_liniowa_gd(X1, t1, alpha=alpha_1)
  w1_c = regresja_liniowa_sgd(X1, t1, alpha=alpha_1)
  w1_d = regresja_liniowa_minibatch(X1, t1, alpha=alpha_1, m=32)

  y1_a = X1_prog @ w1_a
  y1_b = X1_prog @ w1_b
  y1_c = X1_prog @ w1_c
  y1_d = X1_prog @ w1_d

  # --- Wczytanie danych dla Zadania 2 ---
  dane2_D = np.loadtxt("zestawy05/zad_2/zestaw27_D.txt", skiprows=1)
  dane2_prog_raw = np.loadtxt("zestawy05/zad_2/zestaw27_prognoza.txt", skiprows=1)

  X2_raw, t2 = dane2_D[:, :2], dane2_D[:, 2]
  X2_std, X2_prog_std, sr2, odch2 = standaryzuj(X2_raw, dane2_prog_raw)
  X2 = dodaj_kolumne_jedynek(X2_std)
  X2_prog = dodaj_kolumne_jedynek(X2_prog_std)

  # Wspólny współczynnik uczenia alpha dla wszystkich metod w Zad. 2
  alpha_2 = 0.02

  w2_a = regresja_logistyczna_gd(X2, t2, alpha=alpha_2)
  w2_b = regresja_logistyczna_sgd(X2, t2, alpha=alpha_2)
  w2_c = regresja_logistyczna_minibatch(X2, t2, alpha=alpha_2, m=32)

  # Klasyfikacja binarna zgodnie ze slajdem 21 (t = 1 gdy y >= 0.5, t = 0 gdy y < 0.5)
  klasy2_a = (sigmoid(X2_prog @ w2_a) >= 0.5).astype(int)
  klasy2_b = (sigmoid(X2_prog @ w2_b) >= 0.5).astype(int)
  klasy2_c = (sigmoid(X2_prog @ w2_c) >= 0.5).astype(int)

  # ==========================================================================
  # WYŚWIETLENIE WYNIKÓW ZGODNIE ZE WZOREM SPRAWOZDANIA
  # ==========================================================================
  print("=" * 88)
  print("ZADANIE 1 - MODEL REGRESJI LINIOWEJ (zestaw 27)")
  print("=" * 88)
  print(
      f"Parametry standaryzacji: sr_x1 = {sr1[0]:.{prec}f}, s_x1 ="
      f" {odch1[0]:.{prec}f} | sr_x2 = {sr1[1]:.{prec}f}, s_x2 ="
      f" {odch1[1]:.{prec}f}"
  )
  print(f"Przyjęty współczynnik uczenia: alpha = {alpha_1}\n")

  print("Rozwiązanie optymalne (funkcja prognozy y = f(x)):")
  print(
      "a) wzór dokładny:                       "
      f" {formatuj_funkcje(w1_a, 'y', prec)}   [E(w) ="
      f" {koszt_liniowy(X1, t1, w1_a):.{prec}f}]"
  )
  print(
      "b) metoda najszybszego spadku:          "
      f" {formatuj_funkcje(w1_b, 'y', prec)}   [E(w) ="
      f" {koszt_liniowy(X1, t1, w1_b):.{prec}f}]"
  )
  print(
      "c) metoda stochastycznego spadku grad.: "
      f" {formatuj_funkcje(w1_c, 'y', prec)}   [E(w) ="
      f" {koszt_liniowy(X1, t1, w1_c):.{prec}f}]"
  )
  print(
      "d) metoda mini-batch (m = 32):          "
      f" {formatuj_funkcje(w1_d, 'y', prec)}   [E(w) ="
      f" {koszt_liniowy(X1, t1, w1_d):.{prec}f}]\n"
  )

  print("Prognoza dla danych z pliku zestaw27_prognoza.txt")
  sep1 = "-" * (35 + 4 * szer_kol)
  print(sep1)
  print(
      f"{'x1':>10} | {'x2':>10} | {'metoda a)':>{szer_kol}} |"
      f" {'metoda b)':>{szer_kol}} | {'metoda c)':>{szer_kol}} |"
      f" {'metoda d)':>{szer_kol}}"
  )
  print(sep1)
  for idx in range(dane1_prog_raw.shape[0]):
    print(
        f"{dane1_prog_raw[idx, 0]:10.3f} | {dane1_prog_raw[idx, 1]:10.3f} | "
        f"{y1_a[idx]:{szer_kol}.{prec}f} | {y1_b[idx]:{szer_kol}.{prec}f} | "
        f"{y1_c[idx]:{szer_kol}.{prec}f} | {y1_d[idx]:{szer_kol}.{prec}f}"
    )
  print(sep1 + "\n")

  print("=" * 88)
  print("ZADANIE 2 - MODEL REGRESJI LOGISTYCZNEJ (zestaw 27)")
  print("=" * 88)
  print(
      f"Parametry standaryzacji: sr_x1 = {sr2[0]:.{prec}f}, s_x1 ="
      f" {odch2[0]:.{prec}f} | sr_x2 = {sr2[1]:.{prec}f}, s_x2 ="
      f" {odch2[1]:.{prec}f}"
  )
  print(f"Przyjęty współczynnik uczenia: alpha = {alpha_2}\n")

  print("Rozwiązanie optymalne (funkcja z = f(x)):")
  print(
      "a) metoda najszybszego spadku:          "
      f" {formatuj_funkcje(w2_a, 'z', prec)}   [E(w) ="
      f" {koszt_logistyczny(X2, t2, w2_a):.{prec}f}]"
  )
  print(
      "b) metoda stochastycznego spadku grad.: "
      f" {formatuj_funkcje(w2_b, 'z', prec)}   [E(w) ="
      f" {koszt_logistyczny(X2, t2, w2_b):.{prec}f}]"
  )
  print(
      "c) metoda mini-batch (m = 32):          "
      f" {formatuj_funkcje(w2_c, 'z', prec)}   [E(w) ="
      f" {koszt_logistyczny(X2, t2, w2_c):.{prec}f}]\n"
  )

  print("Prognoza dla danych z pliku zestaw27_prognoza.txt")
  sep2 = "-" * 65
  print(sep2)
  print(
      f"{'x1':>10} | {'x2':>10} | {'metoda a)':>12} | {'metoda b)':>12} |"
      f" {'metoda c)':>12}"
  )
  print(sep2)
  for idx in range(dane2_prog_raw.shape[0]):
    print(
        f"{dane2_prog_raw[idx, 0]:10.3f} | {dane2_prog_raw[idx, 1]:10.3f} | "
        f"{klasy2_a[idx]:12d} | {klasy2_b[idx]:12d} | {klasy2_c[idx]:12d}"
    )
  print(sep2)


if __name__ == "__main__":
  main()