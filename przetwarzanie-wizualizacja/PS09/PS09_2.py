import streamlit as st
import pandas as pd

st.title("PS09 - STREAMLIT", text_alignment="center")

df = pd.read_csv("przetwarzanie-wizualizacja/dane/kalimati_tarkari_dataset.csv")

products = df["Commodity"].unique().tolist()
prod = st.selectbox("Wybierz produkt: ", products, index=None)
if prod:
    min_date = df["Date"].loc[df["Commodity"] == prod].min()
    max_date = df["Date"].loc[df["Commodity"] == prod].max()
    col1, col2 = st.columns(2)
    date_from = col1.date_input(
        "Od", 
        min_value=min_date,
        max_value=max_date,
        value=min_date
    )
    if date_from:
        date_to = col2.date_input(
            "Do", 
            min_value=date_from, 
            max_value=max_date
    )

    if st.button("Filtruj", type="primary", width="stretch"):
        st.dataframe(df.loc[(df["Commodity"] == prod) & (df["Date"] >= date_from) & (df["Date"] <= date_to)])
    else:
        st.dataframe(df.loc[df["Commodity"] == prod])
