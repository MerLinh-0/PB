import streamlit as st
import pandas as pd

@st.cache_data
def load_data(file):
    return pd.read_csv(file)

file = st.file_uploader("Wybierz plik CSV", type==['csv'])

if file is not None:
    df = load_data(file)
    st.session_state['df'] = df

if "df" in st.session_state:
    st.info("Plik w pamięci")