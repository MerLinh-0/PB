import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import shapiro, pearsonr, linregress

st.title("PS09.3 - STREAMLIT", text_alignment="center")

file = st.file_uploader("Wybierz plik CSV", type=["csv"])

if file:
    df = pd.read_csv(file)
    numerical_cols = df.select_dtypes(include='number').columns.tolist()

    if len(numerical_cols) < 2:
        st.error("Plik CSV musi zawierać co najmniej dwie kolumny numeryczne.")
    else:
        col1, col2 = st.columns(2)
        num1 = col1.selectbox("Wybierz pierwszą kolumnę (zmienna zależna Y):", numerical_cols, index=0)
        num2 = col2.selectbox("Wybierz drugą kolumnę (zmienna niezależna X):", numerical_cols, index=1)

        s1 = df[num1].dropna()
        s2 = df[num2].dropna()

        st.divider()
        st.subheader("Analiza pojedynczych zmiennych")

        stats = pd.DataFrame({
            "Miara": ["Średnia", "Mediana", "Min", "Max", "Wariancja", "Odchylenie std."],
            f"{num1}": [s1.mean(), s1.median(), s1.min(), s1.max(), s1.var(), s1.std()],
            f"{num2}": [s2.mean(), s2.median(), s2.min(), s2.max(), s2.var(), s2.std()]
        })
        st.dataframe(stats, hide_index=True)

        fig_hist, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        ax1.hist(s1, bins=15, alpha=0.7, color='steelblue', edgecolor='darkblue', density=True)
        ax1.set_title(f'Histogram: {num1}')
        ax1.set_xlabel(num1)
        ax1.set_ylabel('Gęstość')

        ax2.hist(s2, bins=15, alpha=0.7, color='salmon', edgecolor='darkred', density=True)
        ax2.set_title(f'Histogram: {num2}')
        ax2.set_xlabel(num2)
        ax2.set_ylabel('Gęstość')

        st.pyplot(fig_hist)

        c_test1, c_test2 = st.columns(2)
        alfa = 0.05

        stat1, p1 = shapiro(s1)
        if p1 < alfa:
            c_test1.warning(f"{num1}: p-value = {p1:.4e} < {alfa} -> Rozkład nie jest normalny")
        else:
            c_test1.success(f"{num1}: p-value = {p1:.4e} >= {alfa} -> Brak podstaw do odrzucenia normalności")

        stat2, p2 = shapiro(s2)
        if p2 < alfa:
            c_test2.warning(f"{num2}: p-value = {p2:.4e} < {alfa} -> Rozkład nie jest normalny")
        else:
            c_test2.success(f"{num2}: p-value = {p2:.4e} >= {alfa} -> Brak podstaw do odrzucenia normalności")

        st.divider()
        st.subheader("Analiza zależności między kolumnami")

        if "analiza" not in st.session_state:
            st.session_state.analiza = False

        if st.button("Licz korelację i regresję", type="primary", use_container_width=True):
            st.session_state.analiza = True

        if st.session_state.analiza:
            pair_df = df[[num1, num2]].dropna()
            y = pair_df[num1]
            x = pair_df[num2]

            r, p_corr = pearsonr(x, y)
            st.info(f"Współczynnik korelacji Pearsona $r = {r:.4f}$ (p-value = {p_corr:.4e})")

            reg = linregress(x, y)
            sign = "+" if reg.intercept >= 0 else "-"
            st.markdown(f"Regresja liniowa ({num1} w zależności od {num2})")
            st.latex(rf"\text{{{num1}}} = {reg.slope:.4f} \cdot \text{{{num2}}} {sign} {abs(reg.intercept):.4f}")
            st.caption(f"Współczynnik determinacji $R^2 = {reg.rvalue**2:.4f}$")

            st.markdown("Wykres rozrzutu")
            point_color = st.color_picker("Wybierz kolor punktów na wykresie:", "#1f77b4")

            fig_scatter, ax_scatter = plt.subplots(figsize=(10, 5))
            ax_scatter.scatter(x, y, color=point_color, alpha=0.75, edgecolors="black", label="Dane")
            ax_scatter.plot(x, reg.intercept + reg.slope * x, color="red", linestyle="--", label="Linia regresji")
            ax_scatter.set_title(f"Zależność: {num1} od {num2}")
            ax_scatter.set_xlabel(f"{num2} (zmienna niezależna)")
            ax_scatter.set_ylabel(f"{num1} (zmienna zależna)")
            ax_scatter.legend()
            ax_scatter.grid(True, linestyle=":", alpha=0.6)

            st.pyplot(fig_scatter)