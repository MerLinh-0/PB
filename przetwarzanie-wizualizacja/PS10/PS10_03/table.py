import streamlit as st
import pandas as pd

if "df" in st.session_state:
    st.dataframe(st.session_state.df)
else:
    st.warning("Nie załadowano jeszcze żadnego pliku")