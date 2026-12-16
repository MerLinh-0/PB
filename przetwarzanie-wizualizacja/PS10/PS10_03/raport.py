import streamlit as st
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


if 'df' not in st.session_state:
    st.warning("Nie załadowano jeszcze żadnego pliku")
else:
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    col1, col2 = st.columns(2)
    with col1:
        target = st.selectbox("Cecha docelowa (Y):", numeric_cols)
    with col2:
        features = st.multiselect("Cechy objaśniające (X):", [col for col in numeric_cols if col != target])

    