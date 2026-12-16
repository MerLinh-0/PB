import streamlit as st
import pandas as pd

st.title("PS09.1 - STREAMLIT", text_alignment="center")

file = st.file_uploader("Wybierz plik CSV", type=["csv"])
if file:
    df = pd.read_csv(file)
    numerical_cols = df.select_dtypes('number').columns
    col = st.selectbox("Wybierz kolumnę do filtrowania: ", numerical_cols)
    minimum = st.number_input("Podaj minimalną wartość w kolumnie:")
    if st.button("Filtruj", type="primary", width="stretch"):
        st.dataframe(df.loc[df[col] > minimum], hide_index=True)
    else:
        st.dataframe(df, hide_index=True)
