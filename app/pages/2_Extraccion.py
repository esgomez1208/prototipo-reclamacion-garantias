import streamlit as st
from src.services.extraction_service import extract_fields

st.title("Extraccion de Datos")

case = st.session_state.get("case")
if not case:
    st.warning("Primero carga un caso.")
    st.stop()

text, fields = extract_fields(case["pdf"])
st.session_state["extracted_text"] = text
st.session_state["extracted_fields"] = fields.model_dump()

st.subheader("Campos extraidos")
col1, col2 = st.columns(2)
with col1:
    st.session_state["extracted_fields"]["radicado"] = st.text_input("Radicado",
                    st.session_state["extracted_fields"].get("radicado") or "")
    st.session_state["extracted_fields"]["fecha_providencia"] = st.text_input("Fecha providencia",
                    st.session_state["extracted_fields"].get("fecha_providencia") or "")
with col2:
    st.session_state["extracted_fields"]["juzgado"] = st.text_input("Juzgado",
                    st.session_state["extracted_fields"].get("juzgado") or "")
    st.session_state["extracted_fields"]["demandante"] = st.text_input("Demandante",
                    st.session_state["extracted_fields"].get("demandante") or "")
    st.session_state["extracted_fields"]["demandado"] = st.text_input("Demandado",
                    st.session_state["extracted_fields"].get("demandado") or "")
    
with st.expander("Texto detectado"):
    st.text_area("PDF text", text, height=300)
