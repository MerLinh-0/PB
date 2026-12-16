import streamlit as st

page = st.navigation(
    [
        st.Page("PS09_1.py", title="Streamlit - 01"),
        st.Page("PS09_2.py", title="Streamlit - 02"),
        st.Page("PS09_3.py", title="Streamlit - 03")
    ]
)
page.run()