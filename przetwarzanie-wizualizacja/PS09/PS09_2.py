import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

st.title("PS09.1 - STREAMLIT", text_alignment="center")

df = pd.read_csv("przetwarzanie-wizualizacja/dane/kalimati_tarkari_dataset.csv")
df["Date"] = pd.to_datetime(df["Date"]).dt.date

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
        df_prod = df.loc[(df["Commodity"] == prod) & (df["Date"] >= date_from) & (df["Date"] <= date_to)]
        st.dataframe(df_prod, hide_index=True)

        fig, ax = plt.subplots(figsize=(10, 8))
        ax.plot(df_prod["Date"], df_prod["Average"])
        ax.set_title("Wykres średniej ceny dla danego produktu w czasie")
        ax.set_xlabel("Data")
        ax.set_ylabel("Średnia cena")
        st.pyplot(fig)

        fig = px.line(df_prod, x="Date", y="Average")
        st.plotly_chart(fig)
    else:
        st.dataframe(df.loc[df["Commodity"] == prod], hide_index=True)
