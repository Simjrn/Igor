import streamlit
import json

file = st.file_uploader("Upload your .json course file", type=".json")
file = file.read()
if st.button("New course"):
