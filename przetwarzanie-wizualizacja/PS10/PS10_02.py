import streamlit as st


@st.dialog("Liczba kliknięć", position="right")
def show_counters():
    st.write(f"Przycisk 1 - {st.session_state.btn1}")
    st.write(f"Przycisk 2 - {st.session_state.btn2}")
    st.write(f"Przycisk 3 - {st.session_state.btn3}")


st.header("Klikaj w przyciski!", text_alignment="center")
col1, col2, col3 = st.columns(3)

with col1:
    if 'btn1' not in st.session_state:
        st.session_state['btn1'] = 0
    if st.button("Przycisk 1", type="secondary", width="stretch"):
        st.session_state.btn1 += 1
with col2: 
    if 'btn2' not in st.session_state:
        st.session_state['btn2'] = 0
    if st.button("Przycisk 2", type="secondary", width="stretch"):
        st.session_state.btn2 += 1
with col3: 
    if 'btn3' not in st.session_state:
        st.session_state['btn3'] = 0
    if st.button("Przycisk 3", type="secondary", width="stretch"):
        st.session_state.btn3 += 1

if st.button("Pokaż wynik!", type="primary", width="stretch"):
    show_counters()
