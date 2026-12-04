import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt
import warnings

# Wyłączenie pomniejszych ostrzeżeń o precyzji zmiennoprzecinkowej
warnings.filterwarnings("ignore", category=RuntimeWarning)

# 1. Definicja funkcji celu
def f(vars):
    x, y = vars
    return (1 - x)**2 + 22 * (y - x**2)**2

# 2. Definicje ograniczeń g_j(x, y) <= 0
def g1(vars): return 2 - vars[1]           # 2 - y <= 0
def g2(vars): return vars[0] + 2           # x + 2 <= 0
def g3(vars): return vars[1] - vars[0] - 6 # y - x - 6 <= 0


# 3. Zewnętrzna funkcja kary
def zewnetrzna_funkcja_kary(vars, rho):
    kara = max(0, g1(vars))**2 + max(0, g2(vars))**2 + max(0, g3(vars))**2
    return f(vars) + rho * kara


def wewnetrzna_funkcja_kary(vars, rho):
    if g1(vars) >= -1e-4 or g2(vars) >= -1e-4 or g3(vars) >= -1e-4:
        return 1e12
    kara = (-1.0 / g1(vars)) + (-1.0 / g2(vars)) + (-1.0 / g3(vars))
    return f(vars) + rho * kara

# --- IMPLEMENTACJA NUMERYCZNEJ METODY NEWTONA ---
def num_grad(func, x, h=1e-5):
    g = np.zeros_like(x)
    for i in range(len(x)):
        x_plus = x.copy(); x_plus[i] += h
        x_minus = x.copy(); x_minus[i] -= h
        g[i] = (func(x_plus) - func(x_minus)) / (2*h)
    return g


def num_hessian(func, x, h=1e-5):
    n = len(x)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            x_pp = x.copy(); x_pp[i] += h; x_pp[j] += h
            x_mm = x.copy(); x_mm[i] -= h; x_mm[j] -= h
            x_pm = x.copy(); x_pm[i] += h; x_pm[j] -= h
            x_mp = x.copy(); x_mp[i] -= h; x_mp[j] += h
            H[i, j] = (func(x_pp) - func(x_pm) - func(x_mp) + func(x_mm)) / (4 * h**2)
    return H


def goldstein_search(func, x, d, grad_val, m1=0.1, m2=0.9, max_ls_iter=100):
    tau = 1.0
    tau_min = 0.0
    tau_max = np.inf
    g0 = func(x)
    g_prime0 = np.dot(grad_val, d)
    
    if g_prime0 >= 0:
        return 1e-4

    for _ in range(max_ls_iter):
        x_new = x + tau * d
        g_tau = func(x_new)
        
        if g_tau >= 1e11:
            tau_max = tau
            tau = (tau_min + tau_max) / 2.0
            continue
            
        if g_tau > g0 + m1 * tau * g_prime0:
            tau_max = tau
            tau = (tau_min + tau_max) / 2.0
        elif g_tau < g0 + m2 * tau * g_prime0:
            tau_min = tau
            if np.isinf(tau_max):
                tau *= 2.0
            else:
                tau = (tau_min + tau_max) / 2.0
        else:
            break
    return tau


def custom_newton(func, x0, maxiter=10):
    x = np.array(x0, dtype=float)
    for _ in range(maxiter):
        grad = num_grad(func, x)
        if np.linalg.norm(grad) < 1e-8:
            break
        H = num_hessian(func, x)
        try:
            d = np.linalg.solve(H, -grad)
        except np.linalg.LinAlgError:
            d = -grad
        if np.dot(grad, d) > 0:
            d = -grad
        tau = goldstein_search(func, x, d, grad)
        x = x + tau * d
    return x


def custom_fletcher_reeves(func, x0, maxiter=10):
    x = np.array(x0, dtype=float)
    grad = num_grad(func, x)
    d = -grad  # W I iteracji kierunek to antygradient
    
    for i in range(maxiter):
        # 1. Minimalizacja kierunkowa i aktualizacja x
        tau = goldstein_search(func, x, d, grad)
        x_new = x + tau * d
        
        # 2. Obliczenie nowego gradientu
        grad_new = num_grad(func, x_new)
        
        # Kryterium zatrzymania pod-metody
        if np.linalg.norm(grad_new) < 1e-8:
            x = x_new
            break
            
        # 3. Wyznaczenie współczynnika gamma (wzór Fletchera-Reevesa)
        licznik = np.dot(grad_new, grad_new)
        mianownik = np.dot(grad, grad)
        
        if mianownik < 1e-12:  # Zabezpieczenie przed dzieleniem przez zero
            gamma = 0
        else:
            gamma = licznik / mianownik
            
        # 4. Wyznaczenie nowego kierunku poprawy
        d_new = -grad_new + gamma * d
        
        # Opcjonalny restart, jeśli nowy kierunek przestał być kierunkiem spadku
        if np.dot(grad_new, d_new) >= 0:
            d_new = -grad_new
            
        x = x_new
        grad = grad_new
        d = d_new
        
    return x

# --- ALGORYTM GŁÓWNY Z ZAPISEM HISTORII ---
def optymalizuj(metoda_kary, metoda_podrzedna, punkt_startowy, zewnetrzna=True, max_n=50):
    x_current = np.array(punkt_startowy)
    rho = 1.0 if zewnetrzna else 10.0
    alpha_zewn = 2.0
    alpha_wewn = 0.5
    
    historia = []
    
    for i in range(max_n):
        x_prev = x_current.copy()
        cel = lambda v: zewnetrzna_funkcja_kary(v, rho) if zewnetrzna else wewnetrzna_funkcja_kary(v, rho)
        
        # Ograniczenie do 10 iteracji zgodnie ze sprawozdaniem
        if metoda_podrzedna == 'Newton':
            x_current = custom_newton(cel, x_current, maxiter=10)
        elif metoda_podrzedna == 'CG':
            x_current = custom_fletcher_reeves(cel, x_current, maxiter=10)
        else:
            options = {'maxiter': 10, 'disp': False}
            res = minimize(cel, x_current, method=metoda_podrzedna, options=options)
            x_current = res.x
        
        blad = np.linalg.norm(x_current - x_prev)
        fk_val = cel(x_current)
        f_val = f(x_current)
        
        historia.append({
            'iter': i + 1,
            'x': x_current[0],
            'y': x_current[1],
            'f': f_val,
            'fk': fk_val,
            'blad': blad
        })
        
        if zewnetrzna:
            rho *= alpha_zewn
        else:
            rho *= alpha_wewn
            
        if blad <= 1e-10 and i > 1:
            break

    return historia

# --- FUNKCJA GENERUJĄCA TABELE ---
def generuj_tabele(historia_newton, historia_cg, tytul):
    epsilony = [1e-1, 1e-2, 1e-3]
    
    print(f"\n{tytul}")
    print("-" * 130)
    print(f"| {'':^8} | {'Metoda podrzędna: Newtona':^55} | {'Metoda podrzędna: Fletchera-Reevesa (CG)':^55} |")
    print(f"| {'epsilon':^8} | {'Iter.':^5} | {'x':^9} | {'y':^9} | {'f(x,y)':^10} | {'f_K(x,y)':^10} | {'Iter.':^5} | {'x':^9} | {'y':^9} | {'f(x,y)':^10} | {'f_K(x,y)':^10} |")
    print("-" * 130)
    
    for eps in epsilony:
        # Szukanie pierwszej iteracji poniżej danego epsilona dla Newtona
        dane_newton = next((h for h in historia_newton if h['blad'] <= eps), historia_newton[-1])
        # Szukanie pierwszej iteracji poniżej danego epsilona dla CG
        dane_cg = next((h for h in historia_cg if h['blad'] <= eps), historia_cg[-1])
        
        eps_str = f"10^{int(np.log10(eps))}"
        
        print(f"| {eps_str:^8} | "
              f"{dane_newton['iter']:^5} | {dane_newton['x']:>9.4f} | {dane_newton['y']:>9.4f} | "
              f"{dane_newton['f']:>10.4f} | {dane_newton['fk']:>10.4f} | "
              f"{dane_cg['iter']:^5} | {dane_cg['x']:>9.4f} | {dane_cg['y']:>9.4f} | "
              f"{dane_cg['f']:>10.4f} | {dane_cg['fk']:>10.4f} |")
    print("-" * 130)

# --- URUCHOMIENIE ---
x0 = [-2.5, 3.0]

# Zbierz historię dla Zewnętrznej Funkcji Kary
h_z_cg = optymalizuj(zewnetrzna_funkcja_kary, 'CG', x0, zewnetrzna=True)
h_z_nw = optymalizuj(zewnetrzna_funkcja_kary, 'Newton', x0, zewnetrzna=True)

# Zbierz historię dla Wewnętrznej Funkcji Kary
h_w_cg = optymalizuj(wewnetrzna_funkcja_kary, 'CG', x0, zewnetrzna=False)
h_w_nw = optymalizuj(wewnetrzna_funkcja_kary, 'Newton', x0, zewnetrzna=False)

# Drukuj Tabele
generuj_tabele(h_z_nw, h_z_cg, "Tabela dla zewnętrznej funkcji kary:")
generuj_tabele(h_w_nw, h_w_cg, "Tabela dla wewnętrznej funkcji kary:")

# --- WYKRESY BŁĘDÓW ---
b_z_cg = [h['blad'] for h in h_z_cg]
b_z_nw = [h['blad'] for h in h_z_nw]
b_w_cg = [h['blad'] for h in h_w_cg]
b_w_nw = [h['blad'] for h in h_w_nw]

plt.figure(figsize=(12, 5))

# Kolory dla lepszego kontrastu
color_cg = '#1f77b4'
color_nw = '#d62728'

# ----------------- LEWY WYKRES -----------------
plt.subplot(1, 2, 1)

# Wyraźny próg zbieżności - zorder=2 umieszcza linię NAD siatką
plt.axhline(y=1e-10, color='black', linestyle='--', linewidth=2, zorder=2, label=r'Próg $\epsilon=10^{-10}$')

# Linie z danymi dostają zorder=3 i 4, żeby były na samej górze
plt.plot(range(1, len(b_z_cg)+1), b_z_cg, label='Fletcher-Reeves (CG)', 
         color=color_cg, marker='o', linestyle='--', linewidth=1.5, markeredgecolor='white', zorder=3)
plt.plot(range(1, len(b_z_nw)+1), b_z_nw, label='Wielowymiarowa Metoda Newtona', 
         color=color_nw, marker='s', linestyle='-', linewidth=2, markeredgecolor='white', zorder=4)

plt.yscale('log')
plt.ylim(bottom=1e-12)
plt.title(r'Zewnętrzna funkcja kary: $\epsilon(n)$')
plt.xlabel('Liczba iteracji nadrzędnych')
plt.ylabel('Błąd (skala logarytmiczna)')
plt.grid(True, which="both", ls="--", zorder=1) # Wymuszamy siatkę na sam dół
plt.legend()

# ----------------- PRAWY WYKRES -----------------
plt.subplot(1, 2, 2)

# Wyraźny próg zbieżności (zorder=2)
plt.axhline(y=1e-10, color='black', linestyle='--', linewidth=2, zorder=2, label=r'Próg $\epsilon=10^{-10}$')

plt.plot(range(1, len(b_w_cg)+1), b_w_cg, label='Fletcher-Reeves (CG)', 
         color=color_cg, marker='o', linestyle='--', linewidth=1.5, markeredgecolor='white', zorder=3)
plt.plot(range(1, len(b_w_nw)+1), b_w_nw, label='Wielowymiarowa Metoda Newtona', 
         color=color_nw, marker='s', linestyle='-', linewidth=2, markeredgecolor='white', zorder=4)

plt.yscale('log')
plt.ylim(bottom=1e-12)
plt.title(r'Wewnętrzna funkcja kary: $\epsilon(n)$')
plt.xlabel('Liczba iteracji nadrzędnych')
plt.ylabel('Błąd (skala logarytmiczna)')
plt.grid(True, which="both", ls="--", zorder=1) # Wymuszamy siatkę na sam dół
plt.legend()

plt.tight_layout()
plt.show()