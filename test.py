import seaborn as sns

import streamlit as st

st.write(st.session_state)

name = st.text_input("Enter your name")

st.write(st.session_state)
st.write(name)