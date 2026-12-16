import streamlit as st

page = st.navigation([
    st.Page("csv_loader.py", title="Załaduj plik CSV"),
    st.Page("table.py", title="Pokaż tabelę"),
    st.Page("raport.py", title="Generuj raport")
])
page.run()