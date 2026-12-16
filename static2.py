import streamlit as st
import streamlit.components.v1 as components

with open("2收益与风险.html", "r", encoding="utf-8") as f:
    html_content = f.read()

components.html(html_content, height=800, scrolling=True)